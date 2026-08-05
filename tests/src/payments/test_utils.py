import hashlib
import uuid

from src.payments.utils import build_signature_string, check_signature


class TestPaymentSignature:
    def test_build_signature_string(self):
        transaction_id = uuid.uuid4()
        signature_string = build_signature_string(
            user_account_id=3,
            amount=150,
            transaction_id=transaction_id,
            user_id=42,
            secret_key="test-secret",
        )

        assert signature_string == f"3{150}{transaction_id}{42}test-secret"

    def test_check_signature_accepts_valid_signature(self):
        transaction_id = uuid.uuid4()
        signature_string = build_signature_string(
            user_account_id=3,
            amount=150,
            transaction_id=transaction_id,
            user_id=42,
            secret_key="test-secret",
        )
        signature = hashlib.sha256(signature_string.encode("utf-8")).hexdigest()

        assert check_signature(signature_string, signature)

    def test_check_signature_rejects_tampered_signature(self):
        signature_string = build_signature_string(
            user_account_id=3,
            amount=150,
            transaction_id=uuid.uuid4(),
            user_id=42,
            secret_key="test-secret",
        )
        wrong_signature = hashlib.sha256("tampered".encode("utf-8")).hexdigest()

        assert not check_signature(signature_string, wrong_signature)
