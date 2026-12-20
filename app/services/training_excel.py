"""Read literal training inputs only; never evaluate workbook formulas or VBA."""

from dataclasses import dataclass
import hashlib
import json
import re
from datetime import date, datetime, time
from io import BytesIO
from zoneinfo import ZoneInfo

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database.models import PersonalOperation
from app.domain.errors import DomainError
from app.schemas.resources import Exercise, ExerciseSet
from app.services.resources import ResourceService

DAY_SHEET = re.compile(r"d[ií]a\s+([1-7])(?:\s*[-·].*)?", re.IGNORECASE)
SESSION = re.compile(r"sesi[oó]n\s+(\d+)", re.IGNORECASE)
SET_COLUMN = re.compile(r"s(\d+)\s*(kg|reps)", re.IGNORECASE)


def _number(cell):
    if cell.data_type == "f":
        raise ValueError("No se admiten fórmulas en pesos o repeticiones")
    if cell.value is None or str(cell.value).strip() == "":
        return None
    if isinstance(cell.value, bool):
        raise ValueError("Introduce un número en pesos y repeticiones")
    return float(str(cell.value).strip().replace(",", "."))


def _session_date(cells):
    values = [c for c in cells[3:] if c.value is not None]
    if not values:
        return None
    if str(values[0].value).strip().lower() == "fecha":
        values = values[1:]
    if not values:
        return None
    cell = values[0]
    if cell.data_type == "f":
        raise ValueError("La fecha debe ser un valor, no una fórmula")
    value = cell.value
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(value).strip(), pattern).date().isoformat()
        except ValueError:
            pass
    raise ValueError("Fecha no válida: usa una fecha de Excel o dd/mm/aaaa")


def _series_columns(cells):
    columns = {}
    for index, cell in enumerate(cells):
        header = SET_COLUMN.fullmatch(str(cell.value or "").strip())
        if header:
            columns.setdefault(int(header[1]), {})[header[2].lower()] = index
    if not columns or sorted(columns) != list(range(1, len(columns) + 1)) or len(columns) > 20:
        raise ValueError("Usa pares S1 kg / S1 reps, S2 kg / S2 reps (hasta 20 series)")
    if any(set(pair) != {"kg", "reps"} for pair in columns.values()):
        raise ValueError("Cada serie necesita una columna kg y otra reps")
    return [columns[n] for n in sorted(columns)]


def _planned_exercise(first, cells, details):
    muscle, target = str(cells[1].value or ""), str(cells[2].value or "")
    prescription = re.fullmatch(r"\s*(\d+)\s*[×xX]\s*(\d+)(?:\s*[-–]\s*(\d+))?\s*", target)
    if target and not prescription:
        raise ValueError("Objetivo no válido: usa, por ejemplo, 3 × 6-10")
    if prescription and prescription[3] and int(prescription[3]) < int(prescription[2]):
        raise ValueError("El rango de repeticiones está invertido")
    return Exercise(name=first, muscle=muscle, target=target,
                    sets=int(prescription[1]) if prescription else max(1, len(details)),
                    reps=int(prescription[2]) if prescription else 0)


class _SheetPreview:
    """Parsing state for one sheet, kept separate from workbook and database orchestration."""
    def __init__(self, sheet, day, count, output):
        self.sheet, self.day, self.count = sheet, day, count
        self.errors, self.warnings, self.sessions = output
        self.plans, self.seen_sessions, self.seen_exercises = {}, set(), set()
        self.current, self.pairs = None, []

    def read(self):
        for line, cells in enumerate(self.sheet.iter_rows(max_col=48), 1):
            if line > 10000:
                raise DomainError("El área del libro es demasiado grande; elimina las filas vacías sobrantes", 422)
            first = str(cells[0].value or "").strip()
            if not first:
                continue
            if line > 501:
                raise DomainError("Máximo 500 filas con datos por hoja de entrenamiento", 422)
            try:
                self._row(first, cells, line)
            except (ValueError, TypeError, ValidationError) as exc:
                self.errors.append({"sheet": self.sheet.title, "row": line, "message": str(exc)[:300]})
        if len(self.plans) > 50:
            self.errors.append({"sheet": self.sheet.title, "row": 1, "message": "Máximo 50 ejercicios distintos por día"})

    def _row(self, first, cells, line):
        session = SESSION.fullmatch(first)
        if session:
            self._session(int(session[1]), cells)
        elif first.lower() == "ejercicio":
            self.pairs = _series_columns(cells)
        elif not (first.upper().startswith("VOLUMEN") or not self.current or not self.pairs):
            self._exercise(first, cells, line)

    def _session(self, number, cells):
        if not 1 <= number <= 100 or number in self.seen_sessions:
            raise ValueError("Número de sesión inválido o repetido")
        self.seen_sessions.add(number)
        self.seen_exercises = set()
        self.current = {"sheet": self.sheet.title, "session": number, "day": self.day,
                        "date": _session_date(cells), "exercises": []}
        self.sessions.append(self.current)
        self.pairs = []

    def _exercise(self, first, cells, line):
        self.count += 1
        if self.count > 500:
            raise DomainError("Máximo 500 filas de ejercicios entre todas las hojas", 422)
        if any(cell.data_type == "f" for cell in cells[:3]):
            raise ValueError("Nombre, músculo y objetivo deben ser valores, no fórmulas")
        if first in self.seen_exercises:
            raise ValueError("Ejercicio repetido en la misma sesión")
        self.seen_exercises.add(first)
        details = [ExerciseSet(weight_kg=_number(cells[p['kg']]), reps=_number(cells[p['reps']])) for p in self.pairs]
        while details and details[-1].weight_kg is None and details[-1].reps is None:
            details.pop()
        planned = _planned_exercise(first, cells, details)
        self.plans.setdefault(first, planned.model_dump())
        if details:
            actual = planned.model_copy(update={"sets": len(details), "set_details": details})
            self.current['exercises'].append(actual.model_dump())
            if len(self.current['exercises']) > 100:
                raise ValueError("Máximo 100 ejercicios por sesión")
            self._warn_pending(details, line)

    def _warn_pending(self, details, line):
        for index, entry in enumerate(details, 1):
            if entry.reps is None or entry.weight_kg is None:
                self.warnings.append({"sheet": self.sheet.title, "row": line,
                    "message": f"Serie {index} incompleta: se conserva y no suma volumen hasta completarla"})


def training_log_preview(book):
    days, sessions, errors, warnings, count = {}, [], [], [], 0
    for sheet in book:
        match = DAY_SHEET.fullmatch(sheet.title.strip())
        if not match:
            continue
        day = int(match[1])
        if day in days:
            errors.append({"sheet": sheet.title, "row": 1, "message": "Hay dos hojas con el mismo día"})
            continue
        parser = _SheetPreview(sheet, day, count, (errors, warnings, sessions))
        days[day] = parser.plans
        parser.read()
        count = parser.count
    if not days or not count:
        errors.append({"row": 1, "message": "No se han encontrado hojas Día 1…Día 7 con sesiones y ejercicios"})
    return {"format": "workout_log", "valid": not errors, "errors": errors, "warnings": warnings,
            "rows": count, "sessions": [session for session in sessions if session['exercises']],
            "days": [{"day": day, "exercises": list(exercises.values())}
                     for day, exercises in sorted(days.items()) if exercises]}


def _day_mapping(parsed, supplied_json):
    mapping = {day['day']: day['day'] for day in parsed['days']}
    if supplied_json:
        try:
            supplied = json.loads(supplied_json)
            mapping = {int(k): int(v) for k, v in supplied.items()}
            if set(mapping) != {day['day'] for day in parsed['days']} or len(set(mapping.values())) != len(mapping):
                raise ValueError()
            if any(v < 1 or v > 7 for v in mapping.values()):
                raise ValueError()
        except (ValueError, TypeError, AttributeError):
            raise DomainError("Asigna un día de la semana distinto a cada hoja", 422) from None
    return mapping


def _import_sessions(db, actor, sessions, title, routine_id):
    identifiers = []
    for session in sessions:
        occurred = datetime.combine(date.fromisoformat(session['date']), time.min,
                                    tzinfo=ZoneInfo(actor.timezone)) if session['date'] else None
        workout = ResourceService(db, actor, 'workouts').create({
            'title': f"{title} · {session['sheet']} · Sesión {session['session']}"[:160],
            'occurred_at': occurred, 'duration_minutes': None, 'routine_id': routine_id,
            'exercises': session['exercises'],
            'notes': f"Importado de {session['sheet']}, sesión {session['session']}. "
                     + ("Fecha del Excel; hora no indicada (00:00 local)." if occurred else "Sin fecha en el Excel."),
        }, commit=False)
        identifiers.append(workout['id'])
    return identifiers


@dataclass(frozen=True)
class TrainingImport:
    title: str
    week_start: date
    key: str
    day_mapping: str | None = None


def import_training_log(db, actor, content, options: TrainingImport, parsed):
    title, week_start = options.title, options.week_start
    key, day_mapping = options.key, options.day_mapping
    if not parsed['valid']:
        raise DomainError("Corrige los errores antes de importar", 422, details=parsed['errors'])
    if week_start.weekday():
        raise DomainError("Selecciona el lunes de la semana", 422)
    mapping = _day_mapping(parsed, day_mapping)
    fingerprint = hashlib.sha256(content + json.dumps([title, week_start.isoformat(), mapping], sort_keys=True).encode()).hexdigest()
    operation_key = 'training-import:' + key

    def previous():
        old = db.scalar(select(PersonalOperation).where(PersonalOperation.owner_id == actor.id,
                                                       PersonalOperation.key == operation_key))
        if old and old.fingerprint != fingerprint:
            raise DomainError("Esta clave ya se utilizó con otra importación", 409, "idempotency_conflict")
        return old.result if old else None

    if result := previous():
        return result
    try:
        routine = ResourceService(db, actor, 'routine').create({
            'title': title, 'week_start': week_start,
            'days': [{**d, 'day': mapping[d['day']]} for d in parsed['days']],
        }, commit=False)
        identifiers = _import_sessions(db, actor, parsed['sessions'], title, routine['id'])
        result = {'routine_id': routine['id'], 'workout_ids': identifiers, 'sessions_created': len(identifiers)}
        db.add(PersonalOperation(owner_id=actor.id, key=operation_key, fingerprint=fingerprint, result=result))
        db.commit()
        return result
    except IntegrityError:
        db.rollback()
        if result := previous():
            return result
        raise
    except Exception:
        db.rollback()
        raise


def training_template():
    book = Workbook()
    sheet = book.active
    sheet.title = 'Día 1 - Entrenamiento'
    sheet.append(['Registro por series'])
    for session in (1, 2):
        sheet.append([f'SESIÓN {session}', None, None, 'Fecha'])
        sheet.append(['Ejercicio', 'Músculo', 'Objetivo', 'S1 kg', 'S1 reps', 'S2 kg', 'S2 reps', 'S3 kg', 'S3 reps', 'S4 kg', 'S4 reps'])
        sheet.append(['Ejercicio de ejemplo', 'Grupo muscular', '3 × 8-12', *([20, 12, 20, 10, 22.5, 8] if session == 1 else [])])
        sheet.append([])
    sheet.freeze_panes = 'D4'
    for column in 'ABCDEFGHIJK':
        sheet.column_dimensions[column].width = 18 if column not in 'ABC' else 28
    for row in sheet:
        if row[0].value and (str(row[0].value).startswith('SESIÓN') or row[0].value == 'Ejercicio'):
            for cell in row:
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill('solid', fgColor='302866')
    guide = book.create_sheet('Instrucciones')
    guide.column_dimensions['A'].width = 110
    for text in [
        'Registro de entrenamientos por series',
        'Sustituye los ejemplos. Una fila por ejercicio; cada pareja S1 kg / S1 reps representa una serie.',
        'Duplica bloques SESIÓN 1, SESIÓN 2… y hojas Día 1 - Nombre, Día 2 - Nombre… hasta Día 7.',
        'Objetivo admite, por ejemplo, 3 × 8-12. Conserva Músculo y los encabezados.',
        'Opcional: escribe una fecha de Excel en E, junto a Fecha. Déjala vacía si no la conoces.',
        'Las sesiones sin pesos ni repeticiones no se importan como entrenamientos realizados.',
        'Las series incompletas se conservan; no suman volumen hasta tener peso y repeticiones.',
        'No uses fórmulas en datos. Los resúmenes calculados externos se ignoran; no se admiten macros VBA.',
        'Límites: 2 MB, 500 filas de ejercicios, 500 filas por hoja y 20 series por ejercicio en Excel.',
    ]:
        guide.append([text])
    book.active = 0
    output = BytesIO()
    book.save(output)
    book.close()
    return output.getvalue()
