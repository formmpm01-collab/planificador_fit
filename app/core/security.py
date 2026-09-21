import hashlib
import secrets
from datetime import timedelta
import jwt
from argon2 import PasswordHasher
from cryptography.fernet import Fernet
from app.core.config import get_settings
from app.domain.time import now
from app.domain.errors import DomainError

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


def cipher():
    key = get_settings().encryption_key
    if not key:
        raise DomainError("Configura ENCRYPTION_KEY para conectar Google", 503, "not_configured")
    return Fernet(key.encode())
