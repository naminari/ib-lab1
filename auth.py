# auth.py — JWT creation/verification (uses PyJWT directly)
import os
import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "change_me")
JWT_ALG = os.getenv("JWT_ALG", "HS256")
JWT_EXP = int(os.getenv("JWT_EXP_SECONDS", "3600"))

def create_token(sub: str, extra: dict | None = None) -> str:
    payload = {
        "sub": str(sub),
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(seconds=JWT_EXP)
    }
    if extra:
        payload.update(extra)
    token = jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALG)
    # PyJWT returns str in v2+
    return token

def decode_token(token: str) -> dict:
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALG])
        return data
    except jwt.ExpiredSignatureError:
        raise ValueError("token_expired")
    except Exception:
        raise ValueError("invalid_token")
