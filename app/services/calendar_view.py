from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
from app.domain.recurrence import bounded_recurrence, MAX_WORK_DAYS
from sqlalchemy import select, and_, or_, cast, String
from app.database.models import Event
from app.domain.time import aware, day_bounds
from app.domain.errors import DomainError
from app.services.resources import present


def _recurring_items(row, data, bounds, budget):
    lower, upper = bounds
    first = (aware(row.start_at).astimezone(ZoneInfo(row.timezone)) if row.start_at
             else datetime.combine(row.start_date, time.min))
    duration = (aware(row.end_at) - aware(row.start_at) if row.start_at
                else timedelta(days=(row.end_date - row.start_date).days))
    try:
        rules = bounded_recurrence(row.recurrence, first, upper, budget)
        for occurrence in rules.xafter(lower - duration, count=1000, inc=True):
            if occurrence >= upper:
                break
            if occurrence + duration <= lower:
                continue
            yield _occurrence(row, data, occurrence, duration)
    except (ValueError, TypeError, OverflowError):
        raise DomainError("Una recurrencia no puede representarse", 422) from None


def _occurrence(row, data, occurrence, duration):
    item = dict(data, occurrence_id=f"{row.id}:{occurrence.isoformat()}")
    if row.start_at:
        item.update(start_at=occurrence.isoformat(), end_at=(occurrence + duration).isoformat())
    else:
        item.update(start_date=occurrence.date().isoformat(),
                    end_date=(occurrence + duration).date().isoformat())
    return item


def _overlaps(row, start, end, lo, hi):
    if row.start_at:
        return aware(row.start_at) < hi and aware(row.end_at) > lo
    return row.start_date and row.start_date <= end and row.end_date > start


def agenda(db, actor, start, end):
    if end < start or (end - start).days > 366:
        raise DomainError("Consulta un intervalo de hasta 366 días", 422)
    lo, _ = day_bounds(start, actor.timezone)
    _, hi = day_bounds(end, actor.timezone)
    visible = db.scalars(select(Event).where(
        Event.owner_id == actor.id, Event.deleted.is_(False),
        or_(cast(Event.recurrence, String) != '[]',
            and_(Event.start_at < hi, Event.end_at > lo),
            and_(Event.start_date <= end, Event.end_date > start))
    ).order_by(Event.id).limit(1001)).all()
    if len(visible) > 1000:
        raise DomainError("Demasiados eventos; reduce el intervalo o archiva series antiguas", 422)
    budget = [MAX_WORK_DAYS]
    output = []
    for row in visible:
        data = present(row)
        if row.recurrence:
            bounds = (lo, hi) if row.start_at else (datetime.combine(start, time.min),
                                                   datetime.combine(end + timedelta(days=1), time.min))
            output.extend(_recurring_items(row, data, bounds, budget))
        elif _overlaps(row, start, end, lo, hi):
            output.append(data)
        if len(output) > 1000:
            raise DomainError("Demasiadas ocurrencias; reduce el intervalo de consulta", 422)
    return sorted(output, key=lambda e: e.get("start_at") or e.get("start_date") or "")[:1000]
