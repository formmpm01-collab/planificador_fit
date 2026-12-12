"""Regressions for the independently reproduced December security findings."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import threading

from cryptography.fernet import Fernet
import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.api import auth
from app.core.config import Settings
from app.core.security import digest, hasher
from app.database.session import Base
from app.database import models as m
from app.domain.errors import DomainError
from app.domain.time import now
from app.schemas.resources import EventIn


@pytest.mark.parametrize('rule', [
    'FREQ=DAILY;INTERVAL=0', 'FREQ=DAILY;INTERVAL=-1',
    'FREQ=DAILY;INTERVAL=999999999', 'FREQ=DAILY;COUNT=0',
    'FREQ=DAILY;BYSECOND=0,30', 'FREQ=DAILY;BYHOUR=10',
    'FREQ=DAILY;BYMINUTE=30', 'FREQ=DAILY;INTERVAL=1;INTERVAL=0',
])
def test_calendar_security_rejects_unbounded_or_nonadvancing_recurrences(rule):
    with pytest.raises(ValidationError):
        EventIn(title='Agenda', start_at='2026-01-01T10:00:00Z',
                end_at='2026-01-01T11:00:00Z', recurrence=['RRULE:' + rule])


def test_password_change_invalidates_preexisting_reset_links(client, users):
    token = client.post('/api/auth/password-reset/request', json={'email':'user0@example.com'}).json()['reset_token']
    result = client.post('/api/auth/password/change', headers=users[0]['headers'],
                         json={'current_password':'strong-test-password','new_password':'new-secure-password'})
    assert result.status_code == 204
    assert client.post('/api/auth/password-reset/confirm',
                       json={'token':token,'password':'unwanted-replacement'}).status_code == 401


def test_password_security_preserves_spaces_in_all_credential_flows(client):
    original, changed = '  meaningful-spaces-2026  ', '  another-password-2026  '
    registered = client.post('/api/auth/register',json={'email':'spaces@example.com','name':'Spaces','password':original})
    assert registered.status_code == 201
    assert client.post('/api/auth/login',json={'email':'spaces@example.com','password':original.strip()}).status_code == 401
    assert client.post('/api/auth/token',data={'username':'spaces@example.com','password':original}).status_code == 200
    h = {'Authorization':'Bearer '+registered.json()['access_token']}
    assert client.post('/api/auth/recovery-code',headers=h,json={'current_password':original}).status_code == 201
    assert client.post('/api/auth/password/change',headers=h,json={'current_password':original,'new_password':changed}).status_code == 204
    assert client.post('/api/auth/login',json={'email':'spaces@example.com','password':changed}).status_code == 200
    token = client.post('/api/auth/password-reset/request',json={'email':'spaces@example.com'}).json()['reset_token']
    assert client.post('/api/auth/password-reset/confirm',json={'token':token,'password':original}).status_code == 204
    assert client.post('/api/auth/token',data={'username':'spaces@example.com','password':original}).status_code == 200
    assert client.post('/api/auth/token',data={'username':'spaces@example.com','password':'x'*129}).status_code == 422


@pytest.mark.parametrize('change', [
    {'app_env':'prodution'}, {'encryption_key':'not-a-fernet-key'},
    {'public_url':'https://'}, {'public_url':'https://user:pass@fitlife.example'},
    {'public_url':'https://fitlife.example/path'},
])
def test_security_configuration_fails_closed(change):
    values = dict(app_env='production',database_url='postgresql://qa@localhost/qa',
                  secret_key='s'*40,encryption_key=Fernet.generate_key().decode(),
                  cookie_secure=True,public_url='https://fitlife.example')
    with pytest.raises(ValidationError):
        Settings(_env_file=None,**{**values,**change})


def test_reset_security_consumption_is_atomic_on_sqlite(tmp_path):
    engine = create_engine('sqlite:///'+str(tmp_path/'concurrent.db'),connect_args={'check_same_thread':False,'timeout':10})
    Base.metadata.create_all(engine)
    barrier = threading.Barrier(2)
    class RacingSession(Session):
        def scalar(self, statement, *args, **kwargs):
            value = super().scalar(statement,*args,**kwargs)
            if getattr(statement,'column_descriptions',[]) and statement.column_descriptions[0].get('entity') is m.PasswordReset:
                barrier.wait(timeout=10)
            return value
    factory = sessionmaker(engine,class_=RacingSession,expire_on_commit=False)
    raw = 'isolated-security-reset-token-1234567890'
    with factory() as db:
        user = m.User(name='QA',email='qa@example.com',password_hash=hasher.hash('initial-password'))
        db.add(user)
        db.flush()
        db.add(m.PasswordReset(user_id=user.id,token_hash=digest(raw),expires_at=now()+timedelta(minutes=30)))
        db.commit()
    def attempt(index):
        with factory() as db:
            try:
                auth.confirm_password_reset(auth.PasswordResetConfirm(token=raw,password=f'replacement-password-{index}'),db)
                return 'accepted'
            except DomainError as exc:
                return exc.status
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt,[1,2]))
        assert sorted(results,key=str)==[401,'accepted']
        with sessionmaker(engine)() as db:
            assert len(db.scalars(select(m.Audit).where(m.Audit.action=='password_reset')).all())==1
    finally:
        engine.dispose()


def test_calendar_security_bounds_legacy_rules_and_impossible_dates(db, users):
    from datetime import date
    from app.services.calendar_view import agenda
    actor = db.get(m.User,users[0]['user']['id'])
    row = m.Event(owner_id=actor.id,title='Legacy',start_at=now()-timedelta(days=10),
                  end_at=now()-timedelta(days=10)+timedelta(hours=1),timezone=actor.timezone,
                  recurrence=['RRULE:FREQ=DAILY;INTERVAL=0'])
    db.add(row)
    db.commit()
    with pytest.raises(DomainError,match='recurrencia'):
        agenda(db,actor,date.today(),date.today())
    row.recurrence=['RRULE:FREQ=DAILY;BYMONTH=2;BYMONTHDAY=30']
    db.commit()
    assert agenda(db,actor,date.today(),date.today())==[]


def test_calendar_security_rejects_excessive_expansion_work(db, users):
    from datetime import date, datetime, UTC
    from app.services.calendar_view import agenda
    actor=db.get(m.User,users[0]['user']['id'])
    db.add(m.Event(owner_id=actor.id,title='Ancient',start_at=datetime(1900,1,1,tzinfo=UTC),
                   end_at=datetime(1900,1,1,1,tzinfo=UTC),timezone=actor.timezone,recurrence=['RRULE:FREQ=DAILY']))
    db.commit()
    with pytest.raises(DomainError):
        agenda(db,actor,date(2026,12,12),date(2026,12,12))


def test_calendar_security_keeps_count_exclusions_and_extra_dates(client, users):
    row=client.post('/api/calendar',headers=users[0]['headers'],json={
        'title':'Plan semanal','start_at':'2026-12-01T10:00:00Z','end_at':'2026-12-01T11:00:00Z',
        'recurrence':['RRULE:FREQ=DAILY;COUNT=3','EXDATE:20261202T100000Z','RDATE:20261205T100000Z']})
    assert row.status_code==201
    response=client.get('/api/calendar/agenda?start=2026-12-01&end=2026-12-10',headers=users[0]['headers'])
    assert response.status_code==200
    assert [r['start_at'][:10] for r in response.json()['items']]==['2026-12-01','2026-12-03','2026-12-05']
    later=client.get('/api/calendar/agenda?start=2026-12-06&end=2026-12-10',headers=users[0]['headers'])
    assert later.json()['items']==[]
