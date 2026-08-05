from sanic.exceptions import BadRequest

from src.custom_types import Err, Ok
from src.users.services import UserServices
from src.users.utils import check_jwt_token
from src.utils import check_password

from tests.src.fakes import FakeUserRepo, make_user


def _make_service(users=None):
    return UserServices(user_repo=FakeUserRepo(users))


class _RaisingUserRepo(FakeUserRepo):
    async def create_user(self, email, password, name):
        raise RuntimeError("db down")


async def test_get_users_returns_all_users():
    user = make_user(id=1)
    service = _make_service([user])

    result = await service.get_users(offset=0, limit=10)

    assert result == Ok([user])


async def test_login_returns_token_for_valid_credentials():
    service = _make_service([make_user(id=1)])

    result = await service.login(email="user@example.com", password="secret")

    assert isinstance(result, Ok)
    assert check_jwt_token(result.value) == 1


async def test_login_wrong_password_returns_err():
    service = _make_service([make_user(id=1)])

    result = await service.login(email="user@example.com", password="wrong")

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_login_unknown_email_returns_err():
    service = _make_service()

    result = await service.login(email="nobody@example.com", password="secret")

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_get_user_returns_user():
    service = _make_service([make_user(id=1)])

    result = await service.get_user(1)

    assert isinstance(result, Ok)
    assert result.value.id == 1


async def test_get_user_unknown_id_returns_err():
    service = _make_service()

    result = await service.get_user(1)

    assert isinstance(result, Err)
    assert isinstance(result.error, BadRequest)


async def test_create_user_returns_created_user():
    service = _make_service()

    result = await service.create_user(
        email="new@example.com",
        password="secret",
        name="New User",
    )

    assert isinstance(result, Ok)
    assert result.value.email == "new@example.com"
    assert result.value.name == "New User"
    assert check_password("secret", result.value.password)


async def test_create_user_returns_err_when_repo_raises():
    service = UserServices(user_repo=_RaisingUserRepo())

    result = await service.create_user(
        email="new@example.com",
        password="secret",
        name="New User",
    )

    assert isinstance(result, Err)
    assert "db down" in str(result.error)


async def test_delete_user_deletes_existing_user():
    repo = FakeUserRepo([make_user(id=1)])
    service = UserServices(user_repo=repo)

    result = await service.delete_user(1)

    assert result == Ok(None)
    assert repo._users == []


async def test_delete_user_unknown_id_returns_err():
    service = _make_service()

    result = await service.delete_user(1)

    assert isinstance(result, Err)


async def test_update_user_updates_fields():
    repo = FakeUserRepo([make_user(id=1)])
    service = UserServices(user_repo=repo)

    result = await service.update_user(
        id=1,
        email="updated@example.com",
        password=None,
        name="Updated",
    )

    assert isinstance(result, Ok)
    assert result.value.email == "updated@example.com"
    assert result.value.name == "Updated"


async def test_update_user_unknown_id_returns_err():
    service = _make_service()

    result = await service.update_user(
        id=1,
        email=None,
        password=None,
        name=None,
    )

    assert isinstance(result, Err)
