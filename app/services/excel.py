from io import BytesIO
from zipfile import ZipFile, BadZipFile
from openpyxl import load_workbook, Workbook
from pydantic import ValidationError
from app.schemas.resources import Exercise, Ingredient, DietIn
from app.domain.errors import DomainError

HEADERS = ["dia", "ejercicio", "series", "repeticiones", "carga_kg", "descanso_segundos", "notas"]
MAX_BYTES = 2 * 1024 * 1024
DIET_HEADERS = [
    "dia", "comida", "alimento", "cantidad_g", "calorias_100g",
    "proteinas_100g", "carbohidratos_100g", "grasas_100g", "estimado",
]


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


def diet_template():
    book = Workbook()
    sheet = book.active
    sheet.title = "Dieta"
    sheet.append(DIET_HEADERS)
    sheet.append([1, "Desayuno", "Avena", 150, 390, 17, 66, 7, "no"])
    sheet.append([1, "Desayuno", "Yogur natural", 125, 60, 4, 5, 3, "no"])
    sheet.freeze_panes = "A2"
    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = 24
    out = BytesIO()
    book.save(out)
    return out.getvalue()


def diet_preview(content):
    if len(content) > MAX_BYTES:
        raise DomainError("El archivo supera 2 MB", 413)
    try:
        with ZipFile(BytesIO(content)) as archive:
            if sum(entry.file_size for entry in archive.infolist()) > 20 * 1024 * 1024:
                raise DomainError("El archivo descomprimido supera 20 MB", 413)
            if any("vbaproject" in name.lower() for name in archive.namelist()):
                raise DomainError("No se admiten macros", 422)
        book = load_workbook(BytesIO(content), read_only=True, data_only=False, keep_links=False)
        try:
            rows = book.active.iter_rows()
            headers = [str(cell.value or "").strip().lower() for cell in next(rows)]
            if headers != DIET_HEADERS:
                raise DomainError("Usa las columnas de la plantilla oficial de dietas", 422)
            grouped, errors, count = {}, [], 0
            for line, cells in enumerate(rows, 2):
                if line > 501:
                    raise DomainError("Máximo 500 filas", 422)
                if all(cell.value is None for cell in cells):
                    continue
                count += 1
                if any(cell.data_type == "f" for cell in cells):
                    errors.append({"row": line, "message": "No se admiten fórmulas"})
                    continue
                try:
                    values = [cell.value for cell in cells]
                    day = int(values[0])
                    if not 1 <= day <= 7 or float(values[0]) != day:
                        raise ValueError("Día entre 1 y 7")
                    meal = str(values[1] or "").strip()
                    if not 1 <= len(meal) <= 160:
                        raise ValueError("Indica una comida de hasta 160 caracteres")
                    estimated = str(values[8] or "no").strip().lower()
                    if estimated not in {"si", "sí", "no", "true", "false", "1", "0"}:
                        raise ValueError("Estimado debe ser sí o no")
                    ingredient = Ingredient(
                        name=values[2], grams=values[3], calories=values[4],
                        protein=values[5], carbs=values[6], fat=values[7],
                        estimated=estimated in {"si", "sí", "true", "1"},
                    )
                    meals = grouped.setdefault(day, {})
                    if meal not in meals and len(meals) >= 10:
                        raise ValueError("Máximo 10 comidas por día")
                    items = meals.setdefault(meal, [])
                    if len(items) >= 50:
                        raise ValueError("Máximo 50 alimentos por comida")
                    items.append(ingredient.model_dump())
                except (ValueError, TypeError, ValidationError) as exc:
                    errors.append({"row": line, "message": str(exc)[:300]})
            if not count:
                errors.append({"row": 2, "message": "Añade al menos un alimento"})
            days = [
                {"day": day, "meals": [{"title": name, "items": items} for name, items in meals.items()]}
                for day, meals in sorted(grouped.items())
            ]
            if not errors:
                DietIn.model_validate({"title": "Vista previa", "week_start": "2026-01-05", "days": days})
            return {"valid": not errors, "errors": errors, "rows": count, "days": days}
        finally:
            book.close()
    except DomainError:
        raise
    except BadZipFile, KeyError, StopIteration, ValueError, OSError, ValidationError:
        raise DomainError("No es un archivo Excel válido", 422) from None
