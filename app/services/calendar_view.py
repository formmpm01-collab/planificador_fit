from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
from dateutil.rrule import rrulestr
from sqlalchemy import select
from app.database.models import Event
from app.domain.time import aware, day_bounds
from app.domain.errors import DomainError
from app.services.resources import present


def agenda(db, actor, start, end):
    if end < start or (end - start).days > 366:
        raise DomainError("Consulta un intervalo de hasta 366 días", 422)
    lo, _ = day_bounds(start, actor.timezone)
    _, hi = day_bounds(end, actor.timezone)
    visible = db.scalars(select(Event).where(Event.owner_id == actor.id)).all()
    output = []
    for row in visible:
        if row.deleted:
            continue
        data = present(row)
        if row.recurrence:
            tz = ZoneInfo(row.timezone)
            first = (
                aware(row.start_at).astimezone(tz)
                if row.start_at
                else datetime.combine(row.start_date, time.min)
            )
            duration = (
                (aware(row.end_at) - aware(row.start_at))
                if row.start_at
                else timedelta(days=(row.end_date - row.start_date).days)
            )
            try:
                rules = rrulestr("\n".join(row.recurrence), dtstart=first)
                # All-day events are calendar dates, independent of either timezone.
                lower = lo if row.start_at else datetime.combine(start, time.min)
                upper = hi if row.start_at else datetime.combine(end + timedelta(days=1), time.min)
                occurrences = rules.xafter(lower - duration, count=1000, inc=True)
                for occurrence in occurrences:
                    if occurrence >= upper:
                        break
                    if occurrence + duration <= lower:
                        continue
                    item = dict(data, occurrence_id=f"{row.id}:{occurrence.isoformat()}")
                    if row.start_at:
                        item.update(
                            start_at=occurrence.isoformat(), end_at=(occurrence + duration).isoformat()
                        )
                    else:
                        item.update(
                            start_date=occurrence.date().isoformat(),
                            end_date=(occurrence + duration).date().isoformat(),
                        )
                    output.append(item)
            except ValueError, TypeError:
                raise DomainError("Una recurrencia no puede representarse", 422) from None
        elif row.start_at and aware(row.start_at) < hi and aware(row.end_at) > lo:
            output.append(data)
        elif row.start_date and row.start_date <= end and row.end_date > start:
            output.append(data)
    return sorted(output, key=lambda e: e.get("start_at") or e.get("start_date") or "")[:1000]
