import hashlib
import os
import uuid

from dotenv import load_dotenv

from src.accounts.model import Account
from src.accounts.repo import AccountRepo
from src.accounts.services import AccountServices
from src.admins.model import Admin
from src.admins.repo import AdminRepo
from src.admins.services import AdminServices
from src.payments.model import Payment
from src.payments.repo import PaymentRepo
from src.payments.services import PaymentServices
from src.payments.utils import build_signature_string
from src.users.model import User
from src.users.repo import UserRepo
from src.users.services import UserServices
from src.utils import bcrypt_password

load_dotenv()

PAYMENTS_SIGNATURE_SECRET = os.environ["PAYMENTS_SIGNATURE_SECRET"]


class FakeUserRepo(UserRepo):
    def __init__(self, users=None):
        self._users = users or []
        self._next_id = max((user.id for user in self._users), default=0) + 1

    def _by_email(self):
        return {user.email: user for user in self._users}

    def _by_id(self):
        return {user.id: user for user in self._users}

    async def find_user_by_email(self, email):
        return self._by_email().get(email)

    async def find_user_by_id(self, id):
        return self._by_id().get(id)

    async def all(self, offset=0, limit=10):
        return self._users[offset : offset + limit]

    async def create_user(self, email, password, name):
        user = User(
            id=self._next_id,
            email=email,
            password=bcrypt_password(password),
            name=name,
        )
        self._next_id += 1
        self._users.append(user)
        return user

    async def delete_user(self, id):
        self._users[:] = [user for user in self._users if user.id != id]

    async def update_user(self, id, email, password, name):
        user = self._by_id().get(id)
        if user:
            if email:
                user.email = email
            if password:
                user.password = bcrypt_password(password)
            if name:
                user.name = name
        return user


class FakeAdminRepo(AdminRepo):
    def __init__(self, admins=None):
        self._admins = admins or []

    def _by_email(self):
        return {admin.email: admin for admin in self._admins}

    def _by_id(self):
        return {admin.id: admin for admin in self._admins}

    async def find_admin_by_email(self, email):
        return self._by_email().get(email)

    async def find_admin_by_id(self, admin_id):
        return self._by_id().get(admin_id)


class FakeAccountRepo(AccountRepo):
    def __init__(self, accounts=None):
        self._accounts = accounts or []

    async def all_for_user_id(self, user_id, offset=0, limit=10):
        return self._accounts

    async def find_by_user_id_and_user_account_id(self, user_id, user_account_id):
        for account in self._accounts:
            if (
                account.user_id == user_id
                and account.user_account_id == user_account_id
            ):
                return account
        return None

    async def create_for_user(self, user_id, user_account_id):
        account = Account(user_id=user_id, user_account_id=user_account_id, balance=0)
        self._accounts.append(account)
        return account


class FakePaymentRepo(PaymentRepo):
    def __init__(self, payments=None):
        self._payments = payments or []

    async def all_for_user_id(self, user_id, offset=0, limit=10):
        return self._payments

    async def find_payment_by_id(self, id):
        for payment in self._payments:
            if payment.id == id:
                return payment
        return None

    async def create_payment(self, id, account_id, amount):
        payment = Payment(id=id, account_id=account_id, amount=amount)
        self._payments.append(payment)
        return payment


def build_user_services(users=None):
    return UserServices(user_repo=FakeUserRepo(users))


def build_admin_services(admins=None):
    return AdminServices(admin_repo=FakeAdminRepo(admins))


def build_account_services(accounts=None):
    return AccountServices(account_repo=FakeAccountRepo(accounts))


def build_payment_services(payments=None, users=None, accounts=None):
    return PaymentServices(
        payment_repo=FakePaymentRepo(payments),
        user_repo=FakeUserRepo(users),
        account_repo=FakeAccountRepo(accounts),
    )


def make_user(id=1, email="user@example.com", name="User", password="secret"):
    return User(id=id, email=email, name=name, password=bcrypt_password(password))


def make_admin(id=1, email="admin@example.com", name="Admin", password="secret"):
    return Admin(id=id, email=email, name=name, password=bcrypt_password(password))


def make_account(id=1, user_id=1, user_account_id=100, balance=0):
    return Account(
        id=id,
        user_id=user_id,
        user_account_id=user_account_id,
        balance=balance,
    )


def make_payment(id=None, account_id=1, amount=50):
    return Payment(id=id or uuid.uuid4(), account_id=account_id, amount=amount)


def make_payment_signature(transaction_id, user_id, user_account_id, amount):
    signature_string = build_signature_string(
        user_account_id=user_account_id,
        amount=amount,
        transaction_id=transaction_id,
        user_id=user_id,
        secret_key=PAYMENTS_SIGNATURE_SECRET,
    )
    return hashlib.sha256(signature_string.encode("utf-8")).hexdigest()
