from src.users.utils import generate_jwt_token

from tests.src.fakes import (
    build_account_services,
    build_payment_services,
    build_user_services,
    make_account,
    make_payment,
    make_user,
)


def _login_payload():
    return {"email": "user@example.com", "password": "secret"}


def _auth_headers(user_id):
    return {"Authorization": f"Bearer {generate_jwt_token(user_id)}"}


def test_login_returns_token(make_app):
    user_services = build_user_services([make_user()])
    app = make_app(user_services)

    request, response = app.test_client.post("/users/login", json=_login_payload())

    assert response.status == 200
    assert response.json["token"]


def test_login_wrong_password_returns_400(make_app):
    user_services = build_user_services([make_user()])
    app = make_app(user_services)

    request, response = app.test_client.post(
        "/users/login",
        json={**_login_payload(), "password": "wrong"},
    )

    assert response.status == 400


def test_login_unknown_email_returns_400(make_app):
    app = make_app(build_user_services())

    request, response = app.test_client.post("/users/login", json=_login_payload())

    assert response.status == 400


def test_me_returns_user(make_app):
    user_services = build_user_services([make_user(id=1)])
    app = make_app(user_services)

    request, response = app.test_client.get("/users/me", headers=_auth_headers(1))

    assert response.status == 200
    assert response.json == {"id": 1, "email": "user@example.com", "name": "User"}


def test_me_without_token_returns_401(make_app):
    app = make_app(build_user_services())

    request, response = app.test_client.get("/users/me")

    assert response.status == 401


def test_me_unknown_user_returns_400(make_app):
    app = make_app(build_user_services())

    request, response = app.test_client.get("/users/me", headers=_auth_headers(999))

    assert response.status == 400


def test_accounts_returns_list(make_app):
    user_services = build_user_services([make_user(id=1)])
    account_services = build_account_services(
        [make_account(user_id=1, user_account_id=100, balance=50)]
    )
    app = make_app(user_services, account_services)

    request, response = app.test_client.get(
        "/users/accounts",
        headers=_auth_headers(1),
    )

    assert response.status == 200
    assert response.json == [{"user_account_id": 100, "balance": 50}]


def test_payments_returns_list(make_app):
    payment = make_payment(amount=50)
    user_services = build_user_services([make_user(id=1)])
    payment_services = build_payment_services([payment])
    app = make_app(user_services, payment_services)

    request, response = app.test_client.get(
        "/users/payments",
        headers=_auth_headers(1),
    )

    assert response.status == 200
    assert response.json == [{"id": str(payment.id), "amount": 50}]
