from src.admins.model import Admin
from src.admins.repo import AdminRepo
from src.custom_types import Ok, Err, Result
from sanic.exceptions import BadRequest

from src.utils import check_password
from src.admins.utils import generate_jwt_token

DUMMY_BCRYPTED_PASSWORD = '$2b$12$FCcPxzqibt8/Ub6uJZkoo.pD3bki4SdVNj0Ic4DTLQn3UNPYwdYOe'

class AdminServices:
    def __init__(self, admin_repo: AdminRepo):
        self.admin_repo = admin_repo

    async def login(self, email: str, password: str) -> Result[str, BadRequest]:
        admin = await self.admin_repo.find_admin_by_email(email)
        bcrypted_password = admin.password if admin else DUMMY_BCRYPTED_PASSWORD
        password_is_valid = check_password(password, bcrypted_password)
        if not admin or not password_is_valid:
            return Err(BadRequest("Invalid email or password"))

        jwt_token = generate_jwt_token(admin.id)
        return Ok(jwt_token)

    async def get_admin(self, admin_id) -> Result[Admin, BadRequest]:
        admin = await self.admin_repo.find_admin_by_id(admin_id)
        if admin:
            return Ok(admin)

        return Err(BadRequest("Invalid admin"))
