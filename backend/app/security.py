import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

# Set SECRET_KEY in production, or tokens expire on every restart.
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
password_hasher = PasswordHash.recommended()


def create_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=2)
    return jwt.encode({"sub": str(user_id), "exp": expires},
                      SECRET_KEY, algorithm="HS256")
def read_token(token: str) -> int:
    payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    return int(payload["sub"])