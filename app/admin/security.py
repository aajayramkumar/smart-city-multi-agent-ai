
from datetime import datetime, timedelta, timezone

import jwt

from app.auth.security import (
    hash_password,
    verify_password,
    JWT_SECRET_KEY,
    JWT_ALGORITHM
)


ADMIN_ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_admin_access_token(data: dict) -> str:

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ADMIN_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "exp": expire,
        "role": "admin"
    })

    return jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def decode_admin_access_token(token: str) -> dict:

    payload = jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM]
    )

    if payload.get("role") != "admin":
        raise jwt.InvalidTokenError("Invalid admin token.")

    return payload
