"""Contract is an aspect of API+database integration, not an extra test level."""
import pytest

pytestmark = pytest.mark.contract


def test_openapi_declares_personal_auth_and_versioned_task_changes(client):
    schema = client.get('/openapi.json').json()
    patch = schema['paths']['/api/tasks/{ident}']['patch']
    assert patch['security']
    assert any(p['name'].lower() == 'if-match' and p['required'] for p in patch['parameters'])
    assert '/api/chat' not in schema['paths'] and '/api/admin' not in schema['paths']


def test_error_and_version_contract_preserves_the_record(client, users):
    headers = users[0]['headers']
    row = client.post('/api/tasks', headers=headers, json={'title': 'Contrato'}).json()
    path = '/api/tasks/' + row['id']
    response = client.patch(path, headers={**headers, 'If-Match': '1'}, json={'status': 'in_progress'})
    assert response.status_code == 200
    response = client.patch(path, headers={**headers, 'If-Match': '1'}, json={'status': 'done'})
    assert response.status_code == 409
    assert {'code', 'message'} <= response.json()['error'].keys()
    saved = client.get(path, headers=headers).json()
    assert saved['title'] == 'Contrato' and saved['version'] == 2 and saved['status'] == 'in_progress'
    invalid = client.post('/api/tasks', headers=headers, json={'title': 'x', 'owner_id': 'foreign'})
    assert invalid.status_code == 422
    assert isinstance(invalid.json()['error']['details'], list)
