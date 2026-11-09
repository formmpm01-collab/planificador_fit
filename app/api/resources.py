from datetime import date as Date
from fastapi import APIRouter, Query, Header
from app.api.deps import DB, Actor
from app.repositories.resources import RESOURCES
from app.services.resources import ResourceService, present
from app.services.summary import today_summary, nutrition_summary, progress_stats
from app.services.calendar_view import agenda
from app.services.shopping import (
    history as shopping_history,
    purchase as purchase_item,
    restore as restore_item,
)
from app.database.models import Audit
from sqlalchemy import select
from app.domain.errors import DomainError
from app.schemas.resources import TaskBoardChange, TaskIn

router = APIRouter(prefix="/api")


@router.get("/summary/today", tags=["Resumen"])
def summary(db: DB, actor: Actor):
    return today_summary(db, actor)


@router.get("/nutrition/summary", tags=["Nutrición"])
def nutrition(db: DB, actor: Actor, date: Date):
    return nutrition_summary(db, actor, date)


@router.get("/progress/stats", tags=["Entrenamiento"])
def stats(db: DB, actor: Actor):
    return progress_stats(db, actor)


@router.get("/calendar/agenda", tags=["Calendario"])
def calendar_agenda(db: DB, actor: Actor, start: Date, end: Date):
    return {"items": agenda(db, actor, start, end)}


@router.get('/shopping/export', tags=['Lista de la compra'])
def export_shopping(db: DB, actor: Actor):
    from fastapi.responses import Response
    from app.database.models import ShoppingItem
    rows = db.scalars(select(ShoppingItem).where(
        ShoppingItem.owner_id == actor.id, ShoppingItem.status == 'pending')
        .order_by(ShoppingItem.supermarket, ShoppingItem.title, ShoppingItem.id))
    lines = ['FITLIFE · LISTA DE LA COMPRA', '']
    store = None
    def single(value):
        return ' '.join(str(value).split())
    for row in rows:
        name = row.supermarket or 'Sin supermercado'
        if store != name:
            lines.extend(['', single(name)])
            store = name
        lines.append(f'[ ] {single(row.title)} — {row.quantity:g} {single(row.unit)}'
                     + (f' · {single(row.notes)}' if row.notes else ''))
    return Response('\n'.join(lines), media_type='text/plain; charset=utf-8',
                    headers={'Content-Disposition':'attachment; filename="compra-fitlife.txt"',
                             'Cache-Control':'no-store'})


@router.get("/shopping/history", tags=["Lista de la compra"])
def shopping_history_endpoint(
    db: DB,
    actor: Actor,
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    q: str | None = Query(None, max_length=160),
    category: str | None = Query(None, max_length=80),
    start: Date | None = None,
    end: Date | None = None,
):
    return {"items": shopping_history(db, actor, offset, limit, q, category, start, end), "offset": offset, "limit": limit}


@router.post("/shopping/{ident}/purchase", tags=["Lista de la compra"])
def shopping_purchase(ident: str, db: DB, actor: Actor, if_match: str | None = Header(default=None)):
    return purchase_item(db, actor, ident, if_match)


@router.post("/shopping/{ident}/restore", tags=["Lista de la compra"])
def shopping_restore(ident: str, db: DB, actor: Actor, if_match: str | None = Header(default=None)):
    return restore_item(db, actor, ident, if_match)


def version_number(value):
    try:
        version = int(value.strip('"'))
        if version < 1:
            raise ValueError()
        return version
    except ValueError:
        raise DomainError("If-Match debe contener la versión del registro", 422) from None


@router.patch('/tasks/{ident}', tags=['tasks'])
def change_task(ident: str, body: TaskBoardChange, db: DB, actor: Actor, if_match: str = Header()):
    service = ResourceService(db, actor, 'tasks')
    task = service.get(ident)
    values = {name: getattr(task, name) for name in TaskIn.model_fields}
    values.update(body.model_dump(exclude_unset=True))
    return service.replace(ident, values, version_number(if_match))


def register_resource(kind, spec):
    def listing(
        db: DB,
        actor: Actor,
        owner_id: str | None = None,
        offset: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=200),
        start: Date | None = None,
        end: Date | None = None,
        q: str | None = Query(None, max_length=160),
        status: str | None = Query(None, max_length=20),
        priority: str | None = Query(None, max_length=10),
        category: str | None = Query(None, max_length=80),
    ):
        if owner_id:
            raise DomainError("Los registros siempre pertenecen a tu cuenta", 422, "personal_only")
        return {
            "items": ResourceService(db, actor, kind).list(offset, limit, start, end, q, status, priority, category),
            "offset": offset,
            "limit": limit,
        }

    def creating(body, db: DB, actor: Actor, owner_id: str | None = None):
        if owner_id:
            raise DomainError("Los registros siempre pertenecen a tu cuenta", 422, "personal_only")
        return ResourceService(db, actor, kind).create(body)

    creating.__annotations__["body"] = spec.schema

    def reading(ident: str, db: DB, actor: Actor):
        return present(ResourceService(db, actor, kind).get(ident))

    def replacing(ident: str, body, db: DB, actor: Actor, if_match: str = Header()):
        return ResourceService(db, actor, kind).replace(ident, body, version_number(if_match))

    replacing.__annotations__["body"] = spec.schema

    def removing(ident: str, db: DB, actor: Actor, if_match: str = Header()):
        ResourceService(db, actor, kind).remove(ident, version_number(if_match))

    def history(ident: str, db: DB, actor: Actor):
        ResourceService(db, actor, kind).get(ident)
        from app.services.resources import serialize

        return {
            "items": [
                serialize(r)
                for r in db.scalars(
                    select(Audit)
                    .where(Audit.resource == kind, Audit.resource_id == ident)
                    .order_by(Audit.created_at.desc())
                    .limit(100)
                )
            ]
        }

    for suffix, endpoint, methods, status in [
        ("", listing, ["GET"], 200),
        ("", creating, ["POST"], 201),
        ("/{ident}/history", history, ["GET"], 200),
        ("/{ident}", reading, ["GET"], 200),
        ("/{ident}", replacing, ["PUT"], 200),
        ("/{ident}", removing, ["DELETE"], 204),
    ]:
        router.add_api_route(
            "/" + kind + suffix,
            endpoint,
            methods=methods,
            status_code=status,
            tags=[kind],
            name=f"{kind.replace('/', '_')}_{endpoint.__name__}",
        )


# Register longer paths first to avoid /nutrition/{ident} shadowing /nutrition/goals.
for kind, spec in sorted(RESOURCES.items(), key=lambda pair: -len(pair[0])):
    register_resource(kind, spec)
