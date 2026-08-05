import asyncio
import uuid
from src.accounts.model import Account
from src.admins.model import Admin
from src.db import session_factory
from src.payments.model import Payment
from src.users.model import User
from src.utils import bcrypt_password

user_email = 'user@test.com'
user_password = '12345678'
user_name = 'testuser'

admin_email = 'admin@test.com'
admin_password = '12345678'
admin_name = 'testadmin'

async def main():
    async with session_factory() as session:
        user_bcrypted_password = bcrypt_password(user_password)
        test_user = User(
            email=user_email,
            password=user_bcrypted_password,
            name=user_name,
        )
        session.add(test_user)
        await session.flush()

        account = Account(user_id=test_user.id, user_account_id=1)
        session.add(account)
        await session.flush()

        payment = Payment(id=uuid.uuid4(), account_id=account.id, amount=100)
        session.add(payment)
        await session.flush()

        admin_bcrypted_password = bcrypt_password(admin_password)
        test_admin = Admin(
            email=admin_email,
            password=admin_bcrypted_password,
            name=admin_name,
        )
        session.add(test_admin)
        await session.commit()

asyncio.run(main())
