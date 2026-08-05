from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy import select
from src.admins.model import Admin


class AdminRepo:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.session_factory = session_factory

    async def find_admin_by_id(self, id: int):
        async with self.session_factory() as session:
            query = select(Admin).where(Admin.id == id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def find_admin_by_email(self, email: str):
        async with self.session_factory() as session:
            query = select(Admin).where(Admin.email == email)
            result = await session.execute(query)
            return result.scalar_one_or_none()
