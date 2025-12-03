# utils.py — хэширование, валидация, санитизация
from passlib.hash import argon2
import bleach
import os
import re
from datetime import datetime, timezone

# hashing helpers using Argon2 via passlib
def hash_password(plain: str) -> str:
    return argon2.hash(plain)

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return argon2.verify(plain, hashed)
    except Exception:
        return False

# sanitize user-controlled strings before returning in API
def sanitize_text(s: str) -> str:
    if s is None:
        return s
    # allow only simple tags (none in API responses really necessary)
    return bleach.clean(s, strip=True)

# simple username validation
def is_valid_username(u: str) -> bool:
    if not u:
        return False
    return bool(re.fullmatch(r'[A-Za-z0-9_.-]{3,30}', u))

# timestamp helper (UTC ISO)
def now_iso():
    return datetime.now(timezone.utc).isoformat()
