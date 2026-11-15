import pytest
from sqlalchemy import select, func
from app.database.session import Base
from app.database.models import User


pytestmark = [pytest.mark.security]

def test_recovery_code_is_single_use_private_and_revokes_sessions(client, users):
    owner = users[0]
    headers = owner['headers']
    assert client.post('/api/auth/recovery-code', headers=headers,
                       json={'current_password': 'wrong-password'}).status_code == 401
    created = client.post('/api/auth/recovery-code', headers=headers,
                          json={'current_password': 'strong-test-password'})
    assert created.status_code == 201
    code = created.json()['recovery_code']
    assert len(code) >= 32
    assert 'recovery_code' not in client.get('/api/profile', headers=headers).json()
    body = {'email': owner['user']['email'], 'recovery_code': code, 'new_password': 'replacement-password-123'}
    assert client.post('/api/auth/recovery-code/confirm', json={**body, 'email': users[1]['user']['email']}).status_code == 401
    assert client.post('/api/auth/recovery-code/confirm', json=body).status_code == 204
    assert client.get('/api/profile', headers=headers).status_code == 401
    assert client.post('/api/auth/recovery-code/confirm', json=body).status_code == 401
    assert client.post('/api/auth/login', json={'email': body['email'], 'password': body['new_password']}).status_code == 200


def test_account_deletion_removes_all_owned_data_preserves_other_accounts(client, users, db):
    headers = users[0]['headers']
    other = users[1]['headers']
    assert client.post('/api/tasks', headers=headers, json={'title': 'Delete my private task'}).status_code == 201
    assert client.post('/api/tasks', headers=other, json={'title': 'Keep my task'}).status_code == 201
    client.post('/api/auth/recovery-code', headers=headers, json={'current_password': 'strong-test-password'})
    assert client.request('DELETE', '/api/profile', headers=headers,
                          json={'current_password': 'bad-password', 'confirmation': 'ELIMINAR'}).status_code == 401
    assert client.request('DELETE', '/api/profile', headers=headers,
                          json={'current_password': 'strong-test-password', 'confirmation': 'ELIMINAR'}).status_code == 204
    assert db.get(User, users[0]['user']['id']) is None
    for table in Base.metadata.tables.values():
        for column in ('owner_id', 'user_id', 'actor_id'):
            if column in table.c:
                assert db.scalar(select(func.count()).select_from(table).where(table.c[column] == users[0]['user']['id'])) == 0
    assert client.get('/api/profile', headers=headers).status_code == 401
    assert client.get('/api/tasks', headers=other).json()['items'][0]['title'] == 'Keep my task'


def test_history_cleanup_failure_is_durable_and_retryable(db, tmp_path):
    from app.database.models import ErasureJob
    from app.services.erasure import complete_pending
    from cryptography.fernet import Fernet
    job = ErasureJob(subject_id='deleted-subject')
    db.add(job)
    db.commit()
    folder = tmp_path/'migration-backups'
    folder.mkdir()
    broken = folder/'old.db'
    broken.write_bytes(b'broken history must not be destroyed')
    key = Fernet.generate_key().decode()
    complete_pending(db, folder, key)
    assert db.get(ErasureJob, job.id) is not None
    assert broken.read_bytes() == b'broken history must not be destroyed'
    broken.unlink()
    complete_pending(db, folder, key)
    assert db.get(ErasureJob, job.id) is None


@pytest.mark.parametrize('mode', ['change','email_reset'])
def test_password_change_invalidates_previously_saved_recovery_code(client, users, mode):
    owner = users[0]
    code = client.post('/api/auth/recovery-code', headers=owner['headers'],
                       json={'current_password':'strong-test-password'}).json()['recovery_code']
    if mode == 'change':
        response = client.post('/api/auth/password/change', headers=owner['headers'],
                               json={'current_password':'strong-test-password','new_password':'changed-password-123'})
    else:
        reset = client.post('/api/auth/password-reset/request', json={'email':owner['user']['email']})
        response = client.post('/api/auth/password-reset/confirm',
                               json={'token':reset.json()['reset_token'],'password':'changed-password-123'})
    assert response.status_code == 204
    assert client.post('/api/auth/recovery-code/confirm', json={'email':owner['user']['email'],
                       'recovery_code':code,'new_password':'attacker-reuse-password'}).status_code == 401


def test_recovery_options_do_not_promise_mail_when_unconfigured(client, monkeypatch):
    from app.api import auth
    settings = auth.get_settings()
    monkeypatch.setattr(auth, 'get_settings', lambda: settings.model_copy(update={
        'app_env':'desktop','smtp_host':'','smtp_from':''}))
    response = client.get('/api/auth/recovery-options')
    assert response.status_code == 200
    assert response.json() == {'email_recovery':False,'offline_code':True}
    monkeypatch.setattr(auth, 'get_settings', lambda: settings.model_copy(update={'app_env':'development'}))
    assert client.get('/api/auth/recovery-options').json()['email_recovery'] is True


def test_offline_recovery_code_expires_and_stays_local(client, users, db, monkeypatch):
    from datetime import timedelta
    from app.database.models import RecoveryCode
    from app.domain.time import now
    from app.services import account
    owner = users[0]
    code = client.post('/api/auth/recovery-code', headers=owner['headers'],
                       json={'current_password':'strong-test-password'}).json()['recovery_code']
    stored = db.scalar(select(RecoveryCode).where(RecoveryCode.user_id == owner['user']['id']))
    stored.created_at = now() - timedelta(days=366)
    db.commit()
    assert client.post('/api/auth/recovery-code/confirm', json={'email':owner['user']['email'],
                       'recovery_code':code,'new_password':'expired-code-password'}).status_code == 401
    settings = account.get_settings()
    monkeypatch.setattr(account, 'get_settings', lambda: settings.model_copy(update={'app_env':'production'}))
    assert client.post('/api/auth/recovery-code', headers=owner['headers'],
                       json={'current_password':'strong-test-password'}).status_code == 403
    from app.api import auth
    monkeypatch.setattr(auth, 'get_settings', lambda: settings.model_copy(update={'app_env':'production'}))
    assert client.get('/api/auth/recovery-options').json()['offline_code'] is False
