"""Additional bounded chart data using already-authorized activity records."""
from sqlalchemy import select

from app.database import models as m
from app.domain.progress import activity_series
from app.services.resources import present


def insights(db, user, day, workouts):
    measurements = db.scalars(select(m.Measurement).where(
        m.Measurement.owner_id == user.id, m.Measurement.date <= day
    ).order_by(m.Measurement.date.desc(), m.Measurement.created_at.desc(), m.Measurement.id.desc()).limit(366)).all()
    config = db.scalar(select(m.PersonalSettings).where(m.PersonalSettings.owner_id == user.id))
    days, periods = activity_series([present(workout) for workout in workouts], day, user.timezone)
    return {
        'period': {'start_date': days[0]['date'], 'end_date': day.isoformat(), 'timezone': user.timezone},
        'activity_days': days, 'activity_periods': periods,
        'measurements': [present(row) for row in reversed(measurements[:365])],
        'measurements_truncated': len(measurements) > 365,
        'weight_goal_kg': config.data.get('target_weight_kg') if config else None,
    }
