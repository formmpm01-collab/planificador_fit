from datetime import date
from typing import Annotated

from fastapi import APIRouter, Header, UploadFile, File, Form, Response
from starlette.concurrency import run_in_threadpool

from app.api.deps import Actor, DB
from app.api.resources import version_number
from app.schemas.personal import SettingsIn, CheckinIn, CopyWeek, BackupExport, SetupIn
from app.services import personal, backup

router = APIRouter(prefix="/api", tags=["Espacio personal"])


@router.get("/wellness/settings")
def get_settings(db: DB, actor: Actor):
    return personal.settings(db, actor)


@router.put("/wellness/settings")
def put_settings(body: SettingsIn, db: DB, actor: Actor, if_match: str = Header()):
    # Zero represents the as-yet unconfigured personal settings.
    version = 0 if if_match == "0" else version_number(if_match)
    return personal.save_settings(db, actor, body, version)


@router.post("/wellness/setup")
def setup(body: SetupIn, db: DB, actor: Actor, if_match: str = Header()):
    version = 0 if if_match == "0" else version_number(if_match)
    return personal.initial_setup(db, actor, body, version)


@router.put("/wellness/habits/{ident}/{day}")
def habit_checkin(ident: str, day: date, body: CheckinIn, db: DB, actor: Actor):
    return personal.checkin(db, actor, ident, day, body.done)


@router.get("/wellness/progress")
def progress(db: DB, actor: Actor):
    return personal.progress(db, actor)


@router.get("/planning/overview")
def organization_overview(db: DB, actor: Actor, day: date | None = None):
    from app.services.organization import overview
    return overview(db, actor, day)


@router.post("/planning/copy-week")
def copy_week(
    body: CopyWeek,
    db: DB,
    actor: Actor,
    idempotency_key: Annotated[str, Header(min_length=8, max_length=100)],
):
    return personal.copy_week(db, actor, body, idempotency_key)


@router.post("/favorites/{ident}/apply")
def apply_favorite(
    ident: str, db: DB, actor: Actor, idempotency_key: Annotated[str, Header(min_length=8, max_length=100)]
):
    return personal.apply_favorite(db, actor, ident, idempotency_key)


@router.post("/backups/export")
def export_backup(body: BackupExport, db: DB, actor: Actor):
    return Response(
        backup.export_data(db, actor, body.passphrase),
        media_type="application/octet-stream",
        headers={"Content-Disposition": 'attachment; filename="fitlife.fitlife"'},
    )


@router.post("/backups/restore")
async def restore_backup(
    db: DB,
    actor: Actor,
    file: Annotated[UploadFile, File()],
    passphrase: Annotated[str, Form(min_length=12, max_length=128)],
):
    content = await file.read(backup.MAX_SIZE + 1)
    return await run_in_threadpool(backup.restore_data, db, actor, content, passphrase)
