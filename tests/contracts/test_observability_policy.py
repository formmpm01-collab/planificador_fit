"""Policy rejections and unexpected failures need the same safe telemetry as successes."""
import json
import logging

import pytest
from fastapi.testclient import TestClient
from app.main import app, _attempts

pytestmark = [pytest.mark.observability, pytest.mark.security]


@pytest.mark.parametrize('case,status', [('origin', 403), ('size', 413), ('rate', 429)])
def test_rejected_requests_have_security_headers_and_a_correlated_log(client, caplog, case, status):
    headers = {}
    if case == 'origin':
        headers['Origin'] = 'https://untrusted.example'
    elif case == 'size':
        headers['Content-Length'] = str(4 * 1024 * 1024)
    else:
        for _ in range(20):
            assert _attempts.allow('testclient')
    caplog.clear()
    with caplog.at_level(logging.INFO, logger='fitlife'):
        response = client.post('/api/auth/login?password=DO_NOT_LOG_THIS', headers=headers, json={})
    assert response.status_code == status
    ident = response.headers['X-Request-ID']
    assert response.headers['X-Content-Type-Options'] == 'nosniff'
    assert response.headers['Cache-Control'] == 'no-store'
    events = [json.loads(r.message) for r in caplog.records if r.name == 'fitlife']
    assert len(events) == 1 and events[0]['request_id'] == ident
    assert events[0]['status'] == status
    assert 'DO_NOT_LOG_THIS' not in json.dumps(events)


def test_unexpected_failure_is_generic_and_logged_without_exception_payload(client, caplog):
    previous = list(app.router.routes)
    def fail():
        raise RuntimeError('PRIVATE_HEALTH_FAILURE_MUST_NOT_APPEAR')
    app.add_api_route('/api/_quality_failure', fail)
    try:
        caplog.clear()
        with caplog.at_level(logging.INFO, logger='fitlife'), TestClient(app, raise_server_exceptions=False) as browser:
            response = browser.get('/api/_quality_failure?secret=DO_NOT_LOG_THIS')
        assert response.status_code == 500
        assert response.json()['error']['code'] == 'internal_error'
        events = [r for r in caplog.records if r.name == 'fitlife']
        assert len(events) == 1 and events[0].levelno == logging.ERROR
        assert json.loads(events[0].message)['request_id'] == response.headers['X-Request-ID']
        assert 'PRIVATE_HEALTH_FAILURE_MUST_NOT_APPEAR' not in caplog.text + response.text
        assert 'DO_NOT_LOG_THIS' not in events[0].message
    finally:
        app.router.routes[:] = previous
