from app.schemas.identity import Password
from typing import Annotated, Literal
from uuid import UUID
from fastapi import APIRouter, Header
from pydantic import SecretStr, Field
from app.api.deps import DB, Actor
from app.schemas.resources import Input
from app.services import assistant
from app.services.account import verify_password
from app.core.http_policy import _attempts
from app.domain.errors import DomainError

router = APIRouter(prefix='/api/assistant', tags=['Asistente opcional'])


class KeyIn(Input):
    api_key: SecretStr = Field(min_length=20, max_length=256)
    current_password: Password = Field(min_length=1, max_length=128)
    free_plan_confirmed: Literal[True]


class QuestionIn(Input):
    question: str = Field(min_length=3, max_length=1000)
    consent: Literal[True]


class PasswordIn(Input):
    current_password: Password = Field(min_length=1, max_length=128)


@router.get('/status')
def status(db: DB, actor: Actor):
    return assistant.status(db, actor.id)


@router.put('/key')
def key(body: KeyIn, db: DB, actor: Actor):
    verify_password(actor, body.current_password)
    raw = body.api_key.get_secret_value()
    if not raw.startswith('gsk_') or not raw.replace('_', '').replace('-', '').isalnum():
        raise DomainError('La clave de Groq no tiene un formato válido.', 422, 'validation')
    return assistant.save_key(db, actor.id, raw)


@router.delete('/key')
def remove_key(body: PasswordIn, db: DB, actor: Actor):
    verify_password(actor, body.current_password)
    return assistant.save_key(db, actor.id, None)


@router.post('/questions')
def ask(body: QuestionIn, db: DB, actor: Actor, idempotency_key: Annotated[UUID, Header()]):
    owner = actor.id
    if not _attempts.allow('assistant:' + owner):
        raise DomainError('Espera un minuto antes de consultar de nuevo.', 429, 'rate_limit')
    return assistant.ask(db, owner, str(idempotency_key), body.question)
