def test_board_changes_preserve_task_fields_and_require_current_version(client, users):
    headers = users[0]['headers']
    task = client.post('/api/tasks', headers=headers, json={
        'title': 'Preparar comidas', 'notes': 'Conservar mis notas', 'due_date': '2026-11-10',
        'priority': 'low',
    }).json()
    path = '/api/tasks/' + task['id']
    assert client.patch(path, headers={'If-Match': '1'}, json={'status': 'done'}).status_code == 401
    changed = client.patch(path, headers={**headers, 'If-Match': '1'}, json={'status': 'in_progress'})
    assert changed.status_code == 200, changed.text
    assert changed.json()['version'] == 2
    assert changed.json()['notes'] == task['notes']
    assert changed.json()['due_date'] == task['due_date']
    assert changed.json()['priority'] == 'low'
    assert client.patch(path, headers={**headers, 'If-Match': '1'}, json={'priority': 'high'}).status_code == 409
    priority = client.patch(path, headers={**headers, 'If-Match': '2'}, json={'priority': 'high'})
    assert priority.status_code == 200
    assert priority.json()['status'] == 'in_progress'
    assert priority.json()['priority'] == 'high'
    other = {**users[1]['headers'], 'If-Match': '3'}
    assert client.patch(path, headers=other, json={'status': 'done'}).status_code == 404
    for body in ({}, {'status': 'unknown'}, {'priority': None}, {'owner_id': users[1]['user']['id']}, {'title': 'No'}):
        assert client.patch(path, headers={**headers, 'If-Match': '3'}, json=body).status_code == 422
    assert client.patch(path, headers=headers, json={'status': 'done'}).status_code == 422
    assert client.get(path, headers=headers).json()['version'] == 3
    history = client.get(path + '/history', headers=headers).json()['items']
    assert len(history) == 3
    assert history[0]['snapshot']['priority'] == 'high'


def test_task_columns_paginate_in_priority_order_without_losing_filters(client, users):
    headers = users[0]['headers']
    for title, priority, status in [('Antigua importante', 'high', 'pending'),
                                    ('Nueva menor', 'low', 'pending'),
                                    ('En curso', 'high', 'in_progress')]:
        assert client.post('/api/tasks', headers=headers, json={
            'title': title, 'priority': priority, 'status': status,
        }).status_code == 201
    first = client.get('/api/tasks?status=pending&limit=1', headers=headers).json()['items']
    assert first[0]['title'] == 'Antigua importante'
    next_page = client.get('/api/tasks?status=pending&limit=1&offset=1', headers=headers).json()['items']
    assert next_page[0]['title'] == 'Nueva menor'
    assert client.get('/api/tasks?status=pending&priority=high&q=Antigua', headers=headers).json()['items'] == first
    assert client.get('/api/tasks?status=pending', headers=users[1]['headers']).json()['items'] == []
