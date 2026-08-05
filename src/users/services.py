from typing import Never

from src.custom_types import Ok, Err, Result
from src.users.model import User
from src.users.repo import UserRepo
from sanic.exceptions import BadRequest

from src.utils import check_password
from src.users.utils import generate_jwt_token

DUMMY_BCRYPTED_PASSWORD = '$2b$12$FCcPxzqibt8/Ub6uJZkoo.pD3bki4SdVNj0Ic4DTLQn3UNPYwdYOe'

class UserServices:
    def __init__(self, user_repo: UserRepo):
        self.user_repo = user_repo

    async def get_users(
        self,
        offset: int,
        limit: int,
    ) -> Result[list[User], Never]:
        accounts = await self.user_repo.all(offset, limit)
        return Ok(accounts)

    async def login(
        self,
        email: str,
        password: str
    ) -> Result[str, BadRequest]:
        user = await self.user_repo.find_user_by_email(email)
        bcrypted_password = user.password if user else DUMMY_BCRYPTED_PASSWORD
        password_is_valid = check_password(password, bcrypted_password)
        if not user or not password_is_valid:
            return Err(BadRequest("Invalid email or password"))

        jwt_token = generate_jwt_token(user.id)
        return Ok(jwt_token)

    async def get_user(self, user_id) -> Result[User, BadRequest]:
        user = await self.user_repo.find_user_by_id(user_id)
        if user:
            return Ok(user)

        return Err(BadRequest("Invalid user"))

    async def create_user(
        self,
        email: str,
        password: str,
        name: str
    ) -> Result[User, BadRequest]:
        try:
            user = await self.user_repo.create_user(
                email=email,
                password=password,
                name=name
            )
            return Ok(user)
        except Exception as e:
            return Err(BadRequest(f"{e}"))

    async def delete_user(self, id: int) -> Result[None, BadRequest]:
        user_result = await self.get_user(id)
        if isinstance(user_result, Err):
            return user_result

        try:
            await self.user_repo.delete_user(id)
            return Ok(None)
        except Exception as e:
            return Err(BadRequest(f"{e}"))

    async def update_user(
        self,
        id: int,
        email: str | None,
        password: str | None,
        name: str | None,
    ) -> Result[User, BadRequest]:
        user_result = await self.get_user(id)
        if isinstance(user_result, Err):
            return user_result

        try:
            user = await self.user_repo.update_user(
                id=id,
                email=email,
                password=password,
                name=name
            )
            return Ok(user)
        except Exception as e:
            return Err(BadRequest(f"{e}"))
