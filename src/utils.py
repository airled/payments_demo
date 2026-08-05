import bcrypt

def bcrypt_password(password: str):
    password_bytes = password.encode("utf-8")
    bcrypted_password = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return bcrypted_password.decode("utf-8")

def check_password(password: str, bcrypted_password: str):
    password_bytes = password.encode("utf-8")
    bcrypted_password_bytes = bcrypted_password.encode("utf-8")
    return bcrypt.checkpw(password_bytes, bcrypted_password_bytes)
