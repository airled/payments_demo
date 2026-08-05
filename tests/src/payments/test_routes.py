import uuid

from tests.src.fakes import (
    build_payment_services,
    make_account,
    make_payment,
    make_payment_signature,
    make_user,
)


def _payment_payload(
    transaction_id,
    user_id=1,
    user_account_id=100,
    amount=50,
    signature=None,
):
    return {
        "transaction_id": str(transaction_id),
        "user_id": user_id,
        "account_id": user_account_id,
        "amount": amount,
        "signature": signature
        or make_payment_signature(
            transaction_id,
            user_id,
            user_account_id,
            amount,
        ),
    }


def test_create_payment_success(make_app):
    transaction_id = uuid.uuid4()
    payment_services = build_payment_services(
        users=[make_user(id=1)],
        accounts=[make_account(user_id=1, user_account_id=100, balance=0)],
    )
    app = make_app(payment_services)

    request, response = app.test_client.post(
        "/payments/",
        json=_payment_payload(transaction_id),
    )

    assert response.status == 200
    assert response.json == {"id": str(transaction_id), "amount": 50}


def test_create_payment_invalid_signature_returns_400(make_app):
    transaction_id = uuid.uuid4()
    app = make_app(build_payment_services())

    request, response = app.test_client.post(
        "/payments/",
        json=_payment_payload(transaction_id, signature="not-a-signature"),
    )

    assert response.status == 400


def test_create_payment_duplicate_transaction_returns_400(make_app):
    transaction_id = uuid.uuid4()
    payment_services = build_payment_services(
        payments=[make_payment(id=transaction_id, amount=50)],
        users=[make_user(id=1)],
        accounts=[make_account(user_id=1, user_account_id=100, balance=0)],
    )
    app = make_app(payment_services)

    request, response = app.test_client.post(
        "/payments/",
        json=_payment_payload(transaction_id),
    )

    assert response.status == 400
