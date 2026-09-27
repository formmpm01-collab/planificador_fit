from typing import Annotated
import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.database.models import User, AuthSession
from app.core.config import get_settings
from app.domain.time import now, aware
from app.domain.errors import DomainError

oauth = OAuth2PasswordBearer(tokenUrl="/api/auth/token")
DB = Annotated[Session, Depends(get_db)]


def current_user(db: DB, token: Annotated[str, Depends(oauth)]):
    try:
        claims = jwt.decode(
            token,
            get_settings().secret_key,
            algorithms=["HS256"],
            issuer="fitlife",
            audience="fitlife",
            options={"require": ["exp", "sub", "sid"]},
        )
        session = db.get(AuthSession, claims["sid"])
        if (
            not session
            or session.revoked
            or session.user_id != claims["sub"]
            or aware(session.expires_at) <= now()
        ):
            raise ValueError()
        user = db.get(User, session.user_id)
        if not user or not user.active:
            raise ValueError()
        # Support sessions act as the selected user, while writes retain the
        # original administrator in the audit trail.
        user.support_actor_id = session.impersonator_id
        return user
    except jwt.PyJWTError, ValueError:
        raise DomainError("Sesión caducada. Inicia sesión de nuevo", 401, "unauthorized") from None


Actor = Annotated[User, Depends(current_user)]
