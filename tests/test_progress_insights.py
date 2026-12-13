"""Chart data must be complete, local-day aware and strictly account scoped."""
from datetime import UTC, date, datetime, timedelta


def test_progress_series_cross_dst_exclude_future_and_preserve_missing_duration(client, users, monkeypatch):
    monkeypatch.setattr('app.services.summary.now', lambda: datetime(2026, 10, 26, 12, tzinfo=UTC))
    h = users[0]['headers']
    for instant, duration in [('2026-10-24T22:30:00Z', 30), ('2026-10-25T01:30:00Z', None),
                              ('2026-10-26T13:00:00Z', 99), (None, 99)]:
        r = client.post('/api/workouts', headers=h, json={'title': 'Serie temporal', 'occurred_at': instant,
            'duration_minutes': duration, 'exercises': [{'name': 'Remo', 'sets': 1, 'reps': 10, 'weight_kg': 20}]})
        assert r.status_code == 201
    client.post('/api/workouts', headers=users[1]['headers'], json={'title': 'Privado', 'occurred_at': '2026-10-25T08:00:00Z'})
    stats = client.get('/api/progress/stats', headers=h).json()
    assert stats['period']['start_date'] == '2026-09-29'
    assert stats['period']['end_date'] == '2026-10-26'
    assert stats['period']['timezone'] == 'Europe/Madrid'
    assert len(stats['activity_days']) == 28
    assert len(stats['activity_periods']) == 4
    day = next(row for row in stats['activity_days'] if row['date'] == '2026-10-25')
    assert day == {'date': '2026-10-25', 'sessions': 2, 'minutes': 30, 'timed_sessions': 1, 'volume_kg': 400}
    assert sum(row['sessions'] for row in stats['activity_periods']) == stats['sessions'] == 2
    assert sum(row['volume_kg'] for row in stats['activity_periods']) == stats['volume_kg'] == 400
    assert client.get('/api/progress/stats', headers=users[1]['headers']).json()['sessions'] == 1


def test_progress_chart_returns_latest_measurements_in_stable_order_without_future_or_other_accounts(client, users, monkeypatch):
    end = date(2026, 12, 13)
    monkeypatch.setattr('app.services.summary.now', lambda: datetime(2026, 12, 13, 12, tzinfo=UTC))
    h = users[0]['headers']
    for offset in range(368):
        r = client.post('/api/progress', headers=h, json={'date': (end-timedelta(days=offset)).isoformat(), 'weight_kg': 80})
        assert r.status_code == 201
    client.post('/api/progress', headers=h, json={'date': '2026-12-14', 'weight_kg': 90})
    client.post('/api/progress', headers=users[1]['headers'], json={'date': end.isoformat(), 'weight_kg': 100})
    stats = client.get('/api/progress/stats', headers=h).json()
    assert len(stats['measurements']) == 365
    assert stats['measurements'][-1]['date'] == end.isoformat()
    assert stats['measurements'][0]['date'] == (end-timedelta(days=364)).isoformat()
    assert stats['measurements_truncated'] is True
    assert stats['weight_goal_kg'] is None
    assert all(row['weight_kg'] == 80 for row in stats['measurements'])
    assert len(client.get('/api/progress/stats', headers=users[1]['headers']).json()['measurements']) == 1
