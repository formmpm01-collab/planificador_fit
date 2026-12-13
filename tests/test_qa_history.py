"""A sustained diary must retain individual series, dates, totals and account isolation."""
from datetime import date, datetime, UTC
from zoneinfo import ZoneInfo

from scripts.qa_history import seed_history


def test_two_month_diary_preserves_series_pagination_and_rolling_statistics(client, users, monkeypatch):
    from app.services import personal, summary
    instant = datetime(2026, 12, 13, 12, tzinfo=UTC)
    monkeypatch.setattr(personal, 'now', lambda: instant)
    monkeypatch.setattr(summary, 'now', lambda: instant)
    client.headers.update(users[0]['headers'])
    result = seed_history(client, date(2026, 12, 13))
    history = client.get('/api/workouts?limit=200').json()['items']
    assert len(history) == 27
    assert sum(row['volume_kg'] for row in history) == 86751
    assert result['days'] == 61
    assert len(client.get('/api/nutrition?limit=200').json()['items']) == 183
    assert len(client.get('/api/routine?limit=200').json()['items']) == 9
    assert len(client.get('/api/diet?limit=200').json()['items']) == 9
    totals = client.get('/api/nutrition/summary?date=2026-10-13').json()['totals']
    assert totals == {'calories': 1344.7, 'protein': 101.3, 'carbs': 144.5, 'fat': 36.4}
    all_pages = []
    for offset in range(0, 27, 7):
        all_pages.extend(client.get(f'/api/workouts?limit=7&offset={offset}').json()['items'])
    assert [row['id'] for row in all_pages] == [row['id'] for row in history]
    for row in history:
        local = datetime.fromisoformat(row['occurred_at']).astimezone(ZoneInfo('Europe/Madrid'))
        assert (local.hour, local.minute) == (18, 30)
        assert len(row['exercises'][0]['set_details']) == 3
        assert row['exercises'][-1]['set_details'][0]['duration_seconds'] >= 35
    stats = client.get('/api/progress/stats').json()
    assert stats['sessions'] == 12
    assert stats['volume_kg'] == 43416
    client.headers.update(users[1]['headers'])
    assert client.get('/api/workouts').json()['items'] == []
    assert client.get('/api/nutrition').json()['items'] == []
    assert client.get('/api/workouts/' + history[0]['id']).status_code == 403
