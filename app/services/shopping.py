from sqlalchemy import select, update

from app.database import models as m
from app.domain.errors import DomainError
from app.domain.time import now, day_bounds
from app.services.resources import present


def _item(db, actor, ident):
    item = db.scalar(select(m.ShoppingItem).filter_by(id=ident, owner_id=actor.id))
    if not item:
        raise DomainError("Artículo no encontrado", 404, "not_found")
    return item


def _version(value):
    try:
        version = int(value.strip('"'))
        if version < 1:
            raise ValueError
        return version
    except AttributeError, ValueError:
        raise DomainError("If-Match debe contener la versión del artículo", 422, "validation") from None


def _mutate(db, actor, ident, if_match, to_status):
    from_status = "pending" if to_status == "purchased" else "purchased"
    item = _item(db, actor, ident)
    version = _version(if_match)
    if item.status != from_status:
        message = (
            "El artículo ya figura como comprado"
            if to_status == "purchased"
            else "El artículo ya está en tu lista"
        )
        raise DomainError(message, 409, "invalid_purchase_state")
    values = {"status": to_status, "version": version + 1, "updated_at": now()}
    values["purchased_at"] = now() if to_status == "purchased" else None
    result = db.execute(
        update(m.ShoppingItem)
        .where(
            m.ShoppingItem.id == item.id,
            m.ShoppingItem.version == version,
            m.ShoppingItem.status == from_status,
        )
        .values(**values)
    )
    if result.rowcount != 1:
        db.rollback()
        raise DomainError("El artículo ha cambiado. Recarga antes de continuar", 409, "version_conflict")
    db.refresh(item)
    return item


def purchase(db, actor, ident, if_match):
    item = _mutate(db, actor, ident, if_match, "purchased")
    db.add(
        m.ShoppingPurchase(
            owner_id=actor.id,
            shopping_item_id=item.id,
            title=item.title,
            quantity=item.quantity,
            unit=item.unit,
            category=item.category,
            supermarket=item.supermarket,
            purchased_at=item.purchased_at,
        )
    )
    _audit(db, actor, item, "purchase")
    db.commit()
    return present(item)


def restore(db, actor, ident, if_match):
    item = _mutate(db, actor, ident, if_match, "pending")
    _audit(db, actor, item, "restore")
    db.commit()
    return present(item)


def _audit(db, actor, item, action):
    db.add(
        m.Audit(
            actor_id=actor.id,
            owner_id=actor.id,
            resource="shopping",
            resource_id=item.id,
            action=action,
            version=item.version,
            snapshot=present(item),
        )
    )


def history(db, actor, filters):
    query = select(m.ShoppingPurchase).where(m.ShoppingPurchase.owner_id == actor.id)
    if filters.start and filters.end and filters.end < filters.start:
        raise DomainError('La fecha final debe ser posterior al inicio', 422)
    if filters.q:
        query = query.where(m.ShoppingPurchase.title.icontains(filters.q, autoescape=True))
    if filters.category:
        query = query.where(m.ShoppingPurchase.category == filters.category)
    if filters.start:
        query = query.where(m.ShoppingPurchase.purchased_at >= day_bounds(filters.start, actor.timezone)[0])
    if filters.end:
        query = query.where(m.ShoppingPurchase.purchased_at < day_bounds(filters.end, actor.timezone)[1])
    rows = db.scalars(
        query.order_by(m.ShoppingPurchase.purchased_at.desc(), m.ShoppingPurchase.id)
        .offset(filters.offset)
        .limit(filters.limit)
    ).all()
    return [present(row) for row in rows]
