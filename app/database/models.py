from uuid import uuid4
from datetime import date as Date, datetime
from sqlalchemy import String, Text, ForeignKey, JSON, UniqueConstraint, Index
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
    professional: Mapped[bool] = mapped_column(default=False)
    is_admin: Mapped[bool] = mapped_column(default=False)
    active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=now)


class AuthSession(Base):
    __tablename__ = "auth_sessions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    refresh_hash: Mapped[str] = mapped_column(String(64), unique=True)
    csrf_hash: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime]
    revoked: Mapped[bool] = mapped_column(default=False)


class Link(Base):
    __tablename__ = "links"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    professional_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    client_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    scopes: Mapped[list] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    expires_at: Mapped[datetime]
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
    occurred_at: Mapped[datetime] = mapped_column(index=True)
    duration_minutes: Mapped[int]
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
    category: Mapped[str] = mapped_column(String(80))
    purchased_at: Mapped[datetime] = mapped_column(default=now, index=True)


class Routine(Owned, Base):
    __tablename__ = "routines"
    title: Mapped[str] = mapped_column(String(160))
    week_start: Mapped[Date]
    days: Mapped[list] = mapped_column(JSON)
    active: Mapped[bool] = mapped_column(default=False)
    source: Mapped[str] = mapped_column(String(20), default="manual")
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    notes: Mapped[str] = mapped_column(Text, default="")


class Diet(Owned, Base):
    __tablename__ = "diets"
    title: Mapped[str] = mapped_column(String(160))
    week_start: Mapped[Date]
    days: Mapped[list] = mapped_column(JSON)
    active: Mapped[bool] = mapped_column(default=False)
    source: Mapped[str] = mapped_column(String(20), default="manual")
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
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


class CalendarConnection(Base):
    __tablename__ = "calendar_connections"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), unique=True)
    tokens: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="connected")
    last_error: Mapped[str | None] = mapped_column(Text)


class GoogleCalendar(Base):
    __tablename__ = "google_calendars"
    __table_args__ = (UniqueConstraint("owner_id", "google_id"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    google_id: Mapped[str] = mapped_column(String(512))
    name: Mapped[str] = mapped_column(String(200))
    writable: Mapped[bool]
    selected: Mapped[bool] = mapped_column(default=False)
    sync_token: Mapped[str | None] = mapped_column(Text)
    synced_at: Mapped[datetime | None]


class Event(Owned, Base):
    __tablename__ = "events"
    __table_args__ = (UniqueConstraint("calendar_id", "google_id"),)
    title: Mapped[str] = mapped_column(String(160))
    notes: Mapped[str] = mapped_column(Text, default="")
    location: Mapped[str] = mapped_column(String(300), default="")
    start_at: Mapped[datetime | None] = mapped_column(index=True)
    end_at: Mapped[datetime | None]
    start_date: Mapped[Date | None]
    end_date: Mapped[Date | None]
    timezone: Mapped[str] = mapped_column(String(80), default="Europe/Madrid")
    recurrence: Mapped[list] = mapped_column(JSON, default=list)
    shared_with: Mapped[str | None] = mapped_column(ForeignKey("users.id"))
    calendar_id: Mapped[str | None] = mapped_column(ForeignKey("google_calendars.id"))
    google_id: Mapped[str | None] = mapped_column(String(512))
    etag: Mapped[str | None] = mapped_column(String(200))
    remote_snapshot: Mapped[dict | None] = mapped_column(JSON)
    recurring_event_id: Mapped[str | None] = mapped_column(String(512))
    original_start: Mapped[dict | None] = mapped_column(JSON)
    deleted: Mapped[bool] = mapped_column(default=False)
    sync_state: Mapped[str] = mapped_column(String(20), default="local")


class SyncJob(Base):
    __tablename__ = "sync_jobs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    event_id: Mapped[str] = mapped_column(ForeignKey("events.id"), unique=True)
    attempts: Mapped[int] = mapped_column(default=0)
    next_attempt: Mapped[datetime] = mapped_column(default=now)
    last_error: Mapped[str | None] = mapped_column(Text)


class Conflict(Base):
    __tablename__ = "sync_conflicts"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    event_id: Mapped[str] = mapped_column(ForeignKey("events.id"), unique=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    local: Mapped[dict] = mapped_column(JSON)
    remote: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=now)


class OAuthState(Base):
    __tablename__ = "oauth_states"
    state_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    verifier: Mapped[str] = mapped_column(Text)
    expires_at: Mapped[datetime]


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


class Idempotency(Base):
    __tablename__ = "idempotency"
    __table_args__ = (UniqueConstraint("owner_id", "key"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    key: Mapped[str] = mapped_column(String(160))
    request_hash: Mapped[str] = mapped_column(String(64))
    result: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=now)


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=now)


class AIUsage(Base):
    __tablename__ = "ai_usage"
    __table_args__ = (UniqueConstraint("owner_id", "date"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    date: Mapped[Date]
    requests: Mapped[int] = mapped_column(default=0)
    tokens: Mapped[int] = mapped_column(default=0)


class Briefing(Base):
    __tablename__ = "briefings"
    __table_args__ = (UniqueConstraint("owner_id", "date"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    date: Mapped[Date]
    content: Mapped[str] = mapped_column(Text)


class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    content: Mapped[str] = mapped_column(String(500))
    read: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=now)


Index("ix_events_owner_start", Event.owner_id, Event.start_at)


class Lease(Base):
    __tablename__ = "leases"
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    token: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime]
