from datetime import datetime, date, timedelta
from sqlalchemy import select, delete
from app.database import models as m
from app.domain.time import now, aware
from app.domain.errors import DomainError
from app.integrations.google import GoogleClient, GoogleError
from app.services.resources import serialize
from app.services.leases import lease


def payload(event):
    start = (
        {"dateTime": aware(event.start_at).isoformat(), "timeZone": event.timezone}
        if event.start_at
        else {"date": event.start_date.isoformat()}
    )
    end = (
        {"dateTime": aware(event.end_at).isoformat(), "timeZone": event.timezone}
        if event.end_at
        else {"date": event.end_date.isoformat()}
    )
    return {
        "summary": event.title,
        "description": event.notes,
        "location": event.location,
        "start": start,
        "end": end,
        "recurrence": event.recurrence or [],
    }


def equivalent(event, remote):
    if remote.get("status") == "cancelled":
        return event.deleted
    if event.deleted:
        return False
    expected = payload(event)
    for key in ("summary", "description", "location", "recurrence"):
        if expected[key] != remote.get(key, [] if key == "recurrence" else ""):
            return False
    for key in ("start", "end"):
        if "date" in expected[key]:
            if expected[key]["date"] != remote.get(key, {}).get("date"):
                return False
        else:
            try:
                if datetime.fromisoformat(expected[key]["dateTime"]) != datetime.fromisoformat(
                    remote[key]["dateTime"].replace("Z", "+00:00")
                ):
                    return False
            except KeyError, ValueError:
                return False
    return True


def apply_remote(event, remote):
    event.remote_snapshot = remote
    event.etag = remote.get("etag", event.etag)
    event.deleted = remote.get("status") == "cancelled"
    event.recurring_event_id = remote.get("recurringEventId")
    event.original_start = remote.get("originalStartTime")
    if not event.deleted:
        event.title = remote.get("summary", "(Sin título)")[:160]
        event.notes = remote.get("description", "")
        event.location = remote.get("location", "")[:300]
        start, end = remote["start"], remote["end"]
        event.timezone = start.get("timeZone", event.timezone or "Europe/Madrid")
        event.start_at = (
            datetime.fromisoformat(start["dateTime"].replace("Z", "+00:00")) if "dateTime" in start else None
        )
        event.end_at = (
            datetime.fromisoformat(end["dateTime"].replace("Z", "+00:00")) if "dateTime" in end else None
        )
        event.start_date = date.fromisoformat(start["date"]) if "date" in start else None
        event.end_date = date.fromisoformat(end["date"]) if "date" in end else None
        event.recurrence = remote.get("recurrence", [])
    event.sync_state = "synced"
    event.version = (event.version or 0) + 1


def conflict(db, event, remote):
    row = db.scalar(select(m.Conflict).where(m.Conflict.event_id == event.id))
    if not row:
        row = m.Conflict(event_id=event.id, owner_id=event.owner_id, local=serialize(event), remote=remote)
        db.add(row)
        db.add(m.Notification(owner_id=event.owner_id, content=f"Hay un conflicto en «{event.title}»"))
    else:
        row.remote = remote
    event.sync_state = "conflict"


def clear_job(db, event):
    db.execute(delete(m.SyncJob).where(m.SyncJob.event_id == event.id))


def ingest(db, cal, remote):
    event = db.scalar(select(m.Event).where(m.Event.calendar_id == cal.id, m.Event.google_id == remote["id"]))
    if not event:
        event = m.Event(
            owner_id=cal.owner_id,
            calendar_id=cal.id,
            google_id=remote["id"],
            title="(Eliminado)",
            timezone="Europe/Madrid",
            recurrence=[],
            notes="",
            location="",
        )
        db.add(event)
        apply_remote(event, remote)
        return
    if event.sync_state == "conflict":
        conflict(db, event, remote)
    elif event.sync_state == "pending" and event.etag != remote.get("etag"):
        if equivalent(event, remote):
            apply_remote(event, remote)
            clear_job(db, event)
        else:
            conflict(db, event, remote)
    elif event.sync_state != "pending" and event.etag != remote.get("etag"):
        apply_remote(event, remote)


def connected(db, owner):
    db.expire_all()
    conn = db.scalar(select(m.CalendarConnection).where(m.CalendarConnection.owner_id == owner))
    if not conn or conn.status != "connected":
        raise DomainError("La conexión se ha desactivado", 409)
    return conn


def synchronize(db, owner, client=None):
    client = client or GoogleClient(db, owner)
    with lease(db, f"google:{owner}", seconds=600):
        connected(db, owner)
        calendars = db.scalars(
            select(m.GoogleCalendar).where(
                m.GoogleCalendar.owner_id == owner, m.GoogleCalendar.selected.is_(True)
            )
        ).all()
        calendar_ids = [c.id for c in calendars]
        db.commit()
        for cal_id in calendar_ids:
            cal = db.get(m.GoogleCalendar, cal_id)
            google_id, sync_token = cal.google_id, cal.sync_token
            db.commit()
            full = not sync_token
            try:
                remote_items, next_token = client.events(google_id, sync_token)
            except GoogleError as exc:
                if exc.status != 410:
                    raise
                full = True
                remote_items, next_token = client.events(google_id)
            connected(db, owner)
            cal = db.get(m.GoogleCalendar, cal_id)
            if not cal.selected:
                db.commit()
                continue
            for remote in remote_items:
                ingest(db, cal, remote)
            if full:
                seen = {r["id"] for r in remote_items}
                for event in db.scalars(select(m.Event).where(m.Event.calendar_id == cal_id)):
                    if event.google_id not in seen and event.etag and not event.deleted:
                        remote = {"id": event.google_id, "status": "cancelled"}
                        if event.sync_state in ("pending", "conflict"):
                            conflict(db, event, remote)
                        else:
                            apply_remote(event, remote)
            cal.sync_token, cal.synced_at = next_token, now()
            db.commit()
            jobs = db.scalars(
                select(m.SyncJob)
                .join(m.Event)
                .where(
                    m.Event.calendar_id == cal_id,
                    m.Event.sync_state == "pending",
                    m.SyncJob.next_attempt <= now(),
                )
                .limit(100)
            ).all()
            for job in jobs:
                event = db.get(m.Event, job.event_id)
                if not cal.writable:
                    job.last_error = "El calendario es de solo lectura"
                    db.commit()
                    continue
                ident, version, google_event_id = event.id, event.version, event.google_id
                body, etag, deleted = payload(event), event.etag, event.deleted
                db.commit()
                try:
                    remote = client.write(google_id, google_event_id, body, etag, deleted)
                except GoogleError as exc:
                    connected(db, owner)
                    event = db.get(m.Event, ident)
                    if exc.status in (409, 412):
                        db.commit()
                        remote = client.get_event(google_id, google_event_id)
                        connected(db, owner)
                        event = db.get(m.Event, ident)
                        if equivalent(event, remote):
                            apply_remote(event, remote)
                            clear_job(db, event)
                        else:
                            conflict(db, event, remote)
                    elif exc.status in (404, 410) and deleted:
                        event.sync_state = "synced"
                        clear_job(db, event)
                    else:
                        job = db.scalar(select(m.SyncJob).where(m.SyncJob.event_id == ident))
                        job.attempts += 1
                        job.last_error = f"Google HTTP {exc.status}"
                        job.next_attempt = now() + timedelta(
                            seconds=min(3600, 30 * 2 ** min(job.attempts, 7))
                        )
                    db.commit()
                    continue
                connected(db, owner)
                event = db.get(m.Event, ident)
                if event.version == version:
                    if not deleted:
                        apply_remote(event, remote)
                    else:
                        event.sync_state = "synced"
                    clear_job(db, event)
                else:
                    # A new local edit arrived during the request; preserve it for the next push.
                    event.etag = remote.get("etag", event.etag)
                    event.remote_snapshot = remote
                db.commit()
        conn = connected(db, owner)
        conn.last_error = None
        db.commit()
    return {"status": "synced", "calendars": len(calendar_ids)}


def resolve_conflict(db, actor, ident, choice):
    row = db.get(m.Conflict, ident)
    if not row or row.owner_id != actor.id:
        raise DomainError("Conflicto no encontrado", 404)
    event = db.get(m.Event, row.event_id)
    if choice == "remote":
        apply_remote(event, row.remote)
        clear_job(db, event)
    else:
        event.etag = row.remote.get("etag")
        if row.remote.get("status") == "cancelled" and not event.deleted:
            # Recreate using a fresh stable ID after an external deletion.
            event.google_id = m.uid().replace("-", "")
            event.etag = None
        event.sync_state = "pending"
        event.version += 1
        if not db.scalar(select(m.SyncJob).where(m.SyncJob.event_id == event.id)):
            db.add(m.SyncJob(event_id=event.id))
    db.delete(row)
    db.commit()
    return {"status": event.sync_state}
