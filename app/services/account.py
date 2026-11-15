"""Personal account lifecycle; recovery secrets are never recoverable from storage."""
from argon2.exceptions import VerificationError
from datetime import timedelta
from sqlalchemy import delete, select, update
from app.database import models as m
from app.database.session import Base
from app.core.security import hasher, digest, token
from app.domain.errors import DomainError
from app.domain.time import now, aware
from app.core.config import get_settings
from app.services.erasure import queue, drain_pending


def verify_password(user, password):
    try:
        hasher.verify(user.password_hash, password)
    except VerificationError:
        raise DomainError('La contraseña actual no es correcta', 401, 'invalid_credentials') from None


def create_recovery_code(db, actor, password):
    if get_settings().app_env not in ('desktop', 'development'):
        raise DomainError('Los códigos sin correo están disponibles en las apps locales', 403, 'local_only')
    verify_password(actor, password)
    raw = token()
    db.execute(delete(m.RecoveryCode).where(m.RecoveryCode.user_id == actor.id))
    db.add(m.RecoveryCode(user_id=actor.id, code_hash=digest(raw)))
    db.add(m.Audit(actor_id=actor.id, owner_id=actor.id, resource='account', resource_id=actor.id,
                   action='recovery_code_created', snapshot=None))
    db.commit()
    return raw


def recover(db, email, code, password):
    if get_settings().app_env not in ('desktop', 'development'):
        raise DomainError('El código de recuperación no es válido', 401, 'invalid_recovery')
    user = db.scalar(select(m.User).where(m.User.email == email.lower()))
    reset = db.scalar(select(m.RecoveryCode).where(m.RecoveryCode.code_hash == digest(code)))
    if not user or not reset or reset.user_id != user.id or reset.used_at or aware(reset.created_at) + timedelta(days=365) <= now():
        raise DomainError('El código de recuperación no es válido', 401, 'invalid_recovery')
    result = db.execute(update(m.RecoveryCode).where(m.RecoveryCode.id == reset.id,
                                                    m.RecoveryCode.used_at.is_(None)).values(used_at=now()))
    if result.rowcount != 1:
        db.rollback()
        raise DomainError('El código de recuperación no es válido', 401, 'invalid_recovery')
    user.password_hash = hasher.hash(password)
    db.execute(update(m.AuthSession).where(m.AuthSession.user_id == user.id).values(revoked=True))
    db.execute(update(m.PasswordReset).where(m.PasswordReset.user_id == user.id).values(used_at=now()))
    db.add(m.Audit(actor_id=user.id, owner_id=user.id, resource='account', resource_id=user.id,
                   action='recovery_code_used', snapshot=None))
    db.commit()


def delete_account(db, actor, password):
    verify_password(actor, password)
    # Reverse FK order includes audit, journals, sessions and all future owned tables.
    # No retained audit snapshot may contain a deleted person's records.
    for table in reversed(Base.metadata.sorted_tables):
        if table.name == 'users':
            continue
        predicates = [table.c[key] == actor.id for key in ('owner_id', 'user_id', 'actor_id') if key in table.c]
        if predicates:
            from sqlalchemy import or_
            db.execute(delete(table).where(or_(*predicates)))
    db.execute(delete(m.User).where(m.User.id == actor.id))
    queue(db, actor.id)
    db.commit()
    drain_pending()
