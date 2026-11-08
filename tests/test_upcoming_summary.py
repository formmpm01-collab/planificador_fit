from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest


@pytest.mark.parametrize('zone', ['Europe/Madrid', 'America/Los_Angeles'])
def test_home_shows_three_local_days_of_pending_tasks_and_reminders(client, users, monkeypatch, zone):
    from app.services import summary
    moment = datetime(2026, 3, 27, 23, 30, tzinfo=UTC)
    monkeypatch.setattr(summary, 'now', lambda: moment)
    headers = users[0]['headers']
    user = users[0]['user']
    assert client.put('/api/profile', headers=headers, json={
        'name': user['name'], 'timezone': zone,
    }).status_code == 200
    tz = ZoneInfo(zone)
    day = moment.astimezone(tz).date()
    for offset in (-1, 0, 1, 2, 3):
        assert client.post('/api/tasks', headers=headers, json={
            'title': f'Tarea {offset}', 'due_date': (day + timedelta(days=offset)).isoformat(),
            'status': 'in_progress' if offset == 1 else 'pending',
        }).status_code == 201
    client.post('/api/tasks', headers=headers, json={'title': 'Sin vencimiento'})
    client.post('/api/tasks', headers=headers, json={'title': 'Completada', 'due_date': day.isoformat(), 'status': 'done'})
    client.post('/api/tasks', headers=users[1]['headers'], json={'title': 'Privada', 'due_date': day.isoformat()})

    def reminder(title, offset, repeat='none', enabled=True, hour=9):
        when = datetime.combine(day + timedelta(days=offset), time(hour, 30), tzinfo=tz)
        return client.post('/api/reminders', headers=headers, json={
            'title': title, 'remind_at': when.astimezone(UTC).isoformat(), 'repeat': repeat, 'enabled': enabled,
        })

    reminder('Hoy', 0, hour=0)
    reminder('Pasado mañana', 2, hour=23)
    reminder('Fuera de plazo', 3)
    reminder('Pasado', -1)
    reminder('Diario', -10, 'daily')
    reminder('Semanal', -7, 'weekly')
    reminder('Desactivado', -3, 'daily', False)
    reminder('Empieza después', 3, 'daily')
    client.post('/api/reminders', headers=users[1]['headers'], json={
        'title': 'Recordatorio privado', 'remind_at': moment.isoformat(), 'repeat': 'daily',
    })
    response = client.get('/api/summary/today', headers=headers)
    assert response.status_code == 200, response.text
    window = response.json()['upcoming']
    assert window['start_date'] == day.isoformat()
    assert window['end_date'] == (day + timedelta(days=2)).isoformat()
    assert not window['truncated']
    for i, group in enumerate(window['days']):
        assert group['date'] == (day + timedelta(days=i)).isoformat()
        assert [task['title'] for task in group['tasks']] == [f'Tarea {i}']
        names = {reminder['title'] for reminder in group['reminders']}
        assert names == ({'Hoy', 'Diario', 'Semanal'} if i == 0 else {'Diario'} if i == 1 else {'Diario', 'Pasado mañana'})
        daily = next(r for r in group['reminders'] if r['title'] == 'Diario')
        local = datetime.fromisoformat(daily['occurs_at']).astimezone(tz)
        assert local.date().isoformat() == group['date']
        assert (local.hour, local.minute) == (9, 30)
