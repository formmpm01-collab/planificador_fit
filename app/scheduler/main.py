import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from sqlalchemy import select, delete
from app.database.session import SessionLocal
from app.database.models import CalendarConnection, AuthSession, OAuthState
from app.domain.time import now
from app.services.google_sync import synchronize

log = logging.getLogger("fitlife.scheduler")


def sync_calendars():
    with SessionLocal() as db:
        owners = list(
            db.scalars(select(CalendarConnection.owner_id).where(CalendarConnection.status == "connected"))
        )
    for owner in owners:
        with SessionLocal() as db:
            try:
                synchronize(db, owner)
            except Exception as exc:
                db.rollback()
                conn = db.scalar(select(CalendarConnection).where(CalendarConnection.owner_id == owner))
                if conn:
                    conn.last_error = "No se pudo sincronizar. Reintenta o vuelve a conectar Google."
                    db.commit()
                log.warning("Calendar sync failed: %s", type(exc).__name__)


def cleanup():
    with SessionLocal() as db:
        db.execute(delete(AuthSession).where(AuthSession.expires_at < now()))
        db.execute(delete(OAuthState).where(OAuthState.expires_at < now()))
        db.commit()


def main():
    logging.basicConfig(level=logging.INFO)
    scheduler = BlockingScheduler(timezone="UTC", job_defaults={"coalesce": True, "max_instances": 1})
    scheduler.add_job(sync_calendars, "interval", minutes=5, id="google-sync", next_run_time=now())
    scheduler.add_job(cleanup, "interval", hours=12, id="cleanup")
    scheduler.start()


if __name__ == "__main__":
    main()
