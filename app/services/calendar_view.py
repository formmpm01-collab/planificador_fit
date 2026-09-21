from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
from dateutil.rrule import rrulestr
from sqlalchemy import select, or_
from app.database.models import Event
from app.domain.time import aware, day_bounds
from app.domain.errors import DomainError
from app.services.resources import present
from app.services.permissions import linked


def agenda(db, actor, start, end):
    if end < start or (end - start).days > 366:
        raise DomainError("Consulta un intervalo de hasta 366 días", 422)
    lo, _ = day_bounds(start, actor.timezone)
    _, hi = day_bounds(end, actor.timezone)
    rows = db.scalars(
        select(Event).where(or_(Event.owner_id == actor.id, Event.shared_with == actor.id))
    ).all()
    visible = [r for r in rows if r.owner_id == actor.id or linked(db, r.owner_id, actor.id)]
    exceptions = {
        (
            r.calendar_id,
            r.recurring_event_id,
            str((r.original_start or {}).get("dateTime") or (r.original_start or {}).get("date")),
        ): r
        for r in visible
        if r.recurring_event_id
    }
    output = []
    for row in visible:
        if row.deleted:
            continue
        data = present(row)
        if row.recurrence and not row.recurring_event_id:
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
                lower = lo if row.start_at else lo.astimezone(tz).replace(tzinfo=None)
                upper = hi if row.start_at else hi.astimezone(tz).replace(tzinfo=None)
                occurrences = rules.xafter(lower - duration, count=1000, inc=True)
                for occurrence in occurrences:
                    if occurrence >= upper:
                        break
                    if occurrence + duration <= lower:
                        continue
                    # Google's originalStartTime may have another offset; compare instants below.
                    overridden = False
                    for (cal, parent, original), _exception in exceptions.items():
                        if cal == row.calendar_id and parent == row.google_id:
                            try:
                                overridden = (
                                    datetime.fromisoformat(original.replace("Z", "+00:00")) == occurrence
                                    if "T" in original
                                    else original == occurrence.date().isoformat()
                                )
                            except ValueError:
                                overridden = False
                            if overridden:
                                break
                    if overridden:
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
                raise DomainError("Una recurrencia no puede representarse; revísala en Google", 422) from None
        elif row.start_at and aware(row.start_at) < hi and aware(row.end_at) > lo:
            output.append(data)
        elif row.start_date and row.start_date <= end and row.end_date > start:
            output.append(data)
    return sorted(output, key=lambda e: e.get("start_at") or e.get("start_date") or "")[:1000]
