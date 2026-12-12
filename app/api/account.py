from app.schemas.identity import Password
from typing import Literal
from fastapi import APIRouter, Response
from pydantic import EmailStr, Field
from app.schemas.resources import Input
from app.api.deps import Actor, DB
from app.services import account

router = APIRouter(prefix='/api', tags=['Cuenta personal'])


class VerifyPassword(Input):
    current_password: Password = Field(min_length=1, max_length=128)


class Recover(Input):
    email: EmailStr
    recovery_code: str = Field(min_length=32, max_length=256)
    new_password: Password = Field(min_length=12, max_length=128)


class DeleteAccount(VerifyPassword):
    confirmation: Literal['ELIMINAR']


@router.post('/auth/recovery-code', status_code=201)
def create_code(body: VerifyPassword, db: DB, actor: Actor, response: Response):
    response.headers['Cache-Control'] = 'no-store'
    return {'recovery_code': account.create_recovery_code(db, actor, body.current_password)}


@router.post('/auth/recovery-code/confirm', status_code=204)
def recover(body: Recover, db: DB):
    account.recover(db, body.email, body.recovery_code, body.new_password)


@router.delete('/profile', status_code=204)
def delete_account(body: DeleteAccount, db: DB, actor: Actor, response: Response):
    account.delete_account(db, actor, body.current_password)
    for cookie in ('fitlife_refresh', 'fitlife_csrf'):
        response.delete_cookie(cookie, path='/')
