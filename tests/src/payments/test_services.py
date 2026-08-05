import uuid

from sanic.exceptions import BadRequest

from src.custom_types import Err, Ok
from src.payments.services import PaymentServices

from tests.src.fakes import (
    FakeAccountRepo,
    FakePaymentRepo,
    FakeUserRepo,
    build_payment_services,
    make_account,
    make_payment,
    make_payment_signature,
    make_user,
)


class _RaisingPaymentRepo(FakePaymentRepo):
    async def create_payment(self, id, account_id, amount):
        raise RuntimeError("insert failed")


async def test_get_all_for_user_returns_payments():
    payment = make_payment(amount=50)
    service = build_payment_services(payments=[payment])

    result = await service.get_all_for_user(user_id=1, offset=0, limit=10)

    assert result == Ok([payment])


async def test_create_payment_with_existing_account_returns_payment():
    transaction_id = uuid.uuid4()
    service = build_payment_services(
        users=[make_user(id=1)],
        accounts=[make_account(user_id=1, user_account_id=100, balance=0)],
    )
    signature = make_payment_signature(transaction_id, 1, 100, 50)

    result = await service.create_payment(
        transaction_id=transaction_id,
        user_id=1,
        user_account_id=100,
        amount=50,
        signature=signature,
    )

    assert isinstance(result, Ok)
    assert result.value.id == transaction_id
    assert result.value.amount == 50


async def test_create_payment_creates_account_when_missing():
    transaction_id = uuid.uuid4()
    service = build_payment_services(users=[make_user(id=1)])
    signature = make_payment_signature(transaction_id, 1, 100, 50)

    result = await service.create_payment(
        transaction_id=transaction_id,
        user_id=1,
        user_account_id=100,
        amount=50,
        signature=signature,
    )

    assert isinstance(result, Ok)
    assert service.account_repo._accounts[0].user_account_id == 100


async def test_create_payment_invalid_signature_returns_err():
    transaction_id = uuid.uuid4()
    service = build_payment_services(users=[make_user(id=1)])

    result = await service.create_payment(
        transaction_id=transaction_id,
        user_id=1,
        user_account_id=100,
        amount=50,
        signature="not-a-signature",
    )

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_create_payment_duplicate_transaction_returns_err():
    transaction_id = uuid.uuid4()
    service = build_payment_services(
        payments=[make_payment(id=transaction_id, amount=50)],
        users=[make_user(id=1)],
    )
    signature = make_payment_signature(transaction_id, 1, 100, 50)

    result = await service.create_payment(
        transaction_id=transaction_id,
        user_id=1,
        user_account_id=100,
        amount=50,
        signature=signature,
    )

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_create_payment_unknown_user_returns_err():
    transaction_id = uuid.uuid4()
    service = build_payment_services()
    signature = make_payment_signature(transaction_id, 1, 100, 50)

    result = await service.create_payment(
        transaction_id=transaction_id,
        user_id=1,
        user_account_id=100,
        amount=50,
        signature=signature,
    )

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_create_payment_returns_err_when_repo_raises():
    transaction_id = uuid.uuid4()
    service = PaymentServices(
        payment_repo=_RaisingPaymentRepo(),
        user_repo=FakeUserRepo([make_user(id=1)]),
        account_repo=FakeAccountRepo(
            [make_account(user_id=1, user_account_id=100, balance=0)]
        ),
    )
    signature = make_payment_signature(transaction_id, 1, 100, 50)

    result = await service.create_payment(
        transaction_id=transaction_id,
        user_id=1,
        user_account_id=100,
        amount=50,
        signature=signature,
    )

    assert isinstance(result, Err)
    assert "insert failed" in str(result.error)
