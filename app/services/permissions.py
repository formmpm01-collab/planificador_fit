from sqlalchemy import select, or_, and_
from app.database.models import Link
from app.domain.errors import DomainError


def authorize(db, actor, owner_id, scope=None, write=False, professional_write=False):
    if actor.id == owner_id:
        return
    if not scope or not actor.professional or (write and not professional_write):
        raise DomainError("No tienes acceso a estos datos", 403, "forbidden")
    links = db.scalars(
        select(Link).where(
            Link.professional_id == actor.id, Link.client_id == owner_id, Link.status == "active"
        )
    ).all()
    if not any(scope in link.scopes for link in links):
        raise DomainError("El cliente no ha autorizado este acceso", 403, "forbidden")


def linked(db, a, b):
    return (
        db.scalar(
            select(Link.id).where(
                Link.status == "active",
                or_(
                    and_(Link.professional_id == a, Link.client_id == b),
                    and_(Link.professional_id == b, Link.client_id == a),
                ),
            )
        )
        is not None
    )
