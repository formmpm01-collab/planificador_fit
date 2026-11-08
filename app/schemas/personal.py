from datetime import date
from typing import Literal

from pydantic import Field, model_validator, AwareDatetime, ConfigDict, field_validator

from app.schemas.resources import Input, Title, MealIn, WorkoutIn, ShoppingItemIn, Macros, valid_timezone


class Habit(Input):
    id: str = Field(min_length=1, max_length=50, pattern=r"^[a-zA-Z0-9_-]+$")
    title: Title
    days: list[int] = Field(default_factory=lambda: list(range(1, 8)), min_length=1, max_length=7)

    @model_validator(mode="after")
    def valid_days(self):
        if len(set(self.days)) != len(self.days) or any(d < 1 or d > 7 for d in self.days):
            raise ValueError("Días del hábito no válidos")
        return self


class SettingsIn(Input):
    target_weight_kg: float | None = Field(default=None, gt=0, le=500)
    weekly_workouts: int = Field(default=3, ge=1, le=14)
    training_days: list[int] = Field(default_factory=lambda: [1, 3, 5], max_length=7)
    habits: list[Habit] = Field(default_factory=list, max_length=20)
    onboarding_complete: bool = False

    @model_validator(mode="after")
    def unique_habits(self):
        if len({h.id for h in self.habits}) != len(self.habits):
            raise ValueError("Los identificadores de hábitos deben ser únicos")
        if len(set(self.training_days)) != len(self.training_days) or any(
            d < 1 or d > 7 for d in self.training_days
        ):
            raise ValueError("Días de entrenamiento no válidos")
        return self


class CheckinIn(Input):
    done: bool


class SetupIn(Input):
    settings: SettingsIn
    timezone: str
    nutrition: Macros
    goal_version: int = Field(default=0, ge=0)
    _tz = field_validator("timezone")(valid_timezone)


class ShoppingListIn(Input):
    items: list[ShoppingItemIn] = Field(min_length=1, max_length=200)


FAVORITE_SCHEMAS = {
    "nutrition": MealIn,
    "workouts": WorkoutIn,
    "shopping": ShoppingItemIn,
    "shopping_list": ShoppingListIn,
}


class FavoriteIn(Input):
    title: Title
    kind: Literal["nutrition", "workouts", "shopping", "shopping_list"]
    data: dict

    @model_validator(mode="after")
    def validate_data(self):
        self.data = FAVORITE_SCHEMAS[self.kind].model_validate(self.data).model_dump(mode="json")
        return self


class CopyWeek(Input):
    source_start: date
    target_start: date
    kinds: list[Literal["routine", "diet", "tasks", "calendar"]] = Field(min_length=1, max_length=4)

    @model_validator(mode="after")
    def weeks(self):
        if (
            self.source_start.weekday()
            or self.target_start.weekday()
            or self.source_start == self.target_start
        ):
            raise ValueError("Selecciona dos lunes distintos")
        if len(set(self.kinds)) != len(self.kinds):
            raise ValueError("No repitas los tipos de registro")
        return self


class BackupExport(Input):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)
    passphrase: str = Field(min_length=12, max_length=128)


class ReminderIn(Input):
    title: Title
    remind_at: AwareDatetime
    repeat: Literal["none", "daily", "weekly"] = "none"
    enabled: bool = True
