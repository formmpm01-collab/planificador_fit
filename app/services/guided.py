"""Durable guided sessions and retry-safe food diary entries."""
import hashlib
import json
from copy import deepcopy

from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError

from app.database import models as m
from app.domain.errors import DomainError
from app.domain.time import now, aware
from app.schemas.resources import WorkoutIn
from app.services.resources import ResourceService, serialize


def get_session(db, actor, ident):
    row = db.scalar(select(m.TrainingSession).where(
        m.TrainingSession.id == ident, m.TrainingSession.owner_id == actor.id))
    if not row:
        raise DomainError('Entrenamiento no encontrado', 404)
    return row


def start(db, actor, ident, body):
    routine = ResourceService(db, actor, 'routine').get(body.routine_id)
    old = db.get(m.TrainingSession, ident)
    if old:
        row = get_session(db, actor, ident)
        if row.data['routine_id'] != routine.id or row.day != body.day:
            raise DomainError('Esta sesión pertenece a otro día o rutina', 409)
        return serialize(row)
    day = next((d for d in routine.days if d['day'] == body.day), None)
    if not day:
        raise DomainError('El día no está incluido en la rutina', 422)
    exercises = deepcopy(day['exercises'])
    for exercise in exercises:
        exercise['set_details'] = [{'reps': None, 'weight_kg': None, 'duration_seconds': None}
                                   for _ in range(exercise['sets'])]
    data = WorkoutIn(title=routine.title, routine_id=routine.id, occurred_at=now(),
                     exercises=exercises).model_dump(mode='json')
    row = m.TrainingSession(id=ident, owner_id=actor.id, data=data, day=body.day)
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if not db.get(m.TrainingSession, ident):
            raise
        return start(db, actor, ident, body)
    return serialize(row)


def save(db, actor, ident, body, version):
    row = get_session(db, actor, ident)
    if body.routine_id != row.data['routine_id']:
        raise DomainError('No se puede cambiar la rutina de una sesión', 422)
    changed = db.execute(update(m.TrainingSession).where(
        m.TrainingSession.id == ident, m.TrainingSession.version == version,
        m.TrainingSession.finished.is_(False)).values(
            data=body.model_dump(mode='json'), version=version + 1, updated_at=now()))
    if changed.rowcount != 1:
        db.rollback()
        raise DomainError('La sesión ha cambiado o ya está finalizada. Recarga para continuar.', 409)
    db.commit()
    db.refresh(row)
    return serialize(row)


def finish(db, actor, ident, version):
    row = get_session(db, actor, ident)
    if row.finished:
        return row.result
    data = deepcopy(row.data)
    if not any(s.get('reps') is not None or s.get('duration_seconds') is not None
               for e in data['exercises'] for s in e.get('set_details', [])):
        raise DomainError('Registra repeticiones o tiempo en al menos una serie', 422)
    changed = db.execute(update(m.TrainingSession).where(
        m.TrainingSession.id == ident, m.TrainingSession.version == version,
        m.TrainingSession.finished.is_(False)).values(finished=True, version=version + 1))
    if changed.rowcount != 1:
        db.rollback()
        row = get_session(db, actor, ident)
        if row.finished:
            return row.result
        raise DomainError('La sesión ha cambiado. Recarga antes de finalizar.', 409)
    if data['duration_minutes'] is None:
        data['duration_minutes'] = min(1440, max(1, round((now() - aware(row.created_at)).total_seconds() / 60)))
    result = ResourceService(db, actor, 'workouts').create(data, commit=False)
    row.result = result
    db.commit()
    return result


def log_meal(db, actor, body, key):
    key = 'diary:' + key
    fingerprint = hashlib.sha256(json.dumps(body.model_dump(mode='json'), sort_keys=True).encode()).hexdigest()
    old = db.scalar(select(m.PersonalOperation).where(m.PersonalOperation.owner_id == actor.id,
                                                    m.PersonalOperation.key == key))
    if old:
        if old.fingerprint != fingerprint:
            raise DomainError('Esta operación ya se guardó con otros datos', 409)
        return old.result
    result = ResourceService(db, actor, 'nutrition').create(body, commit=False)
    db.add(m.PersonalOperation(owner_id=actor.id, key=key, fingerprint=fingerprint, result=result))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if not db.scalar(select(m.PersonalOperation.id).where(
                m.PersonalOperation.owner_id == actor.id, m.PersonalOperation.key == key)):
            raise
        return log_meal(db, actor, body, key.removeprefix('diary:'))
    return result


def discard(db, actor, ident, version):
    row = get_session(db, actor, ident)
    changed = db.execute(delete(m.TrainingSession).where(
        m.TrainingSession.id == ident, m.TrainingSession.version == version,
        m.TrainingSession.finished.is_(False)))
    if changed.rowcount != 1:
        db.rollback()
        raise DomainError('La sesión ha cambiado o ya está finalizada', 409)
    db.add(m.Audit(actor_id=actor.id, owner_id=actor.id, resource='training_sessions',
                   resource_id=ident, action='delete', version=row.version, snapshot=None))
    db.commit()
    return {'discarded': True}
