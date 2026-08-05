import jwt

from src.admins.utils import check_jwt_token, generate_jwt_token


class TestAdminJwtToken:
    def test_round_trip(self):
        token = generate_jwt_token(3)

        assert check_jwt_token(token) == 3

    def test_empty_token_is_rejected(self):
        assert check_jwt_token("") is False

    def test_garbage_token_is_rejected(self):
        assert check_jwt_token("not.a.jwt") is False

    def test_token_signed_with_different_secret_is_rejected(self):
        token = jwt.encode({"id": 3}, "a-different-secret", algorithm="HS256")

        assert check_jwt_token(token) is False
