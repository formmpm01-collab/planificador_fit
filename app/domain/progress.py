"""Calendar-day activity series, independent of HTTP and database adapters."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.domain.time import aware


def activity_series(records, today, timezone):
    start = today - timedelta(days=27)
    days = [{'date': (start + timedelta(days=index)).isoformat(), 'sessions': 0,
             'minutes': 0, 'timed_sessions': 0, 'volume_kg': 0} for index in range(28)]
    for record in records:
        if not record['occurred_at']:
            continue
        instant = datetime.fromisoformat(record['occurred_at'])
        offset = (aware(instant).astimezone(ZoneInfo(timezone)).date() - start).days
        if 0 <= offset < 28:
            row = days[offset]
            row['sessions'] += 1
            row['minutes'] += record['duration_minutes'] or 0
            row['timed_sessions'] += record['duration_minutes'] is not None
            row['volume_kg'] += record['volume_kg']
    periods = []
    for index in range(0, 28, 7):
        group = days[index:index + 7]
        periods.append({'start_date': group[0]['date'], 'end_date': group[-1]['date'],
                        **{key: sum(row[key] for row in group)
                           for key in ('sessions', 'minutes', 'timed_sessions', 'volume_kg')}})
    return days, periods
