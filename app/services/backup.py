"""Password-encrypted, authenticated portable backups. No identity credentials are exported."""

import base64
import json
import os
from datetime import date
from uuid import UUID, uuid5

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from pydantic import Field, ValidationError, AwareDatetime
from sqlalchemy import select

from app.database import models as m
from app.domain.errors import DomainError
from app.repositories.resources import RESOURCES
from app.schemas.resources import Input, Title
from app.schemas.personal import SettingsIn
from app.services.resources import ResourceService

MAX_SIZE = 2 * 1024 * 1024
MAX_RECORDS = 5000
MAGIC = b"FITLIFE2\n"


class BackupRow(Input):
    id: UUID
    data: dict


class PurchaseData(Input):
    supermarket: str = Field(default="", max_length=120)
    shopping_item_id: UUID
    title: Title
    quantity: float = Field(gt=0, le=100000)
    unit: str = Field(min_length=1, max_length=30)
    category: str = Field(min_length=1, max_length=80)
    purchased_at: AwareDatetime


class CheckinData(Input):
    habit_id: str = Field(min_length=1, max_length=50)
    date: date
    done: bool


class Bundle(Input):
    format: str
    resources: dict[str, list[BackupRow]]
    settings: SettingsIn
    purchases: list[BackupRow] = Field(max_length=5000)
    checkins: list[BackupRow] = Field(max_length=5000)
    shopping_state: dict[str, AwareDatetime] = Field(default_factory=dict)


def cipher(passphrase, salt):
    key = Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(passphrase.encode())
    return Fernet(base64.urlsafe_b64encode(key))


def export_data(db, actor, passphrase):
    from app.services.personal import settings
    from app.services.resources import serialize

    config = settings(db, actor)
    config.pop("version")
    data = {
        "format": "fitlife-v2",
        "resources": {},
        "settings": config,
        "purchases": [],
        "checkins": [],
        "shopping_state": {},
    }
    count = 0
    for kind, spec in RESOURCES.items():
        rows = db.scalars(
            select(spec.model).where(spec.model.owner_id == actor.id).limit(MAX_RECORDS + 1)
        ).all()
        if len(rows) > MAX_RECORDS:
            raise DomainError("Demasiados registros para una copia portable", 422)
        data["resources"][kind] = []
        for row in rows:
            if kind == "calendar" and row.deleted:
                continue
            snapshot = serialize(row)
            data["resources"][kind].append(
                {"id": row.id, "data": {k: snapshot[k] for k in spec.schema.model_fields}}
            )
            count += 1
            if kind == "shopping" and row.purchased_at:
                data["shopping_state"][row.id] = snapshot["purchased_at"]
    for key, model, schema in [
        ("purchases", m.ShoppingPurchase, PurchaseData),
        ("checkins", m.HabitCheckin, CheckinData),
    ]:
        for row in db.scalars(select(model).where(model.owner_id == actor.id)):
            values = serialize(row)
            data[key].append({"id": row.id, "data": {k: values[k] for k in schema.model_fields}})
            count += 1
            if count > MAX_RECORDS:
                raise DomainError("Demasiados registros para una copia portable", 422)
    if count > MAX_RECORDS:
        raise DomainError("Demasiados registros para una copia portable", 422)
    salt = os.urandom(16)
    encrypted = MAGIC + salt + cipher(passphrase, salt).encrypt(json.dumps(data).encode())
    if len(encrypted) > MAX_SIZE:
        raise DomainError("La copia supera el límite de 2 MB", 413)
    return encrypted


def restore_data(db, actor, content, passphrase):
    if len(content) > MAX_SIZE:
        raise DomainError("La copia supera el límite de 2 MB", 413)
    try:
        if not content.startswith(MAGIC):
            raise ValueError()
        offset = len(MAGIC)
        plain = cipher(passphrase, content[offset : offset + 16]).decrypt(content[offset + 16 :])
        bundle = Bundle.model_validate_json(plain)
        if bundle.format != "fitlife-v2" or set(bundle.resources) - set(RESOURCES):
            raise ValueError()
        if (
            sum(map(len, bundle.resources.values())) + len(bundle.purchases) + len(bundle.checkins)
            > MAX_RECORDS
        ):
            raise ValueError()
        validated = {
            kind: [
                (str(row.id), spec.schema.model_validate(row.data)) for row in bundle.resources.get(kind, [])
            ]
            for kind, spec in RESOURCES.items()
        }
        purchases = [(str(r.id), PurchaseData.model_validate(r.data)) for r in bundle.purchases]
        checkins = [(str(r.id), CheckinData.model_validate(r.data)) for r in bundle.checkins]
        for kind, rows in validated.items():
            if len({ident for ident, _ in rows}) != len(rows):
                raise ValueError()
    except InvalidToken, ValueError, ValidationError, TypeError, KeyError, RecursionError:
        raise DomainError(
            "Copia dañada, incompatible o contraseña incorrecta", 422, "invalid_backup"
        ) from None

    def mapped(ident, model):
        existing = db.get(model, ident)
        return ident if existing and existing.owner_id == actor.id else str(uuid5(UUID(actor.id), ident))

    count = 0
    # Parent routines must exist before importing workouts that reference them.
    order = sorted(validated, key=lambda k: (k != "routine", k == "workouts"))
    for kind in order:
        spec = RESOURCES[kind]
        service = ResourceService(db, actor, kind)
        for ident, body in validated[kind]:
            target = mapped(ident, spec.model)
            if db.get(spec.model, target):
                continue  # Merge safely: never overwrite an existing record.
            if kind == "nutrition/goals" and db.scalar(
                select(m.Goal).where(m.Goal.owner_id == actor.id, m.Goal.date == body.date)
            ):
                continue
            values = body.model_dump(mode="json")
            if kind == "workouts" and body.routine_id:
                target_routine = mapped(body.routine_id, m.Routine)
                if not db.get(m.Routine, target_routine):
                    db.rollback()
                    raise DomainError("La copia contiene una rutina que no existe", 422, "invalid_backup")
                values["routine_id"] = target_routine
            validated_body = service.validate_input(values)
            fields = validated_body.model_dump()
            for key, value in validated_body.model_dump(mode="json").items():
                if isinstance(value, (list, dict)):
                    fields[key] = value
            row = spec.model(id=target, owner_id=actor.id, **fields)
            if kind == "shopping" and ident in bundle.shopping_state:
                row.status = "purchased"
                row.purchased_at = bundle.shopping_state[ident]
            db.add(row)
            db.flush()
            service.audit(row, "restore")
            count += 1
    config = db.scalar(select(m.PersonalSettings).where(m.PersonalSettings.owner_id == actor.id))
    if not config:
        db.add(m.PersonalSettings(owner_id=actor.id, data=bundle.settings.model_dump(mode="json")))
    for ident, body in purchases:
        target = mapped(ident, m.ShoppingPurchase)
        if not db.get(m.ShoppingPurchase, target):
            values = body.model_dump()
            values["shopping_item_id"] = mapped(str(body.shopping_item_id), m.ShoppingItem)
            db.add(m.ShoppingPurchase(id=target, owner_id=actor.id, **values))
            count += 1
    for ident, body in checkins:
        existing = db.scalar(
            select(m.HabitCheckin).where(
                m.HabitCheckin.owner_id == actor.id,
                m.HabitCheckin.habit_id == body.habit_id,
                m.HabitCheckin.date == body.date,
            )
        )
        if not existing:
            db.add(m.HabitCheckin(id=mapped(ident, m.HabitCheckin), owner_id=actor.id, **body.model_dump()))
            count += 1
    db.add(
        m.Audit(
            actor_id=actor.id,
            owner_id=actor.id,
            resource="backup",
            resource_id=actor.id,
            action="restore",
            version=None,
            snapshot=None,
        )
    )
    db.commit()
    return {"created": count}
