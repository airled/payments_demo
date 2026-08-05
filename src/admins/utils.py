import jwt
import os
from dotenv import load_dotenv

load_dotenv()

ADMIN_JWT_SECRET = os.environ["ADMIN_JWT_SECRET"]

def generate_jwt_token(user_id: int):
    return jwt.encode({"id": user_id}, ADMIN_JWT_SECRET, algorithm="HS256")

def check_jwt_token(encoded_token: str):
    if not encoded_token:
        return False

    try:
        decoded_token = jwt.decode(encoded_token, ADMIN_JWT_SECRET, algorithms="HS256")
        return int(decoded_token['id'])
    except jwt.exceptions.InvalidTokenError:
        return False
