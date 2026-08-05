from src.utils import bcrypt_password, check_password


class TestBcryptPassword:
    def test_round_trip(self):
        password = "secret123"
        hashed = bcrypt_password(password)

        assert hashed != password
        assert check_password(password, hashed)

    def test_wrong_password_is_rejected(self):
        hashed = bcrypt_password("correct-password")

        assert not check_password("wrong-password", hashed)

    def test_hashes_are_salted(self):
        assert bcrypt_password("same-password") != bcrypt_password("same-password")
