import json
from types import SimpleNamespace
from sqlalchemy import select
from app.database import models as m
from app.services.ai import run_chat
from app.services.google_sync import synchronize, resolve_conflict, payload
from app.services.resources import ResourceService
from app.integrations.google import GoogleError
from app.domain.errors import DomainError
import pytest


class Call:
    type = "function_call"

    def __init__(self, name, arguments, ident="call1"):
        self.name, self.arguments, self.call_id = name, json.dumps(arguments), ident

    def model_dump(self, **kwargs):
        return {"type": self.type, "name": self.name, "arguments": self.arguments, "call_id": self.call_id}


class FakeAI:
    def __init__(self, responses):
        self.responses = self
        self.values = iter(responses)
        self.calls = 0

    def create(self, **kwargs):
        self.calls += 1
        return next(self.values)


def response(calls=None, text="Guardado"):
    return SimpleNamespace(output=calls or [], output_text=text, usage=SimpleNamespace(total_tokens=10))


def test_ai_idempotency_and_tool_validation(db, client, users):
    user = db.get(m.User, users[0]["user"]["id"])
    task = {"title": "Preparar comida"}
    ai = FakeAI(
        [response([Call("create_task", task)]), response([Call("create_task", task, "call2")]), response()]
    )
    result = run_chat(db, user, "Crea una tarea para preparar comida", "request-123", ai)
    assert len(result["actions"]) == 1
    assert len(db.scalars(select(m.Task)).all()) == 1
    assert run_chat(db, user, "Crea una tarea para preparar comida", "request-123", ai) == result
    assert ai.calls == 3
    with pytest.raises(DomainError) as exc:
        run_chat(db, user, "Otra petición", "request-123", ai)
    assert exc.value.status == 409
    ai = FakeAI(
        [
            response([Call("create_task", {"title": "Ataque", "owner_id": users[1]["user"]["id"]})]),
            response(text="No se guardó"),
        ]
    )
    run_chat(db, user, "Crea una tarea", "request-456", ai)
    assert len(db.scalars(select(m.Task)).all()) == 1
    ai = FakeAI([response([Call("execute_sql", {"sql": "DROP TABLE users"})]), response(text="No permitido")])
    run_chat(db, user, "Consulta mis datos", "request-789", ai)
    assert len(db.scalars(select(m.User)).all()) == 3


def test_ai_can_add_a_validated_shopping_item_once(db, client, users):
    user = db.get(m.User, users[0]["user"]["id"])
    item = {"title": "Tomates", "quantity": 6, "unit": "ud", "category": "Verdura"}
    ai = FakeAI([response([Call("create_shopping_item", item)]), response(text="Añadidos")])
    result = run_chat(db, user, "Añade tomates a la lista", "shopping-request", ai)
    assert result["actions"] == [{"type": "shopping", "id": result["actions"][0]["id"], "title": "Tomates"}]
    saved = db.scalar(select(m.ShoppingItem))
    assert (saved.title, saved.quantity, saved.status) == ("Tomates", 6, "pending")
    assert run_chat(db, user, "Añade tomates a la lista", "shopping-request", ai) == result
    assert len(db.scalars(select(m.ShoppingItem)).all()) == 1


def setup_calendar(db, users):
    user = db.get(m.User, users[0]["user"]["id"])
    db.add(m.CalendarConnection(owner_id=user.id, tokens="fake", status="connected"))
    cal = m.GoogleCalendar(
        owner_id=user.id, google_id="test@example.com", name="Personal", writable=True, selected=True
    )
    db.add(cal)
    db.commit()
    return user, cal


class FakeGoogle:
    def __init__(self):
        self.remote = {}
        self.writes = 0
        self.fail = None
        self.invalid_token = False

    def events(self, calendar, sync_token=None):
        if self.invalid_token and sync_token:
            self.invalid_token = False
            raise GoogleError(410)
        return list(self.remote.values()), "sync-token"

    def write(self, calendar, ident, body, etag, deleted):
        self.writes += 1
        if self.fail:
            raise GoogleError(self.fail)
        if not etag and ident in self.remote:
            raise GoogleError(409)
        if etag and self.remote.get(ident, {}).get("etag") != etag:
            raise GoogleError(412)
        value = {"id": ident, "etag": '"v' + str(self.writes) + '"', **body}
        if deleted:
            value["status"] = "cancelled"
        self.remote[ident] = value
        return value

    def get_event(self, calendar, ident):
        return self.remote[ident]


def test_google_bidirectional_conflicts_delete_and_reset(db, client, users):
    user, cal = setup_calendar(db, users)
    service = ResourceService(db, user, "calendar")
    body = {
        "title": "Yoga",
        "start_at": "2026-09-21T09:00:00+02:00",
        "end_at": "2026-09-21T10:00:00+02:00",
        "calendar_id": cal.id,
    }
    row = service.create(body)
    google = FakeGoogle()
    synchronize(db, user.id, google)
    event = db.get(m.Event, row["id"])
    assert event.sync_state == "synced"
    assert len(google.remote) == 1
    assert not db.scalars(select(m.SyncJob)).all()
    service.replace(event.id, {**body, "title": "Yoga local"}, event.version)
    google.remote[event.google_id] = {
        **google.remote[event.google_id],
        "summary": "Yoga remoto",
        "etag": '"changed"',
    }
    synchronize(db, user.id, google)
    conflict = db.scalar(select(m.Conflict))
    assert conflict.local["title"] == "Yoga local"
    assert conflict.remote["summary"] == "Yoga remoto"
    assert event.sync_state == "conflict"
    resolve_conflict(db, user, conflict.id, "local")
    synchronize(db, user.id, google)
    assert google.remote[event.google_id]["summary"] == "Yoga local"
    google.invalid_token = True
    synchronize(db, user.id, google)
    assert event.title == "Yoga local"
    service.remove(event.id, event.version)
    synchronize(db, user.id, google)
    assert google.remote[event.google_id]["status"] == "cancelled"


def test_google_retry_no_duplicate_and_full_sync_preserves_pending(db, client, users):
    user, cal = setup_calendar(db, users)
    row = ResourceService(db, user, "calendar").create(
        {"title": "Caminar", "start_date": "2026-09-21", "end_date": "2026-09-22", "calendar_id": cal.id}
    )
    event = db.get(m.Event, row["id"])
    google = FakeGoogle()
    # Remote insert succeeded but the previous client lost its response.
    google.remote[event.google_id] = {"id": event.google_id, "etag": '"v1"', **payload(event)}
    synchronize(db, user.id, google)
    assert len(google.remote) == 1
    assert event.sync_state == "synced"
    assert google.writes == 0
    ResourceService(db, user, "calendar").replace(
        event.id,
        {"title": "Paseo local", "start_date": "2026-09-21", "end_date": "2026-09-22", "calendar_id": cal.id},
        event.version,
    )
    google.fail = 503
    synchronize(db, user.id, google)
    assert event.sync_state == "pending"
    assert db.scalar(select(m.SyncJob)).attempts == 1
    assert event.title == "Paseo local"


def test_google_readonly_and_disconnection(db, client, users):
    user, cal = setup_calendar(db, users)
    cal.writable = False
    db.commit()
    with pytest.raises(DomainError) as exc:
        ResourceService(db, user, "calendar").create(
            {
                "title": "No permitido",
                "start_date": "2026-09-21",
                "end_date": "2026-09-22",
                "calendar_id": cal.id,
            }
        )
    assert exc.value.status == 403
    conn = db.scalar(select(m.CalendarConnection))
    conn.status = "disconnected"
    db.commit()
    with pytest.raises(DomainError):
        synchronize(db, user.id, FakeGoogle())


def test_ai_readonly_recommendation_cannot_write(db, client, users):
    user = db.get(m.User, users[0]["user"]["id"])
    ai = FakeAI(
        [response([Call("create_task", {"title": "Injected task"})]), response(text="Consulta completada")]
    )
    run_chat(db, user, "Consulta mis datos", "readonly-request", ai, allow_writes=False)
    assert db.scalars(select(m.Task)).all() == []


def test_ai_provider_outage_preserves_completed_action(db, client, users):
    import httpx
    from openai import APIConnectionError

    user = db.get(m.User, users[0]["user"]["id"])

    class FailingAI(FakeAI):
        def create(self, **kwargs):
            if self.calls:
                raise APIConnectionError(request=httpx.Request("POST", "https://api.openai.com/v1/responses"))
            return super().create(**kwargs)

    ai = FailingAI([response([Call("create_task", {"title": "Persistente"})])])
    result = run_chat(db, user, "Crea una tarea Persistente", "outage-request", ai)
    assert result["provider_error"]
    assert len(result["actions"]) == 1
    assert run_chat(db, user, "Crea una tarea Persistente", "outage-request", ai) == result
    assert len(db.scalars(select(m.Task)).all()) == 1


def test_google_oauth_pkce_state_once(client, users, monkeypatch):
    from urllib.parse import urlparse, parse_qs
    from cryptography.fernet import Fernet
    from app.core.config import get_settings
    from app.api import google

    settings = get_settings()
    monkeypatch.setattr(settings, "google_client_id", "test-client")
    monkeypatch.setattr(settings, "google_client_secret", "test-secret")
    monkeypatch.setattr(settings, "encryption_key", Fernet.generate_key().decode())
    seen = []

    def exchange(body):
        seen.append(body)
        return {"access_token": "access-secret", "refresh_token": "refresh-secret", "expires_in": 3600}

    monkeypatch.setattr(google, "token_exchange", exchange)
    result = client.post("/api/google/connect", headers=users[0]["headers"])
    assert result.status_code == 200
    query = parse_qs(urlparse(result.json()["url"]).query)
    assert query["code_challenge_method"] == ["S256"]
    state = query["state"][0]
    response_ = client.get(
        "/api/google/callback", params={"state": state, "code": "test-code"}, follow_redirects=False
    )
    assert response_.status_code == 303
    assert len(seen[0]["code_verifier"]) >= 43
    assert client.get("/api/google/callback", params={"state": state, "code": "test-code"}).status_code == 400
    assert (
        client.get("/api/google/callback", params={"state": "forged", "code": "test-code"}).status_code == 400
    )
    assert client.get("/api/google/status", headers=users[0]["headers"]).json()["connected"]
    assert not client.get("/api/google/status", headers=users[1]["headers"]).json()["connected"]


def test_google_recurrence_cancelled_exception(db, client, users):
    from app.services.calendar_view import agenda
    from datetime import date

    user, cal = setup_calendar(db, users)
    google = FakeGoogle()
    google.remote["series"] = {
        "id": "series",
        "etag": "v1",
        "summary": "Serie",
        "start": {"dateTime": "2026-09-21T09:00:00+02:00", "timeZone": "Europe/Madrid"},
        "end": {"dateTime": "2026-09-21T10:00:00+02:00", "timeZone": "Europe/Madrid"},
        "recurrence": ["RRULE:FREQ=DAILY;COUNT=3"],
    }
    google.remote["exception"] = {
        "id": "exception",
        "etag": "v1",
        "status": "cancelled",
        "recurringEventId": "series",
        "originalStartTime": {"dateTime": "2026-09-22T09:00:00+02:00"},
    }
    synchronize(db, user.id, google)
    assert len(agenda(db, user, date(2026, 9, 21), date(2026, 9, 23))) == 2
