from datetime import date
from fastapi import APIRouter, Header
from pydantic import Field
from sqlalchemy import select
from app.api.deps import DB, Actor
from app.schemas.resources import Input
from app.services.ai import run_chat, available
from app.database.models import ChatMessage, Briefing
from app.services.resources import serialize
from app.services.summary import today_summary

router = APIRouter(prefix="/api", tags=["IA"])


class Message(Input):
    message: str = Field(min_length=1, max_length=6000)


@router.get("/chat/status")
def status(actor: Actor):
    return {"configured": available()}


@router.get("/chat")
def history(db: DB, actor: Actor):
    rows = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.owner_id == actor.id)
        .order_by(ChatMessage.created_at.desc())
        .limit(100)
    ).all()
    return {"items": [serialize(r) for r in reversed(rows)]}


@router.post("/chat")
def chat(body: Message, db: DB, actor: Actor, idempotency_key: str = Header(min_length=8, max_length=120)):
    return run_chat(db, actor, body.message, idempotency_key)


@router.post("/summary/recommendation")
def recommendation(db: DB, actor: Actor, idempotency_key: str = Header(min_length=8, max_length=120)):
    import json

    summary = today_summary(db, actor)
    result = run_chat(
        db,
        actor,
        "Dame tres recomendaciones breves para hoy sin guardar ni modificar registros. Datos: "
        + json.dumps(summary, default=str)[:4500],
        idempotency_key,
        allow_writes=False,
    )
    if not result.get("provider_error"):
        day = date.fromisoformat(summary["date"])
        row = db.scalar(select(Briefing).where(Briefing.owner_id == actor.id, Briefing.date == day))
        if row:
            row.content = result["reply"]
        else:
            db.add(Briefing(owner_id=actor.id, date=day, content=result["reply"]))
        db.commit()
    return result
