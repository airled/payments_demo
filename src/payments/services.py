import uuid
import os
from dotenv import load_dotenv
from typing import Never
from sanic.exceptions import BadRequest

from src.accounts.repo import AccountRepo
from src.custom_types import Err, Ok, Result
from src.payments.model import Payment
from src.payments.repo import PaymentRepo
from src.payments.utils import build_signature_string, check_signature
from src.users.repo import UserRepo

load_dotenv()

PAYMENTS_SIGNATURE_SECRET = os.environ["PAYMENTS_SIGNATURE_SECRET"]

class PaymentServices:
    def __init__(
        self,
        payment_repo: PaymentRepo,
        user_repo: UserRepo,
        account_repo: AccountRepo,
    ):
        self.payment_repo = payment_repo
        self.user_repo = user_repo
        self.account_repo = account_repo

    async def get_all_for_user(
        self,
        user_id: int,
        offset: int,
        limit: int,
    ) -> Result[list[Payment], Never]:
        payments = await self.payment_repo.all_for_user_id(user_id, offset, limit)
        return Ok(payments)

    async def create_payment(
        self,
        transaction_id: uuid.UUID,
        user_id: int,
        user_account_id: int,
        amount: int,
        signature: str,
    ) -> Result[Payment, BadRequest]:
        signature_string = build_signature_string(
            user_account_id=user_account_id,
            amount=amount,
            transaction_id=transaction_id,
            user_id=user_id,
            secret_key=PAYMENTS_SIGNATURE_SECRET,
        )
        if not check_signature(signature_string, signature):
            return Err(BadRequest(f"Invalid signature: {signature}"))

        payment_exists = await self.payment_repo.find_payment_by_id(transaction_id)
        if payment_exists:
            return Err(BadRequest(f"Payment {transaction_id} already exists"))

        user = await self.user_repo.find_user_by_id(user_id)
        if not user:
            return Err(BadRequest(f"Invalid user_id: {user_id}"))

        user_account = await self.account_repo.find_by_user_id_and_user_account_id(
            user_id=user.id,
            user_account_id=user_account_id,
        )
        if not user_account:
            user_account = await self.account_repo.create_for_user(
                user_id=user_id,
                user_account_id=user_account_id,
            )

        try:
            payment = await self.payment_repo.create_payment(
                id=transaction_id,
                account_id=user_account.id,
                amount=amount,
            )
            return Ok(payment)
        except Exception as e:
            return Err(BadRequest(
                self._build_create_error_message(
                    reason=e,
                    transaction_id=transaction_id,
                    user_id=user_id,
                    user_account_id=user_account_id,
                    amount=amount,
                    signature=signature,
                )
            ))

    def _build_create_error_message(
        self,
        reason: str,
        transaction_id: uuid.UUID,
        user_id: int,
        user_account_id: int,
        amount: int,
        signature: str,
    ) -> str:
        return f"Could not create payment with parameters: transaction_id {transaction_id}, user_id {user_id}, account_id {user_account_id}, amount {amount}, signature {signature}. Reason: {reason}"
