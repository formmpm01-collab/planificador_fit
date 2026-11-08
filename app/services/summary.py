from datetime import timedelta
from zoneinfo import ZoneInfo
from sqlalchemy import select, func
from app.database import models as m
from app.domain.time import now, day_bounds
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
    }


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
        "minutes": sum(w.duration_minutes for w in workouts),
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
