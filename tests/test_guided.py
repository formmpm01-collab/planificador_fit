from uuid import uuid4


def test_guided_session_resume_finish_and_privacy(client, users):
    h = users[0]['headers']
    routine = client.post('/api/routine', headers=h, json={
        'title': 'Fuerza', 'week_start': '2026-11-09',
        'days': [{'day': 1, 'exercises': [{'name': 'Plancha', 'sets': 2}]}],
    }).json()
    ident = str(uuid4())
    body = {'routine_id': routine['id'], 'day': 1}
    url = '/api/training-sessions/' + ident
    r = client.post(url, headers=h, json=body)
    assert r.status_code == 200, r.text
    draft = r.json()
    assert draft['data']['exercises'][0]['set_details'][0]['reps'] is None
    assert client.post(url, headers=h, json=body).json()['id'] == ident
    assert client.get(url, headers=users[1]['headers']).status_code == 404
    assert client.post('/api/training-sessions/' + str(uuid4()), headers=users[1]['headers'], json=body).status_code == 404
    draft['data']['exercises'][0]['set_details'] = [{'duration_seconds': 45, 'reps': None, 'weight_kg': None}]
    saved = client.put(url, headers={**h, 'If-Match': '1'}, json=draft['data'])
    assert saved.status_code == 200, saved.text
    assert client.put(url, headers={**h, 'If-Match': '1'}, json=draft['data']).status_code == 409
    assert client.get(url, headers=h).json()['data']['exercises'][0]['set_details'][0]['duration_seconds'] == 45
    finished = client.post(url + '/finish', headers={**h, 'If-Match': '2'})
    assert finished.status_code == 200, finished.text
    assert client.post(url + '/finish', headers={**h, 'If-Match': '2'}).json() == finished.json()
    workouts = client.get('/api/workouts', headers=h).json()['items']
    assert len(workouts) == 1 and workouts[0]['volume_kg'] == 0
    assert workouts[0]['exercises'][0]['set_details'][0]['duration_seconds'] == 45
    assert client.get('/api/training-sessions', headers=h).json()['items'] == []
    assert client.put(url, headers={**h, 'If-Match': '3'}, json=draft['data']).status_code == 409


def test_guided_meal_idempotency_validation_and_totals(client, users):
    h = {**users[0]['headers'], 'Idempotency-Key': 'meal-diary-12345'}
    meal = {'title': 'Mi desayuno', 'occurred_at': '2026-11-08T09:00:00Z',
            'items': [{'name': 'Avena', 'grams': 40, 'calories': 380, 'protein': 10}]}
    r = client.post('/api/diary/meals', headers=h, json=meal)
    assert r.status_code == 200, r.text
    assert r.json()['totals']['calories'] == 152
    assert client.post('/api/diary/meals', headers=h, json=meal).json() == r.json()
    meal['items'][0]['grams'] = 50
    assert client.post('/api/diary/meals', headers=h, json=meal).status_code == 409
    assert len(client.get('/api/nutrition', headers=h).json()['items']) == 1
    assert client.get('/api/nutrition', headers=users[1]['headers']).json()['items'] == []
    meal['owner_id'] = users[1]['user']['id']
    assert client.post('/api/diary/meals', headers=h, json=meal).status_code == 422


def test_session_requires_performed_series_and_can_be_discarded(client, users):
    h = users[0]['headers']
    routine = client.post('/api/routine', headers=h, json={
        'title': 'Base', 'week_start': '2026-11-09',
        'days': [{'day': 2, 'exercises': [{'name': 'Sentadilla'}]}],
    }).json()
    url = '/api/training-sessions/' + str(uuid4())
    body = {'routine_id': routine['id'], 'day': 2}
    assert client.post(url, headers=h, json={**body, 'day': 3}).status_code == 422
    r = client.post(url, headers=h, json=body).json()
    assert client.post(url + '/finish', headers={**h, 'If-Match':'1'}).status_code == 422
    assert client.get('/api/workouts', headers=h).json()['items'] == []
    invalid = r['data']
    invalid['exercises'][0]['set_details'][0]['duration_seconds'] = -1
    assert client.put(url, headers={**h,'If-Match':'1'}, json=invalid).status_code == 422
    assert client.delete(url, headers={**users[1]['headers'],'If-Match':'1'}).status_code == 404
    assert client.delete(url, headers={**h,'If-Match':'2'}).status_code == 409
    assert client.delete(url, headers={**h,'If-Match':'1'}).status_code == 200
    assert client.get(url, headers=h).status_code == 404
