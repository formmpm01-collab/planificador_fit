"""Atomic credential changes, independent of HTTP and database row-lock support."""
from sqlalchemy import select, update, delete
from app.database.models import User, PasswordReset, RecoveryCode, AuthSession, Audit
from app.core.security import digest, hasher
from app.domain.errors import DomainError
from app.domain.time import now, aware
from app.services.account import verify_password


def _revoke(db, user_id):
    db.execute(delete(RecoveryCode).where(RecoveryCode.user_id == user_id))
    db.execute(update(AuthSession).where(AuthSession.user_id == user_id).values(revoked=True))
    db.execute(update(PasswordReset).where(PasswordReset.user_id == user_id,
                                         PasswordReset.used_at.is_(None)).values(used_at=now()))


def _audit(db, user_id, action):
    db.add(Audit(actor_id=user_id, owner_id=user_id, resource='account',
                 resource_id=user_id, action=action, version=None, snapshot=None))


def reset_password(db, token, password):
    reset = db.scalar(select(PasswordReset).where(PasswordReset.token_hash == digest(token)))
    if not reset or reset.used_at or aware(reset.expires_at) <= now():
        raise DomainError('El enlace de recuperación no es válido o ha caducado', 401, 'invalid_reset')
    # Hash before the write transaction, then atomically claim the one-use capability.
    encoded = hasher.hash(password)
    changed = db.execute(update(PasswordReset).where(
        PasswordReset.id == reset.id, PasswordReset.used_at.is_(None),
        PasswordReset.expires_at > now()).values(used_at=now()))
    if changed.rowcount != 1:
        db.rollback()
        raise DomainError('El enlace de recuperación no es válido o ha caducado', 401, 'invalid_reset')
    user = db.get(User, reset.user_id)
    if not user:
        db.rollback()
        raise DomainError('El enlace de recuperación no es válido o ha caducado', 401, 'invalid_reset')
    user.password_hash = encoded
    _revoke(db, user.id)
    _audit(db, user.id, 'password_reset')
    db.commit()


def change_password(db, user, current_password, new_password):
    verify_password(user, current_password)
    user.password_hash = hasher.hash(new_password)
    _revoke(db, user.id)
    _audit(db, user.id, 'password_change')
    db.commit()
