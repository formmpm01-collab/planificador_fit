import base64
import hashlib
import json
from datetime import timedelta
from typing import Literal
from urllib.parse import urlencode
from fastapi import APIRouter
from fastapi.responses import RedirectResponse
from sqlalchemy import select, delete
from app.api.deps import DB, Actor
from app.database import models as m
from app.core.config import get_settings
from app.core.security import token, digest, cipher
from app.domain.errors import DomainError
from app.domain.time import now, aware
from app.schemas.resources import Input
from app.integrations.google import GoogleClient, token_exchange, GoogleError
from app.services.google_sync import synchronize, resolve_conflict
from app.services.resources import serialize

router = APIRouter(prefix="/api/google", tags=["Google Calendar"])


@router.get("/status")
def status(db: DB, actor: Actor):
    conn = db.scalar(select(m.CalendarConnection).where(m.CalendarConnection.owner_id == actor.id))
    return {
        "configured": bool(get_settings().google_client_id and get_settings().encryption_key),
        "connected": bool(conn and conn.status == "connected"),
        "error": conn.last_error if conn else None,
    }


@router.post("/connect")
def connect(db: DB, actor: Actor):
    settings = get_settings()
    if not settings.google_client_id or not settings.google_client_secret:
        raise DomainError("Configura las credenciales Google en el servidor", 503, "not_configured")
    value, verifier = token(), token()
    cipher()
    db.add(
        m.OAuthState(
            state_hash=digest(value),
            owner_id=actor.id,
            verifier=cipher().encrypt(verifier.encode()).decode(),
            expires_at=now() + timedelta(minutes=10),
        )
    )
    db.commit()
    query = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "https://www.googleapis.com/auth/calendar.events https://www.googleapis.com/auth/calendar.calendarlist.readonly",
        "access_type": "offline",
        "prompt": "consent",
        "state": value,
        "code_challenge": base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .rstrip(b"=")
        .decode(),
        "code_challenge_method": "S256",
    }
    return {"url": "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(query)}


@router.get("/callback")
def callback(db: DB, state: str, code: str | None = None, error: str | None = None):
    row = db.get(m.OAuthState, digest(state))
    if not row or aware(row.expires_at) <= now():
        raise DomainError("Autorización caducada o inválida", 400, "oauth_state")
    owner, verifier = row.owner_id, cipher().decrypt(row.verifier.encode()).decode()
    result = db.execute(delete(m.OAuthState).where(m.OAuthState.state_hash == digest(state)))
    db.commit()
    if result.rowcount != 1:
        raise DomainError("Autorización ya utilizada", 400, "oauth_state")
    if error or not code:
        return RedirectResponse("/#settings?google=cancelled", status_code=303)
    data = token_exchange(
        {
            "code": code,
            "code_verifier": verifier,
            "grant_type": "authorization_code",
            "redirect_uri": get_settings().google_redirect_uri,
        }
    )
    conn = db.scalar(select(m.CalendarConnection).where(m.CalendarConnection.owner_id == owner))
    if not data.get("refresh_token"):
        raise DomainError("Google no entregó acceso offline; vuelve a autorizar la conexión", 400)
    data["expires_at"] = now().timestamp() + data.get("expires_in", 3600)
    encrypted = cipher().encrypt(json.dumps(data).encode()).decode()
    if conn:
        conn.tokens, conn.status, conn.last_error = encrypted, "connected", None
    else:
        db.add(m.CalendarConnection(owner_id=owner, tokens=encrypted))
    db.commit()
    return RedirectResponse("/#settings?google=connected", status_code=303)


@router.delete("/connection", status_code=204)
def disconnect(db: DB, actor: Actor):
    conn = db.scalar(select(m.CalendarConnection).where(m.CalendarConnection.owner_id == actor.id))
    if conn:
        conn.status, conn.tokens = "disconnected", ""
    db.commit()


@router.get("/calendars")
def calendars(db: DB, actor: Actor):
    return {
        "items": [
            serialize(c)
            for c in db.scalars(select(m.GoogleCalendar).where(m.GoogleCalendar.owner_id == actor.id))
        ]
    }


@router.post("/calendars/refresh")
def refresh_calendars(db: DB, actor: Actor):
    remote = GoogleClient(db, actor.id).calendars()
    for item in remote:
        row = db.scalar(
            select(m.GoogleCalendar).where(
                m.GoogleCalendar.owner_id == actor.id, m.GoogleCalendar.google_id == item["id"]
            )
        )
        values = {
            "name": item.get("summary", "Calendario")[:200],
            "writable": item.get("accessRole") in ("owner", "writer"),
        }
        if row:
            row.name, row.writable = values["name"], values["writable"]
        else:
            db.add(m.GoogleCalendar(owner_id=actor.id, google_id=item["id"], **values))
    db.commit()
    return calendars(db, actor)


class Selection(Input):
    selected: bool


@router.put("/calendars/{ident}")
def select_calendar(ident: str, body: Selection, db: DB, actor: Actor):
    row = db.get(m.GoogleCalendar, ident)
    if not row or row.owner_id != actor.id:
        raise DomainError("Calendario no encontrado", 404)
    row.selected = body.selected
    db.commit()
    return serialize(row)


@router.post("/sync")
def sync(db: DB, actor: Actor):
    try:
        return synchronize(db, actor.id)
    except GoogleError as exc:
        raise DomainError(
            f"Google no está disponible (HTTP {exc.status}); se conservan los cambios pendientes", 502
        ) from None


@router.get("/conflicts")
def conflicts(db: DB, actor: Actor):
    return {
        "items": [serialize(c) for c in db.scalars(select(m.Conflict).where(m.Conflict.owner_id == actor.id))]
    }


class Resolution(Input):
    choice: Literal["local", "remote"]


@router.post("/conflicts/{ident}/resolve")
def resolve(ident: str, body: Resolution, db: DB, actor: Actor):
    return resolve_conflict(db, actor, ident, body.choice)
