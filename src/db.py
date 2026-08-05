import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

load_dotenv()

database_user = os.environ["POSTGRES_USER"]
database_password = os.environ["POSTGRES_PASSWORD"]
database_host = os.environ["POSTGRES_HOST"]
database_name = os.environ["POSTGRES_DB"]

DATABASE_URL = f"postgresql+asyncpg://{database_user}:{database_password}@{database_host}/{database_name}"

engine = create_async_engine(DATABASE_URL, echo=True)

session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

class Base(DeclarativeBase):
    pass
