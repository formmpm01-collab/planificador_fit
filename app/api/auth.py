import secrets
from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import EmailStr, Field, field_validator
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from argon2.exceptions import VerificationError
from app.schemas.resources import Input, valid_timezone
from app.api.deps import DB, Actor
from app.database.models import User, AuthSession
from app.core.security import hasher, digest, token, access_token
from app.core.config import get_settings
from app.core.admin import is_administrator
from app.domain.time import now, aware
from app.domain.errors import DomainError

router = APIRouter(prefix="/api", tags=["Identidad"])
DUMMY_HASH = hasher.hash("constant-time-invalid-password")


class Register(Input):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    name: str = Field(min_length=1, max_length=100)
    professional: bool = False


class Login(Input):
    email: EmailStr
    password: str = Field(max_length=128)


class Profile(Input):
    name: str = Field(min_length=1, max_length=100)
    timezone: str
    professional: bool
    _tz = field_validator("timezone")(valid_timezone)


def public(user):
    result = {key: getattr(user, key) for key in ("id", "email", "name", "timezone", "professional")}
    return {**result, "is_admin": is_administrator(user)}


def issue(db, user, response):
    refresh, csrf = token(), token()
    session = AuthSession(
        user_id=user.id,
        refresh_hash=digest(refresh),
        csrf_hash=digest(csrf),
        expires_at=now() + timedelta(days=30),
    )
    db.add(session)
    db.commit()
    cookies(response, refresh, csrf)
    return {"access_token": access_token(user, session), "token_type": "bearer", "user": public(user)}  # nosec B105


def cookies(response, refresh, csrf):
    for name, value, httponly in [("fitlife_refresh", refresh, True), ("fitlife_csrf", csrf, False)]:
        response.set_cookie(
            name,
            value,
            httponly=httponly,
            secure=get_settings().cookie_secure,
            samesite="strict",
            max_age=30 * 86400,
            path="/",
        )
    response.headers["Cache-Control"] = "no-store"


@router.post("/auth/register", status_code=201)
def register(body: Register, db: DB, response: Response):
    user = User(
        email=body.email.lower(),
        name=body.name,
        professional=body.professional,
        password_hash=hasher.hash(body.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DomainError("No se puede registrar ese correo", 409, "email_exists") from None
    return issue(db, user, response)


def sign_in(email, password, db, response):
    user = db.scalar(select(User).where(User.email == email.lower()))
    try:
        hasher.verify(user.password_hash if user else DUMMY_HASH, password)
    except VerificationError:
        raise DomainError("Correo o contraseña incorrectos", 401, "invalid_credentials") from None
    if not user:
        raise DomainError("Correo o contraseña incorrectos", 401, "invalid_credentials")
    if not user.active:
        raise DomainError("Esta cuenta está desactivada", 403, "account_disabled")
    return issue(db, user, response)


@router.post("/auth/login")
def login(body: Login, db: DB, response: Response):
    return sign_in(body.email, body.password, db, response)


@router.post("/auth/token")
def oauth_token(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DB, response: Response):
    return sign_in(form.username, form.password, db, response)


def refresh_session(request, db):
    refresh = request.cookies.get("fitlife_refresh", "")
    csrf = request.headers.get("X-CSRF-Token", "")
    origin = request.headers.get("origin")
    if not get_settings().origin_is_allowed(origin):
        raise DomainError("Origen no permitido", 403, "csrf")
    session = db.scalar(select(AuthSession).where(AuthSession.refresh_hash == digest(refresh)))
    if not session or session.revoked or aware(session.expires_at) <= now():
        raise DomainError("Sesión caducada", 401, "unauthorized")
    if not csrf or not secrets.compare_digest(digest(csrf), session.csrf_hash):
        raise DomainError("Protección CSRF: recarga la página", 403, "csrf")
    return session


@router.post("/auth/refresh")
def refresh(request: Request, response: Response, db: DB):
    session = refresh_session(request, db)
    old_hash = session.refresh_hash
    refresh_value, csrf = token(), token()
    result = db.execute(
        update(AuthSession)
        .where(
            AuthSession.id == session.id, AuthSession.refresh_hash == old_hash, AuthSession.revoked.is_(False)
        )
        .values(refresh_hash=digest(refresh_value), csrf_hash=digest(csrf))
    )
    if result.rowcount != 1:
        db.rollback()
        raise DomainError("La sesión ya se renovó", 401, "unauthorized")
    user = db.get(User, session.user_id)
    if not user or not user.active:
        raise DomainError("Esta cuenta está desactivada", 403, "account_disabled")
    db.commit()
    cookies(response, refresh_value, csrf)
    return {"access_token": access_token(user, session), "token_type": "bearer", "user": public(user)}  # nosec B105


@router.post("/auth/logout", status_code=204)
def logout(request: Request, response: Response, db: DB):
    session = refresh_session(request, db)
    session.revoked = True
    db.commit()
    response.delete_cookie("fitlife_refresh", path="/")
    response.delete_cookie("fitlife_csrf", path="/")


@router.get("/profile")
def profile(actor: Actor):
    return public(actor)


@router.put("/profile")
def edit_profile(body: Profile, db: DB, actor: Actor):
    for key, value in body.model_dump().items():
        setattr(actor, key, value)
    db.commit()
    return public(actor)
