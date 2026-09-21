from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo


def now():
    return datetime.now(UTC)


def aware(value):
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value


def day_bounds(day, timezone):
    tz = ZoneInfo(timezone)
    return (
        datetime.combine(day, time.min, tz).astimezone(UTC),
        datetime.combine(day + timedelta(days=1), time.min, tz).astimezone(UTC),
    )
