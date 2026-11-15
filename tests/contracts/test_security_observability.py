"""Adversarial auth and sensitive-log checks over HTTP and the real test database."""
import json
import logging

import jwt
import pytest

from app.core.config import get_settings

pytestmark = pytest.mark.security


@pytest.mark.parametrize('case', ['signature', 'expired', 'issuer', 'audience', 'unsigned', 'foreign_subject'])
def test_invalid_or_cross_session_jwt_is_rejected(client, users, case):
    raw = users[0]['headers']['Authorization'].removeprefix('Bearer ')
    claims = jwt.decode(raw, options={'verify_signature': False})
    key = get_settings().secret_key
    if case == 'signature':
        key = 'deliberately-wrong-test-key-at-least-32-characters'
    elif case == 'expired':
        claims['exp'] = 1
    elif case == 'issuer':
        claims['iss'] = 'untrusted'
    elif case == 'audience':
        claims['aud'] = 'another-app'
    elif case == 'foreign_subject':
        claims['sub'] = users[1]['user']['id']
    token = jwt.encode(claims, key='' if case == 'unsigned' else key,
                       algorithm='none' if case == 'unsigned' else 'HS256')
    response = client.get('/api/profile', headers={'Authorization': 'Bearer ' + token})
    assert response.status_code == 401
    assert response.json()['error']['code'] == 'unauthorized'


@pytest.mark.observability
def test_structured_request_logs_do_not_contain_health_payloads_or_tokens(client, users, caplog):
    caplog.clear()
    sentinel = 'HEALTH_PAYLOAD_MUST_NOT_ENTER_LOGS'
    with caplog.at_level(logging.INFO, logger='fitlife'):
        response = client.post('/api/tasks', headers=users[0]['headers'],
                               json={'title': 'Log test', 'notes': sentinel})
    assert response.status_code == 201
    records = [json.loads(r.message) for r in caplog.records if r.name == 'fitlife']
    assert records and all({'request_id', 'method', 'route', 'status', 'duration_ms'} <= r.keys() for r in records)
    assert sentinel not in caplog.text
    assert users[0]['headers']['Authorization'] not in caplog.text
    assert 'strong-test-password' not in caplog.text


def test_invalid_configuration_never_displays_secret_inputs():
    from app.core.config import Settings
    secret = 'test-secret'
    with pytest.raises(ValueError) as caught:
        Settings(_env_file=None, app_env='production', smtp_password=secret)
    assert secret not in str(caught.value)
