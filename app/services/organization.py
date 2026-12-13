"""Read-only organization overview; writes keep each resource's existing contract."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select

from app.database.models import Task
from app.domain.errors import DomainError
from app.domain.time import aware, day_bounds, now
from app.services.calendar_view import agenda
from app.services.resources import present
from app.services.summary import upcoming_organization


def _backlog(db, actor, condition):
    rows=db.scalars(select(Task).where(Task.owner_id==actor.id, Task.status!='done', condition)
                    .order_by(Task.due_date, Task.created_at, Task.id).limit(51)).all()
    return {'items':[present(row) for row in rows[:50]],'has_more':len(rows)>50}


def overview(db, actor, day=None):
    day=day or now().astimezone(ZoneInfo(actor.timezone)).date()
    if day>date.max-timedelta(days=3):
        raise DomainError('Elige una fecha con tres días disponibles',422)
    result=upcoming_organization(db,actor,day)
    events=agenda(db,actor,day,day+timedelta(days=2))
    for group in result['days']:
        target=date.fromisoformat(group['date'])
        lo,hi=day_bounds(target,actor.timezone)
        group['events']=[event for event in events if (
            event.get('start_date') and event['start_date']<=group['date']<event['end_date']) or (
            event.get('start_at') and aware(datetime.fromisoformat(event['start_at']))<hi
            and aware(datetime.fromisoformat(event['end_at']))>lo)]
    result.update(timezone=actor.timezone,
                  overdue=_backlog(db,actor,Task.due_date<day),
                  undated=_backlog(db,actor,Task.due_date.is_(None)))
    return result
