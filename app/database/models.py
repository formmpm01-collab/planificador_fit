from uuid import uuid4
from datetime import date as Date, datetime
from sqlalchemy import String, Text, ForeignKey, JSON, UniqueConstraint, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.database.session import Base
from app.domain.time import now


def uid():
    return str(uuid4())


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    name: Mapped[str] = mapped_column(String(100))
    timezone: Mapped[str] = mapped_column(String(80), default="Europe/Madrid")
    weather_municipality: Mapped[str | None] = mapped_column(String(5), nullable=True)
    weather_version: Mapped[int] = mapped_column(default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(default=now)


class AuthSession(Base):
    __tablename__ = "auth_sessions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    refresh_hash: Mapped[str] = mapped_column(String(64), unique=True)
    csrf_hash: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime]
    revoked: Mapped[bool] = mapped_column(default=False)


class PasswordReset(Base):
    __tablename__ = "password_resets"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime]
    used_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=now)


class Owned:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    version: Mapped[int] = mapped_column(default=1)
    created_at: Mapped[datetime] = mapped_column(default=now)
    updated_at: Mapped[datetime] = mapped_column(default=now, onupdate=now)


class Workout(Owned, Base):
    __tablename__ = "workouts"
    title: Mapped[str] = mapped_column(String(160))
    occurred_at: Mapped[datetime | None] = mapped_column(index=True)
    duration_minutes: Mapped[int | None]
    exercises: Mapped[list] = mapped_column(JSON)
    effort: Mapped[int | None]
    notes: Mapped[str] = mapped_column(Text, default="")
    routine_id: Mapped[str | None] = mapped_column(ForeignKey("routines.id"))


class Measurement(Owned, Base):
    __tablename__ = "measurements"
    date: Mapped[Date] = mapped_column(index=True)
    weight_kg: Mapped[float]
    waist_cm: Mapped[float | None]
    body_fat_percent: Mapped[float | None]


class Food(Owned, Base):
    __tablename__ = "foods"
    name: Mapped[str] = mapped_column(String(160))
    calories: Mapped[float]
    protein: Mapped[float]
    carbs: Mapped[float]
    fat: Mapped[float]
    estimated: Mapped[bool] = mapped_column(default=False)


class Meal(Owned, Base):
    __tablename__ = "meals"
    title: Mapped[str] = mapped_column(String(160))
    occurred_at: Mapped[datetime] = mapped_column(index=True)
    items: Mapped[list] = mapped_column(JSON)
    estimated: Mapped[bool] = mapped_column(default=False)
    notes: Mapped[str] = mapped_column(Text, default="")


class Goal(Owned, Base):
    __tablename__ = "nutrition_goals"
    __table_args__ = (UniqueConstraint("owner_id", "date"),)
    date: Mapped[Date]
    calories: Mapped[float]
    protein: Mapped[float]
    carbs: Mapped[float]
    fat: Mapped[float]


class Task(Owned, Base):
    __tablename__ = "tasks"
    title: Mapped[str] = mapped_column(String(160))
    notes: Mapped[str] = mapped_column(Text, default="")
    priority: Mapped[str] = mapped_column(String(10), default="medium")
    status: Mapped[str] = mapped_column(String(15), default="pending")
    due_date: Mapped[Date | None] = mapped_column(index=True)


class ShoppingItem(Owned, Base):
    __tablename__ = "shopping_items"
    title: Mapped[str] = mapped_column(String(160))
    quantity: Mapped[float] = mapped_column(default=1)
    unit: Mapped[str] = mapped_column(String(30), default="ud")
    supermarket: Mapped[str] = mapped_column(String(120), default="")
    category: Mapped[str] = mapped_column(String(80), default="Otros")
    notes: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(15), default="pending", index=True)
    purchased_at: Mapped[datetime | None] = mapped_column(index=True)


class ShoppingPurchase(Base):
    """Immutable purchase snapshot, independent from the active shopping-list item."""

    __tablename__ = "shopping_purchases"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    shopping_item_id: Mapped[str] = mapped_column(String(36), index=True)
    title: Mapped[str] = mapped_column(String(160))
    quantity: Mapped[float]
    unit: Mapped[str] = mapped_column(String(30))
    supermarket: Mapped[str] = mapped_column(String(120), default="")
    category: Mapped[str] = mapped_column(String(80))
    purchased_at: Mapped[datetime] = mapped_column(default=now, index=True)


class Routine(Owned, Base):
    __tablename__ = "routines"
    title: Mapped[str] = mapped_column(String(160))
    week_start: Mapped[Date]
    days: Mapped[list] = mapped_column(JSON)
    active: Mapped[bool] = mapped_column(default=False)
    notes: Mapped[str] = mapped_column(Text, default="")


class Diet(Owned, Base):
    __tablename__ = "diets"
    title: Mapped[str] = mapped_column(String(160))
    week_start: Mapped[Date]
    days: Mapped[list] = mapped_column(JSON)
    active: Mapped[bool] = mapped_column(default=False)
    notes: Mapped[str] = mapped_column(Text, default="")


class Limitation(Owned, Base):
    __tablename__ = "limitations"
    title: Mapped[str] = mapped_column(String(160))
    notes: Mapped[str] = mapped_column(Text, default="")
    active: Mapped[bool] = mapped_column(default=True)


class Preference(Owned, Base):
    __tablename__ = "food_preferences"
    title: Mapped[str] = mapped_column(String(160))
    kind: Mapped[str] = mapped_column(String(20))
    notes: Mapped[str] = mapped_column(Text, default="")


class Event(Owned, Base):
    __tablename__ = "events"
    title: Mapped[str] = mapped_column(String(160))
    notes: Mapped[str] = mapped_column(Text, default="")
    location: Mapped[str] = mapped_column(String(300), default="")
    start_at: Mapped[datetime | None] = mapped_column(index=True)
    end_at: Mapped[datetime | None]
    start_date: Mapped[Date | None]
    end_date: Mapped[Date | None]
    timezone: Mapped[str] = mapped_column(String(80), default="Europe/Madrid")
    recurrence: Mapped[list] = mapped_column(JSON, default=list)
    deleted: Mapped[bool] = mapped_column(default=False)


class Audit(Base):
    __tablename__ = "audit"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    actor_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    resource: Mapped[str] = mapped_column(String(40))
    resource_id: Mapped[str] = mapped_column(String(36))
    action: Mapped[str] = mapped_column(String(30))
    version: Mapped[int | None]
    snapshot: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=now)


class PersonalSettings(Owned, Base):
    __tablename__ = "personal_settings"
    __table_args__ = (UniqueConstraint("owner_id"),)
    data: Mapped[dict] = mapped_column(JSON)


class HabitCheckin(Owned, Base):
    __tablename__ = "habit_checkins"
    __table_args__ = (UniqueConstraint("owner_id", "habit_id", "date"),)
    habit_id: Mapped[str] = mapped_column(String(50))
    date: Mapped[Date]
    done: Mapped[bool]


class Favorite(Owned, Base):
    __tablename__ = "favorites"
    title: Mapped[str] = mapped_column(String(160))
    kind: Mapped[str] = mapped_column(String(30))
    data: Mapped[dict] = mapped_column(JSON)


class PersonalOperation(Base):
    __tablename__ = "personal_operations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    key: Mapped[str] = mapped_column(String(160))
    fingerprint: Mapped[str] = mapped_column(String(64))
    result: Mapped[dict] = mapped_column(JSON)
    __table_args__ = (UniqueConstraint("owner_id", "key"),)


class Reminder(Owned, Base):
    __tablename__ = 'reminders'
    title: Mapped[str] = mapped_column(String(160))
    remind_at: Mapped[datetime]
    repeat: Mapped[str] = mapped_column(String(10), default='none')
    enabled: Mapped[bool] = mapped_column(default=True)


Index("ix_events_owner_start", Event.owner_id, Event.start_at)


class TrainingSession(Owned, Base):
    __tablename__ = 'training_sessions'
    day: Mapped[int]
    data: Mapped[dict] = mapped_column(JSON)
    finished: Mapped[bool] = mapped_column(default=False)
    result: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class RecoveryCode(Base):
    __tablename__ = 'recovery_codes'
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), unique=True)
    code_hash: Mapped[str] = mapped_column(String(64), unique=True)
    used_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=now)


class ErasureJob(Base):
    """Retry marker only: no identity, health payload or FK to an erased account."""
    __tablename__ = 'erasure_jobs'
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    subject_id: Mapped[str] = mapped_column(String(36), unique=True)
    created_at: Mapped[datetime] = mapped_column(default=now)


class AssistantAccount(Base):
    __tablename__ = 'assistant_accounts'
    __table_args__ = (CheckConstraint('used >= 0 AND used <= 5', name='ck_assistant_quota'),)
    owner_id: Mapped[str] = mapped_column(ForeignKey('users.id'), primary_key=True)
    key_cipher: Mapped[str | None] = mapped_column(Text, nullable=True)
    used: Mapped[int] = mapped_column(default=0)


class AssistantQuestion(Base):
    __tablename__ = 'assistant_questions'
    owner_id: Mapped[str] = mapped_column(ForeignKey('users.id'), primary_key=True)
    request_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    fingerprint: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16), default='pending')
    answer_cipher: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=now)
