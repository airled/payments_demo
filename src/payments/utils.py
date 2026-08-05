import uuid
import hashlib

def build_signature_string(
    user_account_id: int,
    amount: int,
    transaction_id: uuid.UUID,
    user_id: int,
    secret_key: str,
) -> str:
    return f"{user_account_id}{amount}{transaction_id}{user_id}{secret_key}"

def check_signature(string: str, signature: str) -> bool:
    hashed_string = hashlib.sha256(string.encode('utf-8')).hexdigest()
    return hashed_string == signature
