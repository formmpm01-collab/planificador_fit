from datetime import timedelta
from typing import Literal
from fastapi import APIRouter
from pydantic import Field
from sqlalchemy import select, or_
from app.api.deps import DB, Actor
from app.schemas.resources import Input
from app.database.models import Link, User, Notification
from app.core.security import token, digest
from app.core.config import get_settings
from app.domain.time import now, aware
from app.domain.errors import DomainError
from app.services.resources import serialize

router = APIRouter(prefix="/api", tags=["Colaboración"])


class Invitation(Input):
    scopes: list[Literal["training", "nutrition"]] = Field(min_length=1, max_length=2)


class Accept(Invitation):
    token: str = Field(max_length=200)


@router.post("/invitations", status_code=201)
def invite(body: Invitation, db: DB, actor: Actor):
    if not actor.professional:
        raise DomainError("Activa el perfil profesional para invitar clientes", 403)
    value = token()
    link = Link(
        professional_id=actor.id,
        token_hash=digest(value),
        scopes=sorted(set(body.scopes)),
        expires_at=now() + timedelta(days=7),
    )
    db.add(link)
    db.commit()
    return {
        "id": link.id,
        "url": f"{get_settings().public_url}/#invite/{value}",
        "expires_at": link.expires_at,
    }


@router.get("/invitations/{value}")
def invitation_details(value: str, db: DB, actor: Actor):
    link = db.scalar(select(Link).where(Link.token_hash == digest(value), Link.status == "pending"))
    if not link or aware(link.expires_at) <= now():
        raise DomainError("Invitación caducada o utilizada", 404)
    return {"professional": db.get(User, link.professional_id).name, "scopes": link.scopes}


@router.post("/invitations/accept")
def accept(body: Accept, db: DB, actor: Actor):
    link = db.scalar(select(Link).where(Link.token_hash == digest(body.token)).with_for_update())
    if not link or link.status != "pending" or aware(link.expires_at) <= now():
        raise DomainError("Invitación caducada o utilizada", 409)
    if link.professional_id == actor.id or not set(body.scopes) <= set(link.scopes):
        raise DomainError("Permisos no válidos", 422)
    link.client_id, link.status, link.scopes = actor.id, "active", sorted(set(body.scopes))
    db.add(Notification(owner_id=link.professional_id, content=f"{actor.name} ha aceptado tu invitación"))
    db.commit()
    return {"id": link.id, "status": link.status}


@router.get("/links")
def links(db: DB, actor: Actor):
    items = []
    for link in db.scalars(
        select(Link).where(or_(Link.professional_id == actor.id, Link.client_id == actor.id))
    ):
        other_id = link.client_id if link.professional_id == actor.id else link.professional_id
        other = db.get(User, other_id) if other_id else None
        items.append(
            {
                "id": link.id,
                "professional_id": link.professional_id,
                "client_id": link.client_id,
                "name": other.name if other else "Invitación pendiente",
                "status": link.status,
                "scopes": link.scopes,
            }
        )
    return {"items": items}


@router.delete("/links/{ident}", status_code=204)
def revoke(ident: str, db: DB, actor: Actor):
    link = db.get(Link, ident)
    if not link or actor.id not in (link.client_id, link.professional_id):
        raise DomainError("Vínculo no encontrado", 404)
    link.status = "revoked"
    db.commit()


@router.get("/notifications")
def notifications(db: DB, actor: Actor):
    return {
        "items": [
            serialize(n)
            for n in db.scalars(
                select(Notification)
                .where(Notification.owner_id == actor.id)
                .order_by(Notification.created_at.desc())
                .limit(100)
            )
        ]
    }


@router.post("/notifications/{ident}/read", status_code=204)
def mark_read(ident: str, db: DB, actor: Actor):
    row = db.get(Notification, ident)
    if not row or row.owner_id != actor.id:
        raise DomainError("Notificación no encontrada", 404)
    row.read = True
    db.commit()
