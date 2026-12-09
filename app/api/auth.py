import secrets
from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import EmailStr, Field, field_validator
from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError
from argon2.exceptions import VerificationError
from app.schemas.resources import Input, valid_timezone
from app.api.deps import DB, Actor
from app.database.models import User, AuthSession, PasswordReset, RecoveryCode, Audit
from app.core.security import hasher, digest, token, access_token
from app.core.config import get_settings
from app.domain.time import now, aware
from app.domain.errors import DomainError
from app.services.municipalities import municipality
from app.services.password_reset import reset_link, send as send_reset

router = APIRouter(prefix="/api", tags=["Identidad"])
DUMMY_HASH = hasher.hash("constant-time-invalid-password")


class Register(Input):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    name: str = Field(min_length=1, max_length=100)


    municipality: str | None = Field(default=None,pattern=r"^\d{5}$")

    @field_validator('municipality')
    @classmethod
    def known_municipality(cls,value):
        if value is not None:
            municipality(value)
        return value


class Login(Input):
    email: EmailStr
    password: str = Field(max_length=128)


class Profile(Input):
    name: str = Field(min_length=1, max_length=100)
    timezone: str
    _tz = field_validator("timezone")(valid_timezone)


class PasswordResetRequest(Input):
    email: EmailStr


class PasswordResetConfirm(Input):
    token: str = Field(min_length=32, max_length=256)
    password: str = Field(min_length=12, max_length=128)


class PasswordChange(Input):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=128)


def public(user):
    return {key: getattr(user, key) for key in ("id", "email", "name", "timezone")}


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
        password_hash=hasher.hash(body.password),
        weather_municipality=body.municipality,
        weather_version=1 if body.municipality else 0,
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
    return issue(db, user, response)


@router.post("/auth/login")
def login(body: Login, db: DB, response: Response):
    return sign_in(body.email, body.password, db, response)


@router.post("/auth/token")
def oauth_token(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DB, response: Response):
    return sign_in(form.username, form.password, db, response)


@router.get('/auth/recovery-options')
def recovery_options():
    settings = get_settings()
    return {'email_recovery':settings.app_env == 'development' or bool(settings.smtp_host and settings.smtp_from),
            'offline_code':settings.app_env in ('desktop', 'development')}


@router.post("/auth/password-reset/request", status_code=202)
def request_password_reset(body: PasswordResetRequest, db: DB):
    message = "Si existe una cuenta, recibirás instrucciones para recuperar el acceso"
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user:
        return {"message": message}
    raw_token = token()
    db.execute(
        update(PasswordReset)
        .where(PasswordReset.user_id == user.id, PasswordReset.used_at.is_(None))
        .values(used_at=now())
    )
    reset = PasswordReset(
        user_id=user.id,
        token_hash=digest(raw_token),
        expires_at=now() + timedelta(minutes=30),
    )
    db.add(reset)
    db.commit()
    settings = get_settings()
    link = reset_link(settings, raw_token)
    if settings.app_env == "development":
        return {"message": message, "reset_token": raw_token, "reset_url": link}
    send_reset(settings, user.email, link)
    return {"message": message}


@router.post("/auth/password-reset/confirm", status_code=204)
def confirm_password_reset(body: PasswordResetConfirm, db: DB):
    reset = db.scalar(select(PasswordReset).where(PasswordReset.token_hash == digest(body.token)).with_for_update())
    if not reset or reset.used_at or aware(reset.expires_at) <= now():
        raise DomainError("El enlace de recuperación no es válido o ha caducado", 401, "invalid_reset")
    user = db.get(User, reset.user_id)
    if not user:
        raise DomainError("El enlace de recuperación no es válido o ha caducado", 401, "invalid_reset")
    reset.used_at = now()
    user.password_hash = hasher.hash(body.password)
    db.execute(delete(RecoveryCode).where(RecoveryCode.user_id == user.id))
    db.execute(update(AuthSession).where(AuthSession.user_id == user.id).values(revoked=True))
    db.add(
        Audit(
            actor_id=user.id,
            owner_id=user.id,
            resource="account",
            resource_id=user.id,
            action="password_reset",
            version=None,
            snapshot=None,
        )
    )
    db.commit()


@router.post("/auth/password/change", status_code=204)
def change_password(body: PasswordChange, db: DB, actor: Actor):
    try:
        hasher.verify(actor.password_hash, body.current_password)
    except VerificationError:
        raise DomainError("La contraseña actual no es correcta", 401, "invalid_credentials") from None
    actor.password_hash = hasher.hash(body.new_password)
    db.execute(delete(RecoveryCode).where(RecoveryCode.user_id == actor.id))
    db.execute(update(AuthSession).where(AuthSession.user_id == actor.id).values(revoked=True))
    db.add(
        Audit(
            actor_id=actor.id,
            owner_id=actor.id,
            resource="account",
            resource_id=actor.id,
            action="password_change",
            version=None,
            snapshot=None,
        )
    )
    db.commit()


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
