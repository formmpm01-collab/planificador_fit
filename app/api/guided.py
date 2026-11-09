from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Header
from pydantic import Field
from sqlalchemy import select
from app.api.deps import DB, Actor
from app.api.resources import version_number
from app.database.models import TrainingSession
from app.schemas.resources import Input, WorkoutIn, MealIn
from app.services import guided
from app.services.resources import serialize

router = APIRouter(prefix='/api', tags=['Diario guiado'])


class StartSession(Input):
    routine_id: str
    day: int = Field(ge=1, le=7)


@router.get('/training-sessions')
def sessions(db: DB, actor: Actor):
    return {'items': [serialize(r) for r in db.scalars(select(TrainingSession).where(
        TrainingSession.owner_id == actor.id, TrainingSession.finished.is_(False))
        .order_by(TrainingSession.created_at.desc()).limit(100))]}


@router.post('/training-sessions/{ident}')
def start(ident: UUID, body: StartSession, db: DB, actor: Actor):
    return guided.start(db, actor, str(ident), body)


@router.get('/training-sessions/{ident}')
def get(ident: UUID, db: DB, actor: Actor):
    return serialize(guided.get_session(db, actor, str(ident)))


@router.put('/training-sessions/{ident}')
def save(ident: UUID, body: WorkoutIn, db: DB, actor: Actor, if_match: str = Header()):
    return guided.save(db, actor, str(ident), body, version_number(if_match))


@router.post('/training-sessions/{ident}/finish')
def finish(ident: UUID, db: DB, actor: Actor, if_match: str = Header()):
    return guided.finish(db, actor, str(ident), version_number(if_match))


@router.post('/diary/meals')
def meal(body: MealIn, db: DB, actor: Actor,
         idempotency_key: Annotated[str, Header(min_length=8, max_length=100)]):
    return guided.log_meal(db, actor, body, idempotency_key)


@router.delete('/training-sessions/{ident}')
def discard(ident: UUID, db: DB, actor: Actor, if_match: str = Header()):
    return guided.discard(db, actor, str(ident), version_number(if_match))
