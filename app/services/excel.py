from io import BytesIO
from zipfile import ZipFile, BadZipFile
from openpyxl import load_workbook, Workbook
from pydantic import ValidationError
from app.schemas.resources import Exercise
from app.domain.errors import DomainError

HEADERS = ["dia", "ejercicio", "series", "repeticiones", "carga_kg", "descanso_segundos", "notas"]
MAX_BYTES = 2 * 1024 * 1024


def template():
    book = Workbook()
    sheet = book.active
    sheet.title = "Rutina"
    sheet.append(HEADERS)
    sheet.append([1, "Sentadilla", 3, 10, 20, 60, "Técnica controlada"])
    sheet.freeze_panes = "A2"
    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = 24
    out = BytesIO()
    book.save(out)
    return out.getvalue()


def preview(content):
    if len(content) > MAX_BYTES:
        raise DomainError("El archivo supera 2 MB", 413)
    try:
        with ZipFile(BytesIO(content)) as archive:
            if sum(i.file_size for i in archive.infolist()) > 20 * 1024 * 1024:
                raise DomainError("El archivo descomprimido supera 20 MB", 413)
            if any("vbaproject" in name.lower() for name in archive.namelist()):
                raise DomainError("No se admiten macros", 422)
        book = load_workbook(BytesIO(content), read_only=True, data_only=False, keep_links=False)
        sheet = book.active
        rows = sheet.iter_rows()
        headers = [str(c.value or "").strip().lower() for c in next(rows)]
        if headers != HEADERS:
            raise DomainError("Usa las columnas de la plantilla oficial", 422)
        days, errors, count = {}, [], 0
        for line, cells in enumerate(rows, 2):
            if line > 501:
                raise DomainError("Máximo 500 filas", 422)
            if all(c.value is None for c in cells):
                continue
            count += 1
            if any(c.data_type == "f" for c in cells):
                errors.append({"row": line, "message": "No se admiten fórmulas"})
                continue
            try:
                values = [c.value for c in cells]
                day = int(values[0])
                if not 1 <= day <= 7 or float(values[0]) != day:
                    raise ValueError("Día entre 1 y 7")
                exercise = Exercise(
                    name=values[1],
                    sets=values[2],
                    reps=values[3],
                    weight_kg=values[4] or 0,
                    rest_seconds=values[5] or 0,
                    notes=str(values[6] or ""),
                )
                if len(days.get(day, [])) >= 50:
                    raise ValueError("Máximo 50 ejercicios por día")
                days.setdefault(day, []).append(exercise.model_dump())
            except (ValueError, TypeError, ValidationError) as exc:
                errors.append({"row": line, "message": str(exc)[:300]})
        book.close()
        if not count:
            errors.append({"row": 2, "message": "Añade al menos un ejercicio"})
        return {
            "valid": not errors,
            "errors": errors,
            "rows": count,
            "days": [{"day": d, "exercises": values} for d, values in sorted(days.items())],
        }
    except DomainError:
        raise
    except BadZipFile, KeyError, StopIteration, ValueError, OSError:
        raise DomainError("No es un archivo Excel válido", 422) from None
