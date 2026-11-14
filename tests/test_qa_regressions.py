"""Regressions discovered while exercising complete user journeys."""
import pytest


def test_deleting_used_routine_returns_actionable_conflict_without_losing_history(client, db, users):
    if db.bind.dialect.name == 'sqlite':
        db.connection().exec_driver_sql('PRAGMA foreign_keys=ON')
    h = users[0]['headers']
    routine = client.post('/api/routine', headers=h, json={
        'title': 'Rutina con histórico', 'week_start': '2026-11-09',
        'days': [{'day': 1, 'exercises': [{'name': 'Sentadilla'}]}],
    }).json()
    workout = client.post('/api/workouts', headers=h, json={
        'title': 'Sesión realizada', 'routine_id': routine['id'],
        'exercises': [{'name': 'Sentadilla', 'sets': 3, 'reps': 8, 'weight_kg': 20}],
    }).json()
    response = client.delete('/api/routine/' + routine['id'], headers={**h, 'If-Match': '1'})
    assert response.status_code == 409, response.text
    assert 'rutina' in response.json()['error']['message'].lower()
    assert client.get('/api/workouts/' + workout['id'], headers=h).json()['volume_kg'] == 480
    assert client.get('/api/routine/' + routine['id'], headers=h).status_code == 200


def test_duplicate_nutrition_goal_is_recoverable_and_does_not_change_original(client, users):
    h = users[0]['headers']
    body = {'date': '2026-11-09', 'calories': 2100}
    first = client.post('/api/nutrition/goals', headers=h, json=body)
    assert first.status_code == 201
    duplicate = client.post('/api/nutrition/goals', headers=h, json={**body, 'calories': 900})
    assert duplicate.status_code == 409, duplicate.text
    assert client.get('/api/nutrition/goals', headers=h).json()['items'][0]['calories'] == 2100
    assert client.post('/api/nutrition/goals', headers=h, json={**body, 'date': '2026-11-10'}).status_code == 201


@pytest.mark.parametrize('zone', ['America/New_York', 'Pacific/Auckland'])
def test_recurring_all_day_events_keep_dates_in_other_profile_timezones(client, users, zone):
    h = users[0]['headers']
    assert client.put('/api/profile', headers=h, json={'name': 'Persona', 'timezone': zone}).status_code == 200
    response = client.post('/api/calendar', headers=h, json={
        'title': 'Todo el día', 'start_date': '2026-11-09', 'end_date': '2026-11-10',
        'timezone': 'Europe/Madrid', 'recurrence': ['RRULE:FREQ=DAILY;COUNT=5'],
    })
    assert response.status_code == 201, response.text
    events = client.get('/api/calendar/agenda?start=2026-11-10&end=2026-11-10', headers=h).json()['items']
    assert [(e['start_date'], e['end_date']) for e in events] == [('2026-11-10', '2026-11-11')]


def test_editing_goal_to_an_existing_date_is_atomic(client, users):
    h = users[0]['headers']
    first = client.post('/api/nutrition/goals', headers=h, json={'date': '2026-11-09', 'calories': 2100}).json()
    second = client.post('/api/nutrition/goals', headers=h, json={'date': '2026-11-10', 'calories': 2200}).json()
    response = client.put('/api/nutrition/goals/' + second['id'], headers={**h, 'If-Match': '1'},
                          json={'date': first['date'], 'calories': 900})
    assert response.status_code == 409, response.text
    saved = client.get('/api/nutrition/goals/' + second['id'], headers=h).json()
    assert (saved['date'], saved['calories'], saved['version']) == ('2026-11-10', 2200, 1)


def test_deleting_routine_with_draft_keeps_it_resumable(client, users):
    from uuid import uuid4
    h = users[0]['headers']
    routine = client.post('/api/routine', headers=h, json={
        'title': 'Sesión en curso', 'week_start': '2026-11-09',
        'days': [{'day': 1, 'exercises': [{'name': 'Remo'}]}],
    }).json()
    ident = str(uuid4())
    draft = client.post('/api/training-sessions/' + ident, headers=h,
                        json={'routine_id': routine['id'], 'day': 1})
    assert draft.status_code == 200, draft.text
    response = client.delete('/api/routine/' + routine['id'], headers={**h, 'If-Match': '1'})
    assert response.status_code == 409, response.text
    assert client.get('/api/training-sessions/' + ident, headers=h).json()['finished'] is False
    assert client.get('/api/routine/' + routine['id'], headers=h).status_code == 200
