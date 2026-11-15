from app.domain.nutrition import totals
from datetime import date, datetime
from pydantic import ValidationError
from sqlalchemy import select, update, delete, inspect
from sqlalchemy.exc import IntegrityError
from app.database import models as m
from app.domain.errors import DomainError
from app.domain.training import exercise_volume
from app.domain.time import now, aware
from app.repositories.resources import RESOURCES, ResourceRepository


def json_value(value):
    if isinstance(value, datetime):
        return aware(value).isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


def serialize(row):
    return {c.key: json_value(getattr(row, c.key)) for c in inspect(type(row)).columns}




def storage_values(validated):
    """Keep outer SQL date types and make nested JSON fields portable."""
    values = validated.model_dump()
    for key, value in validated.model_dump(mode="json").items():
        if isinstance(value, (list, dict)):
            values[key] = value
    return values


def present(row):
    data = serialize(row)
    if isinstance(row, m.Meal):
        data["totals"] = totals(row.items)
    if isinstance(row, m.Diet):
        data["daily_totals"] = [
            {"day": d["day"], **totals([i for meal in d["meals"] for i in meal["items"]])} for d in row.days
        ]
    if isinstance(row, m.Workout):
        data["volume_kg"] = round(sum(exercise_volume(e) for e in row.exercises), 2)
    if isinstance(row, m.ShoppingItem):
        data["purchased"] = row.status == "purchased"
    return data


class ResourceService:
    def __init__(self, db, actor, kind, repository=None):
        self.db, self.actor, self.kind = db, actor, kind
        self.spec = RESOURCES[kind]
        self.repo = repository if repository is not None else ResourceRepository(db, self.spec)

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

    def get(self, ident):
        row = self.repo.get(ident)
        if not row:
            raise DomainError("Registro no encontrado", 404, "not_found")
        if row.owner_id != self.actor.id:
            raise DomainError("No tienes acceso a estos datos", 403, "forbidden")
        return row

    def list(self, offset=0, limit=50, start=None, end=None, q=None, status=None, priority=None, category=None):
        if start and end and end < start:
            raise DomainError("La fecha final debe ser posterior al inicio", 422)
        rows = self.repo.list(self.actor, offset, limit, start, end, q, status, priority, category)
        return [present(row) for row in rows]

    def validate_relations(self, values, owner, existing=None):
        if self.kind == "workouts" and values.get("routine_id"):
            routine = self.db.get(m.Routine, values["routine_id"])
            if not routine or routine.owner_id != owner:
                raise DomainError("Rutina no disponible", 422)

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

    def create(self, body, commit=True):
        owner = self.actor.id
        validated = self.validate_input(body)
        values = storage_values(validated)
        self.validate_relations(values, owner)
        row = self.spec.model(owner_id=owner, **values)
        self.db.add(row)
        try:
            self.db.flush()
        except IntegrityError:
            self.db.rollback()
            if self.kind == 'nutrition/goals':
                raise DomainError('Ya hay un objetivo para esa fecha. Edita el objetivo existente.',
                                  409, 'duplicate_goal') from None
            raise
        self.audit(row, "create")
        if commit:
            self.db.commit()
        return present(row)

    def replace(self, ident, body, version):
        row = self.get(ident)
        validated = self.validate_input(body)
        values = storage_values(validated)
        self.validate_relations(values, row.owner_id, row)
        try:
            result = self.db.execute(
                update(self.spec.model)
                .where(self.spec.model.id == ident, self.spec.model.version == version)
                .values(**values, version=version + 1, updated_at=now())
            )
        except IntegrityError:
            self.db.rollback()
            if self.kind == 'nutrition/goals':
                raise DomainError('Ya hay un objetivo para esa fecha. Edita el objetivo existente.',
                                  409, 'duplicate_goal') from None
            raise
        if result.rowcount != 1:
            self.db.rollback()
            raise DomainError("El registro ha cambiado. Recarga antes de guardar", 409, "version_conflict")
        self.db.refresh(row)
        self.audit(row, "update")
        self.db.commit()
        return present(row)

    def remove(self, ident, version):
        row = self.get(ident)
        if isinstance(row, m.Routine):
            used = self.db.scalar(select(m.Workout.id).where(m.Workout.routine_id == ident).limit(1))
            draft = self.db.scalar(select(m.TrainingSession.id).where(
                m.TrainingSession.owner_id == self.actor.id,
                m.TrainingSession.finished.is_(False),
                m.TrainingSession.data['routine_id'].as_string() == ident).limit(1))
            if used or draft:
                raise DomainError('Esta rutina tiene entrenamientos asociados. Puedes desactivarla '
                                  'al editarla para conservar el histórico.', 409, 'routine_in_use')
        if isinstance(row, m.Event):
            result = self.db.execute(
                update(m.Event)
                .where(m.Event.id == ident, m.Event.version == version)
                .values(deleted=True, version=version + 1)
            )
            if result.rowcount != 1:
                raise DomainError("El registro ha cambiado", 409, "version_conflict")
            self.db.refresh(row)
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
