from uuid import uuid4
import json

import pytest
from cryptography.fernet import Fernet
from sqlalchemy import select, update

from app.services import assistant
from app.database.models import AssistantAccount, AssistantQuestion
from app.domain.errors import DomainError


@pytest.fixture
def configured(client, users, monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), 'encryption_key', Fernet.generate_key().decode())
    monkeypatch.setattr(get_settings(), 'groq_api_key', '')
    for user in users[:2]:
        response = client.put('/api/assistant/key', headers=user['headers'], json={
            'api_key': 'gsk_' + 's' * 40, 'current_password': 'strong-test-password',
            'free_plan_confirmed': True})
        assert response.status_code == 200, response.text
    return users


def ask(client, user, question='Explica cómo organizar una semana', ident=None):
    return client.post('/api/assistant/questions', headers={**user['headers'],
                       'Idempotency-Key': ident or str(uuid4())},
                       json={'question': question, 'consent': True})


def test_assistant_three_questions_are_per_account_and_retries_do_not_charge_twice(client, configured, monkeypatch, db):
    calls = []
    def provider(question, key):
        assert not db.in_transaction()
        calls.append(question)
        return 'Respuesta de prueba'
    monkeypatch.setattr(assistant, 'generate_answer', provider)
    owner, other = configured[:2]
    ident = str(uuid4())
    first = ask(client, owner, ident=ident)
    assert first.status_code == 200 and first.json()['remaining'] == 2
    assert ask(client, owner, ident=ident).json()['answer'] == 'Respuesta de prueba'
    assert len(calls) == 1
    assert ask(client, owner, question='Otra pregunta', ident=ident).status_code == 409
    for i in range(2):
        assert ask(client, owner, question='Pregunta ' + str(i)).status_code == 200
    assert ask(client, owner).status_code == 429
    assert ask(client, other).status_code == 200
    assert client.get('/api/assistant/status', headers=owner['headers']).json()['remaining'] == 0
    assert db.scalar(select(AssistantAccount).where(AssistantAccount.owner_id == owner['user']['id'])).used == 3
    assert len(calls) == 4


def test_assistant_key_and_answers_are_encrypted_and_not_in_backups(client, configured, monkeypatch, db):
    monkeypatch.setattr(assistant, 'generate_answer', lambda question, key: 'PRIVATE_ANSWER')
    owner = configured[0]
    assert ask(client, owner).status_code == 200
    account = db.scalar(select(AssistantAccount).where(AssistantAccount.owner_id == owner['user']['id']))
    row = db.scalar(select(AssistantQuestion).where(AssistantQuestion.owner_id == account.owner_id))
    assert 'gsk_' not in account.key_cipher and 'PRIVATE_ANSWER' not in row.answer_cipher
    assert 'Explica' not in row.fingerprint
    status = client.get('/api/assistant/status', headers=owner['headers']).json()
    assert 'key' not in json.dumps(status)
    from app.services.backup import _decode_bundle
    backup = client.post('/api/backups/export', headers=owner['headers'], json={'passphrase': 'backup-test-password'})
    bundle, *_ = _decode_bundle(backup.content, 'backup-test-password')
    assert 'PRIVATE_ANSWER' not in bundle.model_dump_json()
    assert 'gsk_' not in bundle.model_dump_json()


def test_assistant_known_provider_failure_releases_quota_without_exposing_secrets(client, configured, monkeypatch, caplog):
    def fail(question, key):
        raise TimeoutError('PRIVATE_SECRET_BODY')
    monkeypatch.setattr(assistant, 'generate_answer', fail)
    result = ask(client, configured[0])
    assert result.status_code == 503
    assert 'PRIVATE_SECRET' not in result.text + caplog.text
    assert client.get('/api/assistant/status', headers=configured[0]['headers']).json()['remaining'] == 3


def test_assistant_unconfigured_consent_and_key_validation(client, users, monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), 'groq_api_key', '')
    assert client.get('/api/assistant/status').status_code == 401
    owner = users[0]
    assert ask(client, owner).status_code == 503
    assert client.post('/api/assistant/questions', headers={**owner['headers'],'Idempotency-Key':str(uuid4())},
                       json={'question':'Hola','consent':False}).status_code == 422
    assert client.put('/api/assistant/key', headers=owner['headers'],json={
        'api_key':'gsk_'+'s'*40,'current_password':'bad-password','free_plan_confirmed':True}).status_code == 401
    assert client.put('/api/assistant/key', headers=owner['headers'],json={
        'api_key':'gsk_'+'s'*40,'current_password':'strong-test-password','free_plan_confirmed':False}).status_code == 422


def test_assistant_quota_survives_key_changes_and_is_deleted_with_account(client, configured, monkeypatch, db):
    monkeypatch.setattr(assistant, 'generate_answer', lambda question, key: 'Respuesta')
    owner = configured[0]
    assert ask(client, owner).status_code == 200
    assert client.put('/api/assistant/key', headers=owner['headers'],json={
        'api_key':'gsk_'+'t'*40,'current_password':'strong-test-password','free_plan_confirmed':True}).status_code == 200
    assert client.get('/api/assistant/status', headers=owner['headers']).json()['remaining'] == 2
    assert client.request('DELETE','/api/profile',headers=owner['headers'],json={
        'current_password':'strong-test-password','confirmation':'ELIMINAR'}).status_code == 204
    assert db.scalar(select(AssistantAccount).where(AssistantAccount.owner_id == owner['user']['id'])) is None
    assert db.scalar(select(AssistantQuestion).where(AssistantQuestion.owner_id == owner['user']['id'])) is None


def test_assistant_provider_has_no_tools_private_context_or_followed_redirects(monkeypatch):
    seen = {}
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def read(self, size):
            assert size == 65537
            return b'{"choices":[{"message":{"content":"Respuesta general"}}]}'
    class Opener:
        def open(self, request, timeout):
            seen.update(url=request.full_url, body=json.loads(request.data), headers=dict(request.header_items()))
            assert timeout == 20
            return Response()
    monkeypatch.setattr(assistant, 'build_opener', lambda *args: Opener())
    assert assistant.generate_answer('Una pregunta general', 'gsk_test') == 'Respuesta general'
    assert seen['url'] == 'https://api.groq.com/openai/v1/chat/completions'
    assert seen['body']['messages'][-1] == {'role':'user','content':'Una pregunta general'}
    assert len(seen['body']['messages']) == 2
    assert 'tools' not in seen['body']
    assert seen['body']['max_completion_tokens'] == 1024


def test_assistant_pending_retry_and_other_account_use_independent_ids(client, configured, monkeypatch, db):
    owner, other = configured[:2]
    ident = str(uuid4())
    db.add(AssistantQuestion(owner_id=owner['user']['id'], request_id=ident,
                            fingerprint='pending-hash', status='pending'))
    db.commit()
    monkeypatch.setattr(assistant, 'generate_answer', lambda question, key: 'Solo la otra cuenta')
    assert ask(client, owner, ident=ident).status_code == 409
    assert ask(client, other, ident=ident).json()['answer'] == 'Solo la otra cuenta'


def test_assistant_parallel_requests_cannot_spend_the_fourth_question(client, configured, monkeypatch, db):
    from concurrent.futures import ThreadPoolExecutor
    from sqlalchemy.orm import Session
    owner = configured[0]['user']['id']
    db.execute(update(AssistantAccount).where(
        AssistantAccount.owner_id == owner).values(used=2))
    db.commit()
    calls = []
    monkeypatch.setattr(assistant, 'generate_answer', lambda question, key: calls.append(question) or 'Respuesta')
    engine = db.get_bind()
    def run(number):
        with Session(engine) as session:
            try:
                assistant.ask(session, owner, str(uuid4()), 'Pregunta ' + str(number))
                return 200
            except DomainError as error:
                return error.status
    with ThreadPoolExecutor(max_workers=2) as pool:
        result = list(pool.map(run, [1, 2]))
    assert sorted(result) == [200, 429]
    assert len(calls) == 1
    db.expire_all()
    assert db.get(AssistantAccount, owner).used == 3


def test_shared_server_credential_is_never_copied_to_user_accounts(client, users, monkeypatch, db):
    from app.core.config import get_settings
    from pydantic import SecretStr
    settings = get_settings()
    secret = "gsk_shared_server_only_secret"
    monkeypatch.setattr(settings, "groq_api_key", SecretStr(secret))
    monkeypatch.setattr(settings, "groq_free_plan_confirmed", True)
    monkeypatch.setattr(settings, "encryption_key", Fernet.generate_key().decode())
    seen = []
    monkeypatch.setattr(assistant, "generate_answer", lambda question, key: seen.append(key) or "Respuesta")
    for user in users[:2]:
        status = client.get('/api/assistant/status', headers=user['headers']).json()
        assert status['connection'] == 'shared'
        assert status['limit'] == status['remaining'] == 3
        assert secret not in json.dumps(status)
        assert ask(client, user).status_code == 200
        row = db.get(AssistantAccount, user['user']['id'])
        assert row.key_cipher is None
    assert seen == [secret, secret]
    result = client.put('/api/assistant/key', headers=users[0]['headers'], json={
        'api_key': 'gsk_' + 's' * 40, 'current_password': 'strong-test-password',
        'free_plan_confirmed': True})
    assert result.status_code == 409


def test_legacy_usage_is_preserved_when_quota_is_lowered(client, configured, db):
    owner = configured[0]
    db.execute(update(AssistantAccount).where(
        AssistantAccount.owner_id == owner['user']['id']).values(used=5))
    db.commit()
    status = client.get('/api/assistant/status', headers=owner['headers']).json()
    assert status['remaining'] == 0
    assert ask(client, owner).status_code == 429
    db.expire_all()
    assert db.get(AssistantAccount, owner['user']['id']).used == 5
