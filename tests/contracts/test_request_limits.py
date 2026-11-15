import pytest


@pytest.mark.parametrize('declared', [False, True])
def test_actual_request_body_limit_cannot_be_bypassed(client, declared):
    body = b'x' * (3 * 1024 * 1024 + 1)
    headers = {'content-length': '1'} if declared else {'transfer-encoding': 'chunked'}
    response = client.post('/api/auth/login', content=iter([body[:100], body[100:]]), headers=headers)
    assert response.status_code == 413
    assert response.headers['x-request-id']
    assert response.headers['cache-control'] == 'no-store'


pytestmark = [pytest.mark.security]

def test_rate_limit_shared_and_bounded_across_instances(tmp_path):
    from app.core.rate_limit import RateLimitStore
    a, b = [RateLimitStore(tmp_path / 'limits.db', capacity=2) for _ in range(2)]
    assert all((a if i % 2 else b).allow('one', now=100) for i in range(20))
    assert not b.allow('one', now=100)
    assert a.allow('two', now=100)
    assert not a.allow('three', now=100)  # Saturation fails closed, never unlimited growth.
    assert a.allow('three', now=161)


@pytest.mark.parametrize('path', ['/api/auth/recovery-code', '/api/auth/password/change', '/api/profile'])
def test_sensitive_reauthentication_is_rate_limited_before_processing(client, path):
    from app.main import _attempts
    for _ in range(20):
        assert _attempts.allow('testclient')
    response = client.request('DELETE' if path == '/api/profile' else 'POST', path, json={})
    assert response.status_code == 429
    assert response.headers['retry-after'] == '60'
