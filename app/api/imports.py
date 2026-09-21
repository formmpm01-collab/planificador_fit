from datetime import date
from fastapi import APIRouter, UploadFile, Form
from fastapi.responses import Response
from app.api.deps import DB, Actor
from app.services.excel import template, preview, MAX_BYTES
from app.services.resources import ResourceService
from app.domain.errors import DomainError

router = APIRouter(prefix="/api/imports/routine", tags=["Excel"])


@router.get("/template")
def download_template(actor: Actor):
    return Response(
        template(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="rutina-fitlife.xlsx"'},
    )


@router.post("/preview")
async def preview_file(file: UploadFile, actor: Actor):
    if not (file.filename or "").lower().endswith(".xlsx"):
        raise DomainError("Selecciona un archivo .xlsx", 422)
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
    result = preview(await file.read(MAX_BYTES + 1))
    if not result["valid"]:
        raise DomainError("Corrige los errores antes de importar", 422, details=result["errors"])
    return ResourceService(db, actor, "routine").create(
        {"title": title, "week_start": week_start, "days": result["days"]}, owner_id
    )
