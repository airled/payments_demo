import uuid
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from src.accounts.model import Account
from src.payments.model import Payment
from sqlalchemy import select, update

class PaymentRepo:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.session_factory = session_factory

    async def all_for_user_id(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = 10
    ) -> list[Payment]:
        async with self.session_factory() as session:
            query = select(Payment).join(Account, Account.user_id == user_id).order_by(Payment.id).where(Account.user_id == user_id).offset(offset).limit(limit)
            result = await session.scalars(query)
            return list(result.all())

    async def find_payment_by_id(
        self,
        id: uuid.UUID,
    ):
        async with self.session_factory() as session:
            query = select(Payment).where(Payment.id == id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def create_payment(
        self,
        id: uuid.UUID,
        account_id: int,
        amount: int,
    ):
        async with self.session_factory() as session:
            account_balance_update_query = update(Account).where(Account.id == account_id).values(balance=(Account.balance + amount))
            await session.execute(account_balance_update_query)
            await session.flush()

            payment = Payment(id=id, account_id=account_id, amount=amount)
            session.add(payment)
            await session.commit()
            await session.refresh(payment)
            return payment
