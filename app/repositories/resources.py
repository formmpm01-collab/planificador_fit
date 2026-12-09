from dataclasses import dataclass
from sqlalchemy import select, case
from app.domain.time import day_bounds
from app.database import models as m
from app.schemas import resources as s
from app.schemas.personal import FavoriteIn, ReminderIn


@dataclass(frozen=True)
class Resource:
    model: type
    schema: type
    date_field: str | None = None


RESOURCES = {
    "favorites": Resource(m.Favorite, FavoriteIn),
    "reminders": Resource(m.Reminder, ReminderIn, 'remind_at'),
    "workouts": Resource(m.Workout, s.WorkoutIn, "occurred_at"),
    "progress": Resource(m.Measurement, s.MeasurementIn, "date"),
    "nutrition": Resource(m.Meal, s.MealIn, "occurred_at"),
    "foods": Resource(m.Food, s.FoodIn),
    "nutrition/goals": Resource(m.Goal, s.GoalIn, "date"),
    "tasks": Resource(m.Task, s.TaskIn, "due_date"),
    "shopping": Resource(m.ShoppingItem, s.ShoppingItemIn),
    "routine": Resource(m.Routine, s.RoutineIn, "week_start"),
    "diet": Resource(m.Diet, s.DietIn, "week_start"),
    "limitations": Resource(m.Limitation, s.LimitationIn),
    "food-preferences": Resource(m.Preference, s.PreferenceIn),
    "calendar": Resource(m.Event, s.EventIn, "start_at"),
}


class ResourceRepository:
    def __init__(self, db, spec):
        self.db, self.spec = db, spec

    def get(self, ident):
        return self.db.get(self.spec.model, ident)

    def query(self, owner):
        return select(self.spec.model).where(self.spec.model.owner_id == owner)

    def list(self, actor, offset=0, limit=50, start=None, end=None, q=None, status=None,
             priority=None, category=None):
        cls = self.spec.model
        query = self.query(actor.id)
        if cls is m.Event:
            query = query.where(cls.deleted.is_(False))
        if q:
            column = getattr(cls, 'title', getattr(cls, 'name', None))
            if column is not None:
                query = query.where(column.icontains(q, autoescape=True))
        for key, value in [('status', status), ('priority', priority), ('category', category)]:
            if value and hasattr(cls, key):
                query = query.where(getattr(cls, key) == value)
        query = self._date_filters(query, actor.timezone, start, end)
        ordering = [cls.created_at.desc(), cls.id]
        if cls in (m.Workout, m.Meal):
            ordering = [cls.occurred_at.desc().nulls_last(), *ordering]
        if cls is m.Task:
            ordering = [case((cls.priority == 'high', 0), (cls.priority == 'medium', 1), else_=2), *ordering]
        return self.db.scalars(query.order_by(*ordering).offset(offset).limit(limit)).all()

    def _date_filters(self, query, timezone, start, end):
        cls = self.spec.model
        if self.spec.date_field and cls is not m.Event:
            col = getattr(cls, self.spec.date_field)
            timed = self.spec.date_field in ('occurred_at', 'remind_at')
            if start:
                query = query.where(col >= (day_bounds(start, timezone)[0] if timed else start))
            if end:
                query = query.where(col < day_bounds(end, timezone)[1]) if timed else query.where(col <= end)
        return query
