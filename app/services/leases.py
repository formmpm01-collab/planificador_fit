from contextlib import contextmanager
from datetime import timedelta
from sqlalchemy import update, delete
from sqlalchemy.exc import IntegrityError
from app.database.models import Lease
from app.core.security import token
from app.domain.time import now
from app.domain.errors import DomainError


@contextmanager
def lease(db, key, seconds=180):
    value = token()
    changed = db.execute(
        update(Lease)
        .where(Lease.key == key, Lease.expires_at < now())
        .values(token=value, expires_at=now() + timedelta(seconds=seconds))
    ).rowcount
    if not changed:
        db.add(Lease(key=key, token=value, expires_at=now() + timedelta(seconds=seconds)))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DomainError("La operación ya está en curso", 409, "busy") from None
    try:
        yield
    finally:
        db.rollback()
        db.execute(delete(Lease).where(Lease.key == key, Lease.token == value))
        db.commit()
