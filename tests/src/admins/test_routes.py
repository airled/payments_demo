from src.admins.utils import generate_jwt_token

from tests.src.fakes import build_admin_services, make_admin


def _login_payload():
    return {"email": "admin@example.com", "password": "secret"}


def test_login_returns_token(make_app):
    admin_services = build_admin_services([make_admin()])
    app = make_app(admin_services)

    request, response = app.test_client.post("/admins/login", json=_login_payload())

    assert response.status == 200
    assert response.json["token"]


def test_login_wrong_password_returns_400(make_app):
    admin_services = build_admin_services([make_admin()])
    app = make_app(admin_services)

    request, response = app.test_client.post(
        "/admins/login",
        json={**_login_payload(), "password": "wrong"},
    )

    assert response.status == 400


def test_me_returns_admin(make_app):
    admin_services = build_admin_services([make_admin(id=1)])
    app = make_app(admin_services)

    request, response = app.test_client.get(
        "/admins/me",
        headers={"Authorization": f"Bearer {generate_jwt_token(1)}"},
    )

    assert response.status == 200
    assert response.json == {"id": 1, "email": "admin@example.com", "name": "Admin"}


def test_me_without_token_returns_401(make_app):
    app = make_app(build_admin_services())

    request, response = app.test_client.get("/admins/me")

    assert response.status == 401
