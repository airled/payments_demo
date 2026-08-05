from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy import delete, select
from src.users.model import User
from src.utils import bcrypt_password


class UserRepo:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.session_factory = session_factory

    async def all(self, offset: int = 0, limit: int = 10):
        async with self.session_factory() as session:
            query = select(User).order_by(User.id).offset(offset).limit(limit)
            result = await session.scalars(query)
            return list(result.all())

    async def find_user_by_id(self, id: int):
        async with self.session_factory() as session:
            query = select(User).where(User.id == id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def find_user_by_email(self, email: str):
        async with self.session_factory() as session:
            query = select(User).where(User.email == email)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def create_user(self, email: str, password: str, name: str):
        async with self.session_factory() as session:
            bcrypted_password = bcrypt_password(password)
            user = User(
                email=email,
                password=bcrypted_password,
                name=name,
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user

    async def delete_user(self, id: int):
        async with self.session_factory() as session:
            query = delete(User).where(User.id == id)
            await session.execute(query)
            await session.commit()

    async def update_user(
        self,
        id: int,
        email: str | None,
        password: str | None,
        name: str | None
    ):
        async with self.session_factory() as session:
            async with self.session_factory() as session:
                query = select(User).where(User.id == id)
                result = await session.execute(query)
                user = result.scalar_one()
                if email:
                    user.email = email
                if password:
                    user.password = bcrypt_password(password)
                if name:
                    user.name = name

                await session.commit()
                await session.refresh(user)
                return user
