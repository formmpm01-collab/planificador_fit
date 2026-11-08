"""Personal planning and progress, independent of HTTP contracts."""

import hashlib
import json
from datetime import timedelta, UTC
from zoneinfo import ZoneInfo

from sqlalchemy import select, update

from app.database import models as m
from app.domain.errors import DomainError
from app.domain.time import now, day_bounds, aware
from app.repositories.resources import RESOURCES
from app.schemas.personal import SettingsIn, FavoriteIn
from app.services.resources import ResourceService, present
from app.services.summary import nutrition_summary


def settings(db, actor):
    row = db.scalar(select(m.PersonalSettings).where(m.PersonalSettings.owner_id == actor.id))
    return {
        **SettingsIn.model_validate(row.data if row else {}).model_dump(),
        "version": row.version if row else 0,
    }


def save_settings(db, actor, body, version, commit=True):
    row = db.scalar(select(m.PersonalSettings).where(m.PersonalSettings.owner_id == actor.id))
    if not row and version == 0:
        row = m.PersonalSettings(owner_id=actor.id, data=body.model_dump(mode="json"))
        db.add(row)
        db.flush()
    elif row:
        changed = db.execute(
            update(m.PersonalSettings)
            .where(m.PersonalSettings.id == row.id, m.PersonalSettings.version == version)
            .values(data=body.model_dump(mode="json"), version=version + 1, updated_at=now())
        )
        if changed.rowcount != 1:
            raise DomainError("Los objetivos han cambiado. Recarga la página", 409, "version_conflict")
        db.refresh(row)
    else:
        raise DomainError("Recarga los objetivos antes de guardarlos", 409, "version_conflict")
    db.add(
        m.Audit(
            actor_id=actor.id,
            owner_id=actor.id,
            resource="personal_settings",
            resource_id=row.id,
            action="update",
            version=row.version,
            snapshot=None,
        )
    )
    if commit:
        db.commit()
    return settings(db, actor)


def initial_setup(db, actor, body, version):
    save_settings(db, actor, body.settings, version, commit=False)
    day = now().astimezone(ZoneInfo(body.timezone)).date()
    goal = db.scalar(select(m.Goal).where(m.Goal.owner_id == actor.id, m.Goal.date == day))
    service = ResourceService(db, actor, "nutrition/goals")
    if goal:
        changed = db.execute(
            update(m.Goal)
            .where(m.Goal.id == goal.id, m.Goal.version == body.goal_version)
            .values(**body.nutrition.model_dump(), version=body.goal_version + 1)
        )
        if changed.rowcount != 1:
            db.rollback()
            raise DomainError(
                "Los objetivos nutricionales han cambiado. Recarga la configuración", 409, "version_conflict"
            )
        db.refresh(goal)
        service.audit(goal, "update")
    elif body.goal_version == 0:
        service.create({**body.nutrition.model_dump(), "date": day}, commit=False)
    else:
        db.rollback()
        raise DomainError("Recarga la configuración para guardar tus objetivos", 409, "version_conflict")
    actor.timezone = body.timezone
    db.commit()
    return settings(db, actor)


def checkin(db, actor, ident, day, done):
    config = settings(db, actor)
    habit = next((h for h in config["habits"] if h["id"] == ident), None)
    today = now().astimezone(ZoneInfo(actor.timezone)).date()
    if not habit:
        raise DomainError("Hábito no encontrado", 404)
    if day > today or day < today - timedelta(days=365) or day.isoweekday() not in habit["days"]:
        raise DomainError("Selecciona un día válido del hábito dentro del último año", 422)
    row = db.scalar(
        select(m.HabitCheckin)
        .where(
            m.HabitCheckin.owner_id == actor.id, m.HabitCheckin.habit_id == ident, m.HabitCheckin.date == day
        )
        .with_for_update()
    )
    if not row:
        row = m.HabitCheckin(owner_id=actor.id, habit_id=ident, date=day, done=done)
        db.add(row)
    elif row.done != done:
        row.done = done
        row.version += 1
    db.commit()
    return present(row)


def progress(db, actor):
    config = settings(db, actor)
    today = now().astimezone(ZoneInfo(actor.timezone)).date()
    monday = today - timedelta(days=today.weekday())
    lo, _ = day_bounds(monday, actor.timezone)
    _, hi = day_bounds(today, actor.timezone)
    workouts = db.scalars(
        select(m.Workout).where(
            m.Workout.owner_id == actor.id,
            m.Workout.occurred_at >= lo,
            m.Workout.occurred_at < hi,
            m.Workout.occurred_at <= now(),
        )
    ).all()
    checkins = db.scalars(
        select(m.HabitCheckin).where(
            m.HabitCheckin.owner_id == actor.id, m.HabitCheckin.date >= monday, m.HabitCheckin.date <= today
        )
    ).all()
    done = {(c.habit_id, c.date) for c in checkins if c.done}
    week = []
    for i in range(7):
        day = monday + timedelta(days=i)
        daily = [
            w for w in workouts if aware(w.occurred_at).astimezone(ZoneInfo(actor.timezone)).date() == day
        ]
        nutrition = nutrition_summary(db, actor, day) if day <= today else None
        planned = [h for h in config["habits"] if day.isoweekday() in h["days"]]
        week.append(
            {
                "date": day.isoformat(),
                "future": day > today,
                "sessions": len(daily),
                "minutes": sum(w.duration_minutes or 0 for w in daily),
                "volume_kg": sum(present(w)["volume_kg"] for w in daily),
                "calories": nutrition["totals"]["calories"] if nutrition else 0,
                "calorie_goal": nutrition["goals"]["calories"] if nutrition and nutrition["goals"] else None,
                "habits_done": sum((h["id"], day) in done for h in planned),
                "habits_planned": len(planned) if day <= today else 0,
            }
        )
    measurements = db.scalars(
        select(m.Measurement)
        .where(m.Measurement.owner_id == actor.id, m.Measurement.date <= today)
        .order_by(m.Measurement.date, m.Measurement.created_at)
    ).all()
    initial = measurements[0].weight_kg if measurements else None
    latest = measurements[-1].weight_kg if measurements else None
    target = config["target_weight_kg"]
    weight_percent = None
    if initial is not None and target is not None:
        weight_percent = (
            100
            if initial == target and latest == target
            else (
                max(0, min(100, round((latest - initial) / (target - initial) * 100)))
                if initial != target
                else 0
            )
        )
    return {
        "date": today.isoformat(),
        "settings": config,
        "week": week,
        "weekly_sessions": len(workouts),
        "workout_percent": min(100, round(len(workouts) / config["weekly_workouts"] * 100)),
        "habits_today": [
            {**h, "done": (h["id"], today) in done}
            for h in config["habits"]
            if today.isoweekday() in h["days"]
        ],
        "habits_completed": sum(d["habits_done"] for d in week),
        "habits_planned": sum(d["habits_planned"] for d in week),
        "weight": {"initial": initial, "latest": latest, "target": target, "percent": weight_percent},
    }


def copy_week(db, actor, body, key):
    fingerprint = hashlib.sha256(
        json.dumps(body.model_dump(mode="json"), sort_keys=True).encode()
    ).hexdigest()
    key = "week:" + key
    previous = db.scalar(
        select(m.PersonalOperation).where(
            m.PersonalOperation.owner_id == actor.id, m.PersonalOperation.key == key
        )
    )
    if previous:
        if previous.fingerprint != fingerprint:
            raise DomainError("Esta clave ya se utilizó con otra semana", 409, "idempotency_conflict")
        return previous.result
    shift = body.target_start - body.source_start
    end = body.source_start + timedelta(days=7)
    created, skipped = 0, 0
    for kind in body.kinds:
        spec = RESOURCES[kind]
        rows = db.scalars(select(spec.model).where(spec.model.owner_id == actor.id)).all()
        if len(rows) > 5000:
            raise DomainError("Demasiados registros para copiar en una operación", 422)
        for row in rows:
            values = {k: v for k, v in present(row).items() if k in spec.schema.model_fields}
            if kind in ("routine", "diet"):
                date = row.week_start
            elif kind == "tasks":
                date = row.due_date
            else:
                if row.deleted:
                    continue
                date = row.start_date or aware(row.start_at).astimezone(ZoneInfo(actor.timezone)).date()
            if date is None or not body.source_start <= date < end:
                continue
            if kind == "calendar" and row.recurrence:
                skipped += 1  # Existing recurring series already covers later weeks.
                continue
            if kind in ("routine", "diet"):
                values["week_start"] = row.week_start + shift
            elif kind == "tasks":
                values.update(due_date=row.due_date + shift, status="pending")
            else:
                for field in ("start_at", "end_at", "start_date", "end_date"):
                    val = getattr(row, field)
                    if val is not None:
                        if field.endswith("_at"):
                            zone = ZoneInfo(row.timezone)
                            moved = aware(val).astimezone(zone) + shift
                            if moved.astimezone(UTC).astimezone(zone).replace(tzinfo=None) != moved.replace(
                                tzinfo=None
                            ):
                                db.rollback()
                                raise DomainError(
                                    "Una hora del evento no existe por el cambio de horario. Ajusta el evento antes de copiar",
                                    422,
                                )
                            values[field] = moved.isoformat()
                        else:
                            values[field] = val + shift
            ResourceService(db, actor, kind).create(values, commit=False)
            created += 1
    result = {"created": created, "recurring_skipped": skipped}
    db.add(m.PersonalOperation(owner_id=actor.id, key=key, fingerprint=fingerprint, result=result))
    db.commit()
    return result


def apply_favorite(db, actor, ident, key):
    favorite = ResourceService(db, actor, "favorites").get(ident)
    if favorite.kind != "shopping_list":
        raise DomainError("Selecciona una lista de compra favorita", 422)
    operation_key = "favorite:" + key
    previous = db.scalar(
        select(m.PersonalOperation).where(
            m.PersonalOperation.owner_id == actor.id, m.PersonalOperation.key == operation_key
        )
    )
    fingerprint = hashlib.sha256((ident + ":" + str(favorite.version)).encode()).hexdigest()
    if previous:
        if previous.fingerprint != fingerprint:
            raise DomainError("La clave ya se utilizó con otra plantilla", 409, "idempotency_conflict")
        return previous.result
    validated = FavoriteIn.model_validate(
        {"title": favorite.title, "kind": favorite.kind, "data": favorite.data}
    )
    for item in validated.data["items"]:
        ResourceService(db, actor, "shopping").create(item, commit=False)
    result = {"created": len(validated.data["items"])}
    db.add(m.PersonalOperation(owner_id=actor.id, key=operation_key, fingerprint=fingerprint, result=result))
    db.commit()
    return result
