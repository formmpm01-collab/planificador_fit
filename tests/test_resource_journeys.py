"""Exercise every editable resource through persistence, isolation and conflict handling."""
import pytest

CASES = [
    ('workouts', {'title': 'Sesión QA', 'exercises': [{'name': 'Remo', 'sets': 2, 'reps': 10, 'weight_kg': 12}]}),
    ('progress', {'date': '2026-11-14', 'weight_kg': 74, 'waist_cm': 82}),
    ('nutrition', {'title': 'Comida QA', 'occurred_at': '2026-11-14T13:00:00Z',
                   'items': [{'name': 'Alimento QA', 'grams': 150, 'calories': 200, 'protein': 10}]}),
    ('foods', {'name': 'Alimento QA', 'calories': 200, 'protein': 10}),
    ('nutrition/goals', {'date': '2026-11-14', 'calories': 2200, 'protein': 100}),
    ('tasks', {'title': 'Tarea QA', 'priority': 'high', 'due_date': '2026-11-14'}),
    ('shopping', {'title': 'Compra QA', 'supermarket': 'Mercado QA', 'quantity': 2}),
    ('routine', {'title': 'Rutina QA', 'week_start': '2026-11-09',
                 'days': [{'day': 1, 'exercises': [{'name': 'Remo'}]}]}),
    ('diet', {'title': 'Dieta QA', 'week_start': '2026-11-09',
              'days': [{'day': 1, 'meals': [{'title': 'Comida', 'items': [{'name': 'Avena', 'grams': 50, 'calories': 370}]}]}]}),
    ('limitations', {'title': 'Limitación QA', 'notes': 'Restricción declarada'}),
    ('food-preferences', {'title': 'Preferencia QA', 'kind': 'intolerance'}),
    ('calendar', {'title': 'Evento QA', 'start_at': '2026-11-14T10:00:00Z', 'end_at': '2026-11-14T11:00:00Z'}),
    ('reminders', {'title': 'Aviso QA', 'remind_at': '2026-11-14T10:00:00Z', 'repeat': 'weekly'}),
    ('favorites', {'title': 'Favorito QA', 'kind': 'shopping', 'data': {'title': 'Producto QA'}}),
]


@pytest.mark.parametrize('kind,body', CASES, ids=[kind for kind, _ in CASES])
def test_resource_full_lifecycle_is_private_versioned_and_audited(client, users, kind, body):
    h, other = users[0]['headers'], users[1]['headers']
    url = '/api/' + kind
    created = client.post(url, headers=h, json=body)
    assert created.status_code == 201, created.text
    row = created.json()
    item = url + '/' + row['id']
    assert client.get(item, headers=h).json()['id'] == row['id']
    assert row['id'] in [r['id'] for r in client.get(url, headers=h).json()['items']]
    assert client.get(url, headers=other).json()['items'] == []
    assert client.get(item, headers=other).status_code == 404
    assert client.put(item, headers={**other, 'If-Match': '1'}, json=body).status_code == 404
    assert client.delete(item, headers={**other, 'If-Match': '1'}).status_code == 404
    assert client.get(item + '/history', headers=other).status_code == 404
    changed = {**body}
    key = 'title' if 'title' in changed else 'name' if 'name' in changed else 'weight_kg' if kind == 'progress' else 'calories'
    changed[key] = 'Editado QA' if isinstance(changed[key], str) else changed[key] + 1
    assert client.put(item, headers=h, json=changed).status_code == 422  # Version required.
    updated = client.put(item, headers={**h, 'If-Match': '1'}, json=changed)
    assert updated.status_code == 200, updated.text
    assert updated.json()['version'] == 2
    assert client.get(item, headers=h).json()[key] == changed[key]
    assert client.put(item, headers={**h, 'If-Match': '1'}, json=body).status_code == 409
    assert client.delete(item, headers={**h, 'If-Match': '1'}).status_code == 409
    history = client.get(item + '/history', headers=h).json()['items']
    assert {entry['action'] for entry in history} == {'create', 'update'}
    assert client.post(url, headers=h, json={**body, 'owner_id': users[1]['user']['id']}).status_code == 422
    assert client.delete(item, headers={**h, 'If-Match': '2'}).status_code == 204
    assert row['id'] not in [r['id'] for r in client.get(url, headers=h).json()['items']]
    assert client.get(url, headers=other).json()['items'] == []


def test_private_and_missing_records_have_identical_responses(client, users):
    from uuid import uuid4
    for kind, suffix in [('tasks', ''), ('shopping', '/purchase')]:
        url = '/api/' + kind
        row = client.post(url, headers=users[0]['headers'], json={'title': 'Privado'}).json()
        request = client.post if suffix else client.get
        other, missing = [
            request(f'{url}/{key}{suffix}', headers=users[1]['headers'])
            for key in (row['id'], str(uuid4()))
        ]
        assert other.status_code == missing.status_code == 404
        assert other.json() == missing.json()
    assert client.get('/api/tasks?unknown=1', headers=users[0]['headers']).status_code == 422
