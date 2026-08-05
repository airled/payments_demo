from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy import select
from src.accounts.model import Account

class AccountRepo:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.session_factory = session_factory

    async def all_for_user_id(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = 10
    ):
        async with self.session_factory() as session:
            query = select(Account).where(Account.user_id == user_id).order_by(Account.id).offset(offset).limit(limit)
            result = await session.scalars(query)
            return list(result.all())

    async def find_by_user_id_and_user_account_id(
        self,
        user_id: int,
        user_account_id: int,
    ):
        async with self.session_factory() as session:
            query = select(Account).where(Account.user_id == user_id).where(Account.user_account_id == user_account_id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def create_for_user(self, user_id: int, user_account_id: int):
        async with self.session_factory() as session:
            account = Account(user_id=user_id, user_account_id=user_account_id)
            session.add(account)
            await session.commit()
            await session.refresh(account)
            return account
