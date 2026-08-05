import jwt

from src.users.utils import check_jwt_token, generate_jwt_token


class TestUserJwtToken:
    def test_round_trip(self):
        token = generate_jwt_token(7)

        assert check_jwt_token(token) == 7

    def test_empty_token_is_rejected(self):
        assert check_jwt_token("") is False

    def test_garbage_token_is_rejected(self):
        assert check_jwt_token("not.a.jwt") is False

    def test_token_signed_with_different_secret_is_rejected(self):
        token = jwt.encode({"id": 7}, "a-different-secret", algorithm="HS256")

        assert check_jwt_token(token) is False
