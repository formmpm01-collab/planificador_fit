from dataclasses import dataclass
from sqlalchemy import select
from app.database import models as m
from app.schemas import resources as s


@dataclass(frozen=True)
class Resource:
    model: type
    schema: type
    scope: str | None
    date_field: str | None = None
    professional_write: bool = False


RESOURCES = {
    "workouts": Resource(m.Workout, s.WorkoutIn, "training", "occurred_at"),
    "progress": Resource(m.Measurement, s.MeasurementIn, "training", "date"),
    "nutrition": Resource(m.Meal, s.MealIn, "nutrition", "occurred_at"),
    "foods": Resource(m.Food, s.FoodIn, "nutrition"),
    "nutrition/goals": Resource(m.Goal, s.GoalIn, "nutrition", "date", True),
    "tasks": Resource(m.Task, s.TaskIn, None, "due_date"),
    "shopping": Resource(m.ShoppingItem, s.ShoppingItemIn, None),
    "routine": Resource(m.Routine, s.RoutineIn, "training", "week_start", True),
    "diet": Resource(m.Diet, s.DietIn, "nutrition", "week_start", True),
    "limitations": Resource(m.Limitation, s.LimitationIn, "training"),
    "food-preferences": Resource(m.Preference, s.PreferenceIn, "nutrition"),
    "calendar": Resource(m.Event, s.EventIn, None, "start_at"),
}


class ResourceRepository:
    def __init__(self, db, spec):
        self.db, self.spec = db, spec

    def get(self, ident):
        return self.db.get(self.spec.model, ident)

    def query(self, owner):
        return select(self.spec.model).where(self.spec.model.owner_id == owner)
