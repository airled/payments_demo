from src.accounts.services import AccountServices
from src.custom_types import Ok

from tests.src.fakes import FakeAccountRepo, make_account


async def test_get_all_for_user_returns_accounts():
    account = make_account(user_id=1, user_account_id=100, balance=50)
    service = AccountServices(account_repo=FakeAccountRepo([account]))

    result = await service.get_all_for_user(user_id=1, offset=0, limit=10)

    assert result == Ok([account])
