import uuid

import pytest
from sanic import Sanic

from src.admins.routes import admin_routes
from src.payments.routes import payment_routes
from src.users.routes import user_routes


@pytest.fixture
def make_app():
    def _make_app(*services):
        app = Sanic(f"test-app-{uuid.uuid4().hex}")

        app.blueprint(user_routes)
        app.blueprint(admin_routes)
        app.blueprint(payment_routes)

        @app.before_server_start
        async def _override_dependencies(_app, _loop):
            for service in services:
                _app.ext.dependency(service)

        return app

    return _make_app
