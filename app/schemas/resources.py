from datetime import date as Date, datetime
from typing import Annotated, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime, field_validator, model_validator

Positive = Annotated[float, Field(ge=0, le=100000)]
Title = Annotated[str, Field(min_length=1, max_length=160)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Macros(Input):
    calories: Positive = 0
    protein: Positive = 0
    carbs: Positive = 0
    fat: Positive = 0


class FoodIn(Macros):
    name: Title
    estimated: bool = False


class Ingredient(Macros):
    name: Title
    grams: Annotated[float, Field(gt=0, le=10000)]
    # Macros are per 100 g; snapshots keep historical meals stable.
    estimated: bool = False


class MealIn(Input):
    title: Title
    occurred_at: AwareDatetime
    items: list[Ingredient] = Field(min_length=1, max_length=100)
    estimated: bool = False
    notes: str = Field(default="", max_length=5000)


class GoalIn(Macros):
    date: Date


class ExerciseSet(Input):
    duration_seconds: int | None = Field(default=None, ge=0, le=86400)
    reps: int | None = Field(default=None, ge=0, le=1000)
    weight_kg: Positive | None = None


class Exercise(Input):
    name: Title
    sets: int = Field(default=1, ge=1, le=100)
    reps: int = Field(default=0, ge=0, le=1000)
    weight_kg: Positive = 0
    rest_seconds: int = Field(default=60, ge=0, le=3600)
    notes: str = Field(default="", max_length=1000)
    muscle: str = Field(default="", max_length=120)
    target: str = Field(default="", max_length=100)
    set_details: list[ExerciseSet] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def detailed_sets(self):
        if self.set_details:
            self.sets = len(self.set_details)
        return self


class WorkoutIn(Input):
    title: Title
    occurred_at: AwareDatetime | None = None
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    exercises: list[Exercise] = Field(default_factory=list, max_length=100)
    effort: int | None = Field(default=None, ge=1, le=10)
    notes: str = Field(default="", max_length=5000)
    routine_id: str | None = None


class MeasurementIn(Input):
    date: Date
    weight_kg: float = Field(gt=0, le=500)
    waist_cm: float | None = Field(default=None, gt=0, le=400)
    body_fat_percent: float | None = Field(default=None, gt=0, lt=100)


class TaskIn(Input):
    title: Title
    notes: str = Field(default="", max_length=5000)
    priority: Literal["low", "medium", "high"] = "medium"
    status: Literal["pending", "in_progress", "done"] = "pending"
    due_date: Date | None = None


class TaskBoardChange(Input):
    status: Literal["pending", "in_progress", "done"] | None = None
    priority: Literal["low", "medium", "high"] | None = None

    @model_validator(mode="after")
    def nonempty_change(self):
        if not self.model_fields_set or any(getattr(self, name) is None for name in self.model_fields_set):
            raise ValueError("Indica un estado o una prioridad válidos")
        return self


class ShoppingItemIn(Input):
    supermarket: str = Field(default="", max_length=120)
    title: Title
    quantity: Annotated[float, Field(gt=0, le=100000)] = 1
    unit: Annotated[str, Field(min_length=1, max_length=30)] = "ud"
    category: Annotated[str, Field(min_length=1, max_length=80)] = "Otros"
    notes: str = Field(default="", max_length=5000)


class RoutineDay(Input):
    day: int = Field(ge=1, le=7)
    exercises: list[Exercise] = Field(min_length=1, max_length=50)


class RoutineIn(Input):
    title: Title
    week_start: Date
    days: list[RoutineDay] = Field(min_length=1, max_length=7)
    active: bool = False
    notes: str = Field(default="", max_length=5000)

    @field_validator("days")
    @classmethod
    def unique_days(cls, days):
        if len({d.day for d in days}) != len(days):
            raise ValueError("Cada día solo puede aparecer una vez")
        return days


class DietMeal(Input):
    title: Title
    items: list[Ingredient] = Field(min_length=1, max_length=50)


class DietDay(Input):
    day: int = Field(ge=1, le=7)
    meals: list[DietMeal] = Field(min_length=1, max_length=10)


class DietIn(Input):
    title: Title
    week_start: Date
    days: list[DietDay] = Field(min_length=1, max_length=7)
    active: bool = False
    notes: str = Field(default="", max_length=5000)

    @field_validator("days")
    @classmethod
    def unique_days(cls, days):
        if len({d.day for d in days}) != len(days):
            raise ValueError("Cada día solo puede aparecer una vez")
        return days


class LimitationIn(Input):
    title: Title
    notes: str = Field(default="", max_length=5000)
    active: bool = True


class PreferenceIn(Input):
    title: Title
    kind: Literal["intolerance", "allergy", "preference", "avoid"]
    notes: str = Field(default="", max_length=5000)


def valid_timezone(value):
    try:
        ZoneInfo(value)
    except ZoneInfoNotFoundError, ValueError:
        raise ValueError("Zona horaria desconocida") from None
    return value


class EventIn(Input):
    title: Title
    notes: str = Field(default="", max_length=5000)
    location: str = Field(default="", max_length=300)
    start_at: AwareDatetime | None = None
    end_at: AwareDatetime | None = None
    start_date: Date | None = None
    end_date: Date | None = None
    timezone: str = "Europe/Madrid"
    recurrence: list[str] = Field(default_factory=list, max_length=20)
    _timezone = field_validator("timezone")(valid_timezone)

    @model_validator(mode="after")
    def interval(self):
        if self.start_date is not None:
            if self.start_at or self.end_at or not self.end_date or self.end_date <= self.start_date:
                raise ValueError("Evento de día completo: fin exclusivo posterior al inicio")
        elif not self.start_at or not self.end_at or self.end_at <= self.start_at or self.end_date:
            raise ValueError("El fin debe ser posterior al inicio, con zona horaria")
        if self.recurrence:
            from dateutil.rrule import rrulestr

            if any(
                not r.startswith(("RRULE:", "RDATE:", "EXDATE:")) or len(r) > 1000 for r in self.recurrence
            ):
                raise ValueError("Recurrencia no válida")
            for rule in self.recurrence:
                if rule.startswith("RRULE:"):
                    if "FREQ=" not in rule or any(
                        f"FREQ={v}" in rule for v in ("SECONDLY", "MINUTELY", "HOURLY")
                    ):
                        raise ValueError("Frecuencia mínima diaria")
            try:
                rrulestr(
                    "\n".join(self.recurrence),
                    dtstart=self.start_at or datetime.combine(self.start_date, datetime.min.time()),
                )
            except Exception:
                raise ValueError("Regla de recurrencia no válida") from None
        return self
