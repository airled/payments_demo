from sanic.exceptions import BadRequest

from src.admins.services import AdminServices
from src.admins.utils import check_jwt_token
from src.custom_types import Err, Ok

from tests.src.fakes import FakeAdminRepo, make_admin


def _make_service(admins=None):
    return AdminServices(admin_repo=FakeAdminRepo(admins))


async def test_login_returns_token_for_valid_credentials():
    service = _make_service([make_admin(id=1)])

    result = await service.login(email="admin@example.com", password="secret")

    assert isinstance(result, Ok)
    assert check_jwt_token(result.value) == 1


async def test_login_wrong_password_returns_err():
    service = _make_service([make_admin(id=1)])

    result = await service.login(email="admin@example.com", password="wrong")

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_login_unknown_email_returns_err():
    service = _make_service()

    result = await service.login(email="nobody@example.com", password="secret")

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_get_admin_returns_admin():
    service = _make_service([make_admin(id=1)])

    result = await service.get_admin(1)

    assert isinstance(result, Ok)
    assert result.value.id == 1


async def test_get_admin_unknown_id_returns_err():
    service = _make_service()

    result = await service.get_admin(1)

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)
