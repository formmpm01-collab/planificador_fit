from dataclasses import dataclass
from sqlalchemy import select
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
