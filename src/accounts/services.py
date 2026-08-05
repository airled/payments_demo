from typing import Never

from src.accounts.model import Account
from src.accounts.repo import AccountRepo
from src.custom_types import Ok, Result

class AccountServices:
    def __init__(self, account_repo: AccountRepo):
        self.account_repo = account_repo

    async def get_all_for_user(
        self,
        user_id: int,
        offset: int,
        limit: int,
    ) -> Result[list[Account], Never]:
        accounts = await self.account_repo.all_for_user_id(user_id, offset, limit)
        return Ok(accounts)
