from contextlib import contextmanager
from io import BytesIO
from zipfile import ZipFile, BadZipFile
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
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
    return _finish_template(book, [
        ("ejercicio", "Nombre del ejercicio. Una fila por ejercicio; repite el día para añadir más."),
        ("series", "Número entero de series (por ejemplo, 3)."),
        ("repeticiones", "Número entero de repeticiones por serie (por ejemplo, 10)."),
        ("carga_kg", "Carga en kilogramos. Usa 0 para ejercicios sin carga."),
        ("descanso_segundos", "Descanso entre series, en segundos."),
        ("notas", "Indicaciones opcionales del ejercicio."),
    ])


def _finish_template(book, columns):
    """Keep the machine-readable data separate from the editable workbook guide."""
    sheet = book.active
    sheet.freeze_panes = "C2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    sheet.sheet_properties.tabColor = "6152E7"
    sheet.row_dimensions[1].height = 30
    for cell in sheet[1]:
        cell.font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
        cell.fill = PatternFill("solid", fgColor="302866")
        cell.alignment = Alignment(vertical="center")
        sheet.column_dimensions[cell.column_letter].width = max(20, len(cell.value) + 4)
    for row in sheet.iter_rows(min_row=2):
        sheet.row_dimensions[row[0].row].height = 28
        for cell in row:
            cell.font = Font(name="Calibri", color="2459A6", size=11)
            cell.fill = PatternFill("solid", fgColor="F2F0FF")
            cell.alignment = Alignment(vertical="center", wrap_text=True)
    for column in ("B", "C" if sheet.title == "Dieta" else "G"):
        sheet.column_dimensions[column].width = 32
    days = DataValidation(type="whole", operator="between", formula1=1, formula2=7)
    days.errorTitle, days.error = "Día incorrecto", "Introduce un número del 1 (lunes) al 7 (domingo)."
    days.showErrorMessage = True
    days.errorStyle = "stop"
    sheet.add_data_validation(days)
    days.add("A2:A501")
    if sheet.title == "Dieta":
        estimated = DataValidation(type="list", formula1='"sí,no"', allow_blank=True)
        estimated.showErrorMessage = True
        estimated.error = "Selecciona sí o no."
        sheet.add_data_validation(estimated)
        estimated.add("I2:I501")
    guide = book.create_sheet("Instrucciones")
    guide.sheet_view.showGridLines = False
    guide.column_dimensions["A"].width = 28
    guide.column_dimensions["B"].width = 96
    rows = [
        ("FitLife", "Cómo preparar tu " + ("dieta" if sheet.title == "Dieta" else "rutina")),
        ("1. Rellena", f"Edita la hoja {sheet.title}. Sustituye las filas de ejemplo por tus datos."),
        ("2. Conserva el formato", "No cambies los encabezados ni añadas columnas. Guarda como .xlsx, sin fórmulas ni macros."),
        ("3. Sube y revisa", "En FitLife, pulsa Subir Excel, elige el lunes de la semana y revisa el archivo antes de guardar."),
        ("Límites", "Hasta 500 filas de datos y 2 MB. Deja sin filas los días de descanso."),
        ("dia", "1 = lunes, 2 = martes, 3 = miércoles, 4 = jueves, 5 = viernes, 6 = sábado, 7 = domingo."),
        *columns,
        ("Datos de ejemplo", "Los ejemplos son ilustrativos. Reemplázalos por tu plan; no son una recomendación personalizada."),
        ("Después de importar", "El plan se guarda como borrador. Puedes revisarlo, editarlo y activarlo desde FitLife."),
    ]
    for row in rows:
        guide.append(row)
    for row in guide:
        guide.row_dimensions[row[0].row].height = 42
        for cell in row:
            cell.font = Font(name="Calibri", size=11, color="252342", bold=cell.column == 1)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.fill = PatternFill("solid", fgColor="F2F0FF" if cell.row % 2 else "FFFFFF")
    for cell in guide[1]:
        cell.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="302866")
    book.active = 0
    out = BytesIO()
    book.save(out)
    book.close()
    return out.getvalue()


@contextmanager
def _workbook(content):
    if len(content) > MAX_BYTES:
        raise DomainError("El archivo supera 2 MB", 413)
    with ZipFile(BytesIO(content)) as archive:
        if sum(entry.file_size for entry in archive.infolist()) > 20 * 1024 * 1024:
            raise DomainError("El archivo descomprimido supera 20 MB", 413)
        if any("vbaproject" in name.lower() for name in archive.namelist()):
            raise DomainError("No se admiten macros", 422)
    book = load_workbook(BytesIO(content), read_only=True, data_only=False, keep_links=False)
    try:
        yield book
    finally:
        book.close()


def _input_rows(sheet, headers, message):
    rows = sheet.iter_rows()
    if [str(cell.value or "").strip().lower() for cell in next(rows)] != headers:
        raise DomainError(message, 422)
    for line, cells in enumerate(rows, 2):
        if line > 501:
            raise DomainError("Máximo 500 filas", 422)
        if not all(cell.value is None for cell in cells):
            yield line, cells


def _literal_values(cells):
    if any(cell.data_type == "f" for cell in cells):
        raise ValueError("No se admiten fórmulas")
    return [cell.value for cell in cells]


def _day(value):
    day = int(value)
    if not 1 <= day <= 7 or float(value) != day:
        raise ValueError("Día entre 1 y 7")
    return day


def _routine_row(cells, days):
    values = _literal_values(cells)
    day = _day(values[0])
    exercise = Exercise(name=values[1], sets=values[2], reps=values[3],
                        weight_kg=values[4] or 0, rest_seconds=values[5] or 0,
                        notes=str(values[6] or ""))
    if len(days.get(day, [])) >= 50:
        raise ValueError("Máximo 50 ejercicios por día")
    days.setdefault(day, []).append(exercise.model_dump())


def _routine_preview(sheet):
    days, errors, count = {}, [], 0
    for line, cells in _input_rows(sheet, HEADERS, "Usa las columnas de la plantilla oficial"):
        count += 1
        try:
            _routine_row(cells, days)
        except (ValueError, TypeError, ValidationError) as exc:
            errors.append({"row": line, "message": str(exc)[:300]})
    if not count:
        errors.append({"row": 2, "message": "Añade al menos un ejercicio"})
    return {"valid": not errors, "errors": errors, "rows": count,
            "days": [{"day": d, "exercises": values} for d, values in sorted(days.items())]}


def preview(content):
    try:
        with _workbook(content) as book:
            from app.services.training_excel import DAY_SHEET, training_log_preview
            if any(DAY_SHEET.fullmatch(name.strip()) for name in book.sheetnames):
                return training_log_preview(book)
            return _routine_preview(book["Rutina"] if "Rutina" in book.sheetnames else book.active)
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
    return _finish_template(book, [
        ("comida", "Nombre de la comida, por ejemplo Desayuno. Repite día y comida para agrupar sus alimentos."),
        ("alimento", "Nombre del alimento. Una fila por ingrediente."),
        ("cantidad_g", "Cantidad que vas a comer, en gramos."),
        ("calorias_100g", "Kilocalorías por 100 g del alimento, según su etiqueta nutricional."),
        ("proteinas_100g", "Gramos de proteínas por 100 g del alimento."),
        ("carbohidratos_100g", "Gramos de carbohidratos por 100 g del alimento."),
        ("grasas_100g", "Gramos de grasas por 100 g del alimento."),
        ("estimado", "sí si los valores son aproximados; no si proceden de la etiqueta. FitLife calcula los totales según cantidad_g."),
    ])


def _diet_row(cells, grouped):
    values = _literal_values(cells)
    day = _day(values[0])
    meal = str(values[1] or "").strip()
    if not 1 <= len(meal) <= 160:
        raise ValueError("Indica una comida de hasta 160 caracteres")
    estimated = str(values[8] or "no").strip().lower()
    if estimated not in {"si", "sí", "no", "true", "false", "1", "0"}:
        raise ValueError("Estimado debe ser sí o no")
    ingredient = Ingredient(name=values[2], grams=values[3], calories=values[4],
                            protein=values[5], carbs=values[6], fat=values[7],
                            estimated=estimated in {"si", "sí", "true", "1"})
    meals = grouped.setdefault(day, {})
    if meal not in meals and len(meals) >= 10:
        raise ValueError("Máximo 10 comidas por día")
    items = meals.setdefault(meal, [])
    if len(items) >= 50:
        raise ValueError("Máximo 50 alimentos por comida")
    items.append(ingredient.model_dump())


def _diet_preview(sheet):
    grouped, errors, count = {}, [], 0
    for line, cells in _input_rows(sheet, DIET_HEADERS, "Usa las columnas de la plantilla oficial de dietas"):
        count += 1
        try:
            _diet_row(cells, grouped)
        except (ValueError, TypeError, ValidationError) as exc:
            errors.append({"row": line, "message": str(exc)[:300]})
    if not count:
        errors.append({"row": 2, "message": "Añade al menos un alimento"})
    days = [{"day": day, "meals": [{"title": name, "items": items} for name, items in meals.items()]}
            for day, meals in sorted(grouped.items())]
    if not errors:
        DietIn.model_validate({"title": "Vista previa", "week_start": "2026-01-05", "days": days})
    return {"valid": not errors, "errors": errors, "rows": count, "days": days}


def diet_preview(content):
    try:
        with _workbook(content) as book:
            return _diet_preview(book["Dieta"] if "Dieta" in book.sheetnames else book.active)
    except DomainError:
        raise
    except BadZipFile, KeyError, StopIteration, ValueError, OSError, ValidationError:
        raise DomainError("No es un archivo Excel válido", 422) from None
