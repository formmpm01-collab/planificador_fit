from datetime import date
from typing import Annotated
from fastapi import APIRouter, UploadFile, Form, Header
from fastapi.responses import Response
from app.api.deps import DB, Actor
from app.services.excel import template, preview, diet_template, diet_preview, MAX_BYTES
from app.services.resources import ResourceService
from app.domain.errors import DomainError
from app.services.training_excel import import_training_log, training_template

router = APIRouter(prefix="/api/imports/routine", tags=["Excel"])
diet_router = APIRouter(prefix="/api/imports/diet", tags=["Excel"])
workout_router = APIRouter(prefix="/api/imports/workouts", tags=["Excel"])


@router.get("/template")
def download_template(actor: Actor):
    return Response(
        template(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="rutina-fitlife.xlsx"'},
    )


@router.post("/preview")
@workout_router.post("/preview")
async def preview_file(file: UploadFile, actor: Actor):
    if not (file.filename or "").lower().endswith((".xlsx", ".xlsm")):
        raise DomainError("Selecciona un archivo .xlsx o .xlsm sin macros VBA", 422)
    return preview(await file.read(MAX_BYTES + 1))


@router.post("/confirm", status_code=201)
async def confirm(
    file: UploadFile,
    db: DB,
    actor: Actor,
    title: str = Form(),
    week_start: date = Form(),
    owner_id: str | None = Form(default=None),
):
    if owner_id:
        raise DomainError("Las importaciones siempre pertenecen a tu cuenta", 422, "personal_only")
    if not (file.filename or "").lower().endswith(".xlsx"):
        raise DomainError("Selecciona un archivo .xlsx", 422)
    result = preview(await file.read(MAX_BYTES + 1))
    if result.get("format") == "workout_log":
        raise DomainError("Revisa el histórico y usa la importación por series", 422)
    if not result["valid"]:
        raise DomainError("Corrige los errores antes de importar", 422, details=result["errors"])
    return ResourceService(db, actor, "routine").create(
        {"title": title, "week_start": week_start, "days": result["days"]}
    )


@workout_router.get('/template')
def download_training_template(actor: Actor):
    return Response(training_template(),
                    media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': 'attachment; filename="series-fitlife.xlsx"'})


@workout_router.post('/confirm', status_code=201)
async def confirm_training(
    file: UploadFile, db: DB, actor: Actor,
    idempotency_key: Annotated[str, Header(min_length=8, max_length=100)],
    title: str = Form(min_length=1, max_length=160),
    week_start: date = Form(),
    day_mapping: str | None = Form(default=None, max_length=200),
    owner_id: str | None = Form(default=None),
):
    if owner_id:
        raise DomainError("Las importaciones siempre pertenecen a tu cuenta", 422, "personal_only")
    if not (file.filename or '').lower().endswith(('.xlsx', '.xlsm')):
        raise DomainError('Selecciona un archivo .xlsx o .xlsm sin macros VBA', 422)
    content = await file.read(MAX_BYTES + 1)
    parsed = preview(content)
    if parsed.get('format') != 'workout_log':
        raise DomainError('Usa un libro con hojas Día 1…Día 7 y columnas S1 kg / S1 reps', 422)
    return import_training_log(db, actor, content, title, week_start, idempotency_key, parsed, day_mapping)


@diet_router.get("/template")
def download_diet_template(actor: Actor):
    return Response(
        diet_template(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="dieta-fitlife.xlsx"'},
    )


@diet_router.post("/preview")
async def preview_diet(file: UploadFile, actor: Actor):
    if not (file.filename or "").lower().endswith(".xlsx"):
        raise DomainError("Selecciona un archivo .xlsx", 422)
    return diet_preview(await file.read(MAX_BYTES + 1))


@diet_router.post("/confirm", status_code=201)
async def confirm_diet(
    file: UploadFile,
    db: DB,
    actor: Actor,
    title: str = Form(),
    week_start: date = Form(),
    owner_id: str | None = Form(default=None),
):
    if owner_id:
        raise DomainError("Las importaciones siempre pertenecen a tu cuenta", 422, "personal_only")
    if not (file.filename or "").lower().endswith(".xlsx"):
        raise DomainError("Selecciona un archivo .xlsx", 422)
    result = diet_preview(await file.read(MAX_BYTES + 1))
    if not result["valid"]:
        raise DomainError("Corrige los errores antes de importar", 422, details=result["errors"])
    return ResourceService(db, actor, "diet").create(
        {"title": title, "week_start": week_start, "days": result["days"]}
    )
