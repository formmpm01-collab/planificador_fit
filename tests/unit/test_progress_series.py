from copy import deepcopy
from datetime import date

from app.domain.progress import activity_series


def test_calendar_series_keeps_zero_days_and_does_not_invent_duration():
    records = [{'occurred_at': '2026-10-24T22:30:00Z', 'duration_minutes': None, 'volume_kg': 0},
               {'occurred_at': '2026-10-25T01:30:00Z', 'duration_minutes': 35, 'volume_kg': 160},
               {'occurred_at': None, 'duration_minutes': 40, 'volume_kg': 200}]
    before = deepcopy(records)
    days, periods = activity_series(records, date(2026, 10, 26), 'Europe/Madrid')
    assert records == before
    assert len(days) == 28 and len(periods) == 4
    assert days[-2] == {'date': '2026-10-25', 'sessions': 2, 'minutes': 35, 'timed_sessions': 1, 'volume_kg': 160}
    assert periods[-1]['start_date'] == '2026-10-20'
    assert periods[-1]['end_date'] == '2026-10-26'
    assert all(row['sessions'] == 0 for row in days[:-2])
