from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo
from sqlalchemy import select, func, and_, or_
from app.database import models as m
from app.domain.time import now, day_bounds, aware
from app.services.resources import totals, present
from app.services.calendar_view import agenda


def nutrition_summary(db, user, day):
    lo, hi = day_bounds(day, user.timezone)
    meals = db.scalars(
        select(m.Meal).where(m.Meal.owner_id == user.id, m.Meal.occurred_at >= lo, m.Meal.occurred_at < hi)
    ).all()
    goal = db.scalar(
        select(m.Goal)
        .where(m.Goal.owner_id == user.id, m.Goal.date <= day)
        .order_by(m.Goal.date.desc())
        .limit(1)
    )
    return {
        "date": day.isoformat(),
        "totals": totals([i for meal in meals for i in meal.items]),
        "goals": present(goal) if goal else None,
        "meals": [present(r) for r in meals],
    }


def today_summary(db, user):
    day = now().astimezone(ZoneInfo(user.timezone)).date()
    lo, hi = day_bounds(day, user.timezone)
    workouts = db.scalars(
        select(m.Workout).where(
            m.Workout.owner_id == user.id, m.Workout.occurred_at >= lo, m.Workout.occurred_at < hi,
            m.Workout.occurred_at <= now()
        )
    ).all()
    tasks = db.scalars(
        select(m.Task)
        .where(m.Task.owner_id == user.id, m.Task.status != "done")
        .order_by(m.Task.due_date)
        .limit(100)
    ).all()
    shopping = db.scalars(
        select(m.ShoppingItem)
        .where(m.ShoppingItem.owner_id == user.id, m.ShoppingItem.status == "pending")
        .order_by(m.ShoppingItem.category, m.ShoppingItem.created_at)
        .limit(20)
    ).all()
    return {
        "date": day.isoformat(),
        "nutrition": nutrition_summary(db, user, day),
        "workouts": [present(w) for w in workouts],
        "tasks": [present(t) for t in tasks],
        "shopping": {"pending_count": db.scalar(select(func.count()).select_from(m.ShoppingItem).where(
            m.ShoppingItem.owner_id == user.id, m.ShoppingItem.status == 'pending')),
            "pending": [present(item) for item in shopping]},
        "events": agenda(db, user, day, day),
        "upcoming": upcoming_organization(db, user, day),
    }


def upcoming_organization(db, user, day):
    """Three calendar days in the user's zone, expanding local daily/weekly reminders."""
    end = day + timedelta(days=2)
    lo, _ = day_bounds(day, user.timezone)
    _, hi = day_bounds(end, user.timezone)
    tasks = db.scalars(select(m.Task).where(
        m.Task.owner_id == user.id, m.Task.status != 'done', m.Task.due_date >= day, m.Task.due_date <= end,
    ).order_by(m.Task.due_date, m.Task.created_at, m.Task.id).limit(501)).all()
    reminders = db.scalars(select(m.Reminder).where(
        m.Reminder.owner_id == user.id, m.Reminder.enabled.is_(True),
        or_(and_(m.Reminder.repeat == 'none', m.Reminder.remind_at >= lo, m.Reminder.remind_at < hi),
            and_(m.Reminder.repeat.in_(['daily', 'weekly']), m.Reminder.remind_at < hi)),
    ).order_by(m.Reminder.remind_at, m.Reminder.id).limit(501)).all()
    groups = [{'date': (day + timedelta(days=i)).isoformat(), 'tasks': [], 'reminders': []} for i in range(3)]
    by_date = {group['date']: group for group in groups}
    for task in tasks[:500]:
        by_date[task.due_date.isoformat()]['tasks'].append(present(task))
    zone = ZoneInfo(user.timezone)
    for reminder in reminders[:500]:
        original = aware(reminder.remind_at).astimezone(zone)
        for group in groups:
            target = datetime.fromisoformat(group['date']).date()
            if target < original.date():
                continue
            if reminder.repeat == 'none' and target != original.date():
                continue
            if reminder.repeat == 'weekly' and target.weekday() != original.weekday():
                continue
            occurrence = original if target == original.date() else datetime.combine(
                target, original.time().replace(tzinfo=None), zone,
            )
            # Normalize nonexistent spring-forward times and emit one occurrence per local day.
            occurrence = occurrence.astimezone(UTC).astimezone(zone)
            group['reminders'].append({**present(reminder), 'occurs_at': occurrence.astimezone(UTC).isoformat()})
    for group in groups:
        group['reminders'].sort(key=lambda r: (r['occurs_at'], r['id']))
    return {'start_date': day.isoformat(), 'end_date': end.isoformat(), 'days': groups,
            'truncated': len(tasks) > 500 or len(reminders) > 500}


def progress_stats(db, user):
    day = now().astimezone(ZoneInfo(user.timezone)).date()
    lo, _ = day_bounds(day - timedelta(days=27), user.timezone)
    _, hi = day_bounds(day, user.timezone)
    workouts = db.scalars(
        select(m.Workout).where(m.Workout.owner_id == user.id, m.Workout.occurred_at >= lo, m.Workout.occurred_at < hi,
                               m.Workout.occurred_at <= now())
    ).all()
    routines = db.scalars(
        select(m.Routine).where(m.Routine.owner_id == user.id, m.Routine.active.is_(True))
    ).all()
    planned = {
        (r.id, r.week_start + timedelta(days=d["day"] - 1))
        for r in routines
        for d in r.days
        if day - timedelta(days=27) <= r.week_start + timedelta(days=d["day"] - 1) <= day
    }
    completed = {
        (
            w.routine_id,
            w.occurred_at.replace(tzinfo=w.occurred_at.tzinfo or ZoneInfo("UTC"))
            .astimezone(ZoneInfo(user.timezone))
            .date(),
        )
        for w in workouts
        if w.routine_id
    }
    return {
        "sessions": len(workouts),
        "minutes": sum(w.duration_minutes or 0 for w in workouts),
        "volume_kg": sum(present(w)["volume_kg"] for w in workouts),
        "planned_sessions": len(planned),
        "completed_planned_sessions": len(planned & completed),
        "adherence_percent": round(100 * len(planned & completed) / len(planned), 1) if planned else None,
        "measurements": [
            present(r)
            for r in db.scalars(
                select(m.Measurement)
                .where(m.Measurement.owner_id == user.id)
                .order_by(m.Measurement.date)
                .limit(365)
            )
        ],
    }
