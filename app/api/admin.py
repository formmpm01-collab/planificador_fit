"""Administrative account metadata only. Health records remain subject to normal permissions."""

from fastapi import APIRouter, Query
from pydantic import Field
from sqlalchemy import func, select, update

from app.api.deps import Actor, DB
from app.core.admin import ADMIN_EMAIL, is_administrator
from app.database.models import Audit, AuthSession, User
from app.domain.errors import DomainError
from app.domain.time import now
from app.schemas.resources import Input

router = APIRouter(prefix="/api/admin", tags=["Administración"])


class AccountState(Input):
    active: bool = Field()


def require_admin(actor):
    if not is_administrator(actor):
        raise DomainError("Acceso reservado a administración", 403, "forbidden")


def account_view(user):
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "professional": user.professional,
        "is_admin": is_administrator(user),
        "active": user.active,
        "created_at": user.created_at,
    }


@router.get("/overview")
def overview(db: DB, actor: Actor):
    require_admin(actor)
    return {
        "users": db.scalar(select(func.count()).select_from(User)),
        "active_users": db.scalar(select(func.count()).select_from(User).where(User.active.is_(True))),
        "professionals": db.scalar(select(func.count()).select_from(User).where(User.professional.is_(True))),
        "admins": db.scalar(select(func.count()).select_from(User).where(
            User.is_admin.is_(True), User.active.is_(True), func.lower(User.email) == ADMIN_EMAIL
        )),
    }


@router.get("/users")
def users(
    db: DB,
    actor: Actor,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    require_admin(actor)
    rows = db.scalars(select(User).order_by(User.created_at.desc(), User.id).offset(offset).limit(limit))
    return {"items": [account_view(row) for row in rows], "offset": offset, "limit": limit}


@router.patch("/users/{ident}")
def set_account_state(ident: str, body: AccountState, db: DB, actor: Actor):
    require_admin(actor)
    target = db.scalar(select(User).where(User.id == ident).with_for_update())
    if not target:
        raise DomainError("Cuenta no encontrada", 404, "not_found")
    if target.id == actor.id and not body.active:
        raise DomainError("No puedes desactivar tu propia cuenta", 409, "self_disable")
    if target.active == body.active:
        return account_view(target)
    target.active = body.active
    if not body.active:
        db.execute(update(AuthSession).where(AuthSession.user_id == target.id).values(revoked=True))
    db.add(
        Audit(
            actor_id=actor.id,
            owner_id=target.id,
            resource="account",
            resource_id=target.id,
            action="activate" if body.active else "deactivate",
            version=1,
            snapshot={"active": body.active, "at": now().isoformat()},
        )
    )
    db.commit()
    return account_view(target)
