import hashlib
import secrets
from datetime import timedelta
import jwt
from argon2 import PasswordHasher
from app.core.config import get_settings
from app.domain.time import now

hasher = PasswordHasher()


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def token():
    return secrets.token_urlsafe(48)


def access_token(user, session):
    return jwt.encode(
        {
            "sub": user.id,
            "sid": session.id,
            "iat": now(),
            "exp": now() + timedelta(minutes=15),
            "iss": "fitlife",
            "aud": "fitlife",
        },
        get_settings().secret_key,
        algorithm="HS256",
    )
