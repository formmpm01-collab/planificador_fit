from datetime import date, datetime
from pydantic import ValidationError
from sqlalchemy import select, update, delete, inspect
from app.database import models as m
from app.domain.errors import DomainError
from app.domain.time import now, day_bounds, aware
from app.repositories.resources import RESOURCES, ResourceRepository
from app.services.permissions import authorize, linked


def json_value(value):
    if isinstance(value, datetime):
        return aware(value).isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


def serialize(row):
    return {c.key: json_value(getattr(row, c.key)) for c in inspect(type(row)).columns}


def totals(items):
    return {
        k: round(sum(float(i.get(k, 0)) * float(i.get("grams", 100)) / 100 for i in items), 2)
        for k in ("calories", "protein", "carbs", "fat")
    }


def present(row):
    data = serialize(row)
    if isinstance(row, m.Meal):
        data["totals"] = totals(row.items)
    if isinstance(row, m.Diet):
        data["daily_totals"] = [
            {"day": d["day"], **totals([i for meal in d["meals"] for i in meal["items"]])} for d in row.days
        ]
    if isinstance(row, m.Workout):
        data["volume_kg"] = sum(e["sets"] * e["reps"] * e["weight_kg"] for e in row.exercises)
    if isinstance(row, m.ShoppingItem):
        data["purchased"] = row.status == "purchased"
    if isinstance(row, m.Event):
        for key in ("remote_snapshot", "etag", "google_id"):
            data.pop(key, None)
    return data


class ResourceService:
    def __init__(self, db, actor, kind):
        self.db, self.actor, self.kind = db, actor, kind
        self.spec = RESOURCES[kind]
        self.repo = ResourceRepository(db, self.spec)

    def validate_input(self, body):
        try:
            return self.spec.schema.model_validate(body)
        except ValidationError as exc:
            raise DomainError(
                "Revisa los datos del registro",
                422,
                "validation",
                [{"field": ".".join(map(str, e["loc"])), "message": e["msg"]} for e in exc.errors()],
            ) from None

    def access(self, owner, write=False):
        authorize(self.db, self.actor, owner, self.spec.scope, write, self.spec.professional_write)

    def get(self, ident, write=False):
        row = self.repo.get(ident)
        if not row:
            raise DomainError("Registro no encontrado", 404, "not_found")
        if isinstance(row, m.Event) and row.shared_with == self.actor.id and not write:
            if linked(self.db, row.owner_id, self.actor.id):
                return row
        self.access(row.owner_id, write)
        return row

    def list(self, owner=None, offset=0, limit=50, start=None, end=None):
        owner = owner or self.actor.id
        self.access(owner)
        query = self.repo.query(owner)
        cls = self.spec.model
        if cls is m.Event:
            query = select(cls).where(cls.owner_id == owner, cls.deleted.is_(False))
        if self.spec.date_field and cls is not m.Event:
            col = getattr(cls, self.spec.date_field)
            timed = self.spec.date_field == "occurred_at"
            user = self.db.get(m.User, owner)
            if start:
                query = query.where(col >= (day_bounds(start, user.timezone)[0] if timed else start))
            if end:
                query = (
                    query.where(col < day_bounds(end, user.timezone)[1]) if timed else query.where(col <= end)
                )
        return [
            present(r)
            for r in self.db.scalars(
                query.order_by(cls.created_at.desc(), cls.id).offset(offset).limit(limit)
            )
        ]

    def validate_relations(self, values, owner, existing=None):
        if self.kind == "workouts" and values.get("routine_id"):
            routine = self.db.get(m.Routine, values["routine_id"])
            if not routine or routine.owner_id != owner:
                raise DomainError("Rutina no disponible", 422)
        if self.kind == "calendar":
            if values.get("shared_with") and not linked(self.db, owner, values["shared_with"]):
                raise DomainError("La cita requiere un vínculo activo", 403, "forbidden")
            cal_id = values.get("calendar_id")
            if existing and existing.calendar_id != cal_id:
                raise DomainError("No se puede cambiar el calendario de un evento existente", 422)
            if cal_id:
                cal = self.db.get(m.GoogleCalendar, cal_id)
                if not cal or cal.owner_id != owner or not cal.selected or not cal.writable:
                    raise DomainError("Calendario no disponible para escritura", 403, "read_only")
            if existing and existing.sync_state == "conflict":
                raise DomainError("Resuelve primero el conflicto de sincronización", 409, "sync_conflict")

    def audit(self, row, action):
        self.db.add(
            m.Audit(
                actor_id=self.actor.id,
                owner_id=row.owner_id,
                resource=self.kind,
                resource_id=row.id,
                action=action,
                version=row.version,
                snapshot=present(row),
            )
        )

    def queue_event(self, row):
        if row.calendar_id:
            row.sync_state = "pending"
            if not row.google_id:
                row.google_id = row.id.replace("-", "")  # Google base32hex-compatible deterministic ID.
            job = self.db.scalar(select(m.SyncJob).where(m.SyncJob.event_id == row.id))
            if not job:
                self.db.add(m.SyncJob(event_id=row.id))
            else:
                job.next_attempt, job.attempts = now(), 0

    def create(self, body, owner=None, source="manual", commit=True):
        owner = owner or self.actor.id
        self.access(owner, True)
        validated = self.validate_input(body)
        values = validated.model_dump()
        # Nested fields must be JSON-native; outer date/datetime remain typed for SQLAlchemy.
        for key, value in validated.model_dump(mode="json").items():
            if isinstance(value, (list, dict)):
                values[key] = value
        self.validate_relations(values, owner)
        if self.kind in ("routine", "diet"):
            values.update(
                author_id=self.actor.id, source="professional" if owner != self.actor.id else source
            )
        row = self.spec.model(owner_id=owner, **values)
        self.db.add(row)
        self.db.flush()
        if isinstance(row, m.Event):
            self.queue_event(row)
        self.audit(row, "create")
        if owner != self.actor.id:
            self.db.add(
                m.Notification(owner_id=owner, content=f"{self.actor.name} ha actualizado tu {self.kind}")
            )
        if commit:
            self.db.commit()
        return present(row)

    def replace(self, ident, body, version):
        row = self.get(ident, True)
        validated = self.validate_input(body)
        values = validated.model_dump()
        for key, val in validated.model_dump(mode="json").items():
            if isinstance(val, (list, dict)):
                values[key] = val
        self.validate_relations(values, row.owner_id, row)
        if self.kind in ("routine", "diet"):
            values["author_id"] = self.actor.id
            values["source"] = "professional" if row.owner_id != self.actor.id else "manual"
        result = self.db.execute(
            update(self.spec.model)
            .where(self.spec.model.id == ident, self.spec.model.version == version)
            .values(**values, version=version + 1, updated_at=now())
        )
        if result.rowcount != 1:
            self.db.rollback()
            raise DomainError("El registro ha cambiado. Recarga antes de guardar", 409, "version_conflict")
        self.db.refresh(row)
        if isinstance(row, m.Event):
            self.queue_event(row)
        self.audit(row, "update")
        self.db.commit()
        return present(row)

    def remove(self, ident, version):
        row = self.get(ident, True)
        if isinstance(row, m.Event):
            self.validate_relations(
                self.spec.schema.model_validate(present_event_input(row)).model_dump(), row.owner_id, row
            )
            result = self.db.execute(
                update(m.Event)
                .where(m.Event.id == ident, m.Event.version == version)
                .values(deleted=True, version=version + 1)
            )
            if result.rowcount != 1:
                raise DomainError("El registro ha cambiado", 409, "version_conflict")
            self.db.refresh(row)
            self.queue_event(row)
            self.audit(row, "delete")
        else:
            self.audit(row, "delete")
            result = self.db.execute(
                delete(self.spec.model).where(self.spec.model.id == ident, self.spec.model.version == version)
            )
            if result.rowcount != 1:
                self.db.rollback()
                raise DomainError("El registro ha cambiado", 409, "version_conflict")
        self.db.commit()


def present_event_input(row):
    fields = RESOURCES["calendar"].schema.model_fields
    return {key: getattr(row, key) for key in fields}
