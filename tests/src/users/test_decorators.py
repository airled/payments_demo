from types import SimpleNamespace

from sanic import response

from src.users.decorators import user_protected
from src.users.utils import generate_jwt_token


async def test_user_protected_allows_valid_token():
    request = SimpleNamespace(token=generate_jwt_token(5), ctx=SimpleNamespace())

    async def handler(request):
        return response.text("ok")

    resp = await user_protected(handler)(request)

    assert request.ctx.user_id == 5
    assert resp.status == 200


async def test_user_protected_rejects_invalid_token():
    request = SimpleNamespace(token="invalid-token", ctx=SimpleNamespace())
    called = False

    async def handler(request):
        nonlocal called
        called = True
        return response.text("ok")

    resp = await user_protected(handler)(request)

    assert resp.status == 401
    assert not called
