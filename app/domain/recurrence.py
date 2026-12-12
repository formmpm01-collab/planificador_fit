"""Finite calendar recurrence policy shared by all clients and persisted-data reads."""
from itertools import islice
from dateutil.parser import isoparse
from dateutil.rrule import rrulestr, rruleset

MAX_WORK_DAYS = 20000
FIELDS = frozenset(('FREQ', 'INTERVAL', 'COUNT', 'UNTIL', 'BYDAY', 'BYMONTHDAY',
                    'BYMONTH', 'WKST', 'BYSETPOS', 'BYYEARDAY', 'BYWEEKNO'))


def rule_fields(line):
    pairs = [part.split('=', 1) for part in line.removeprefix('RRULE:').split(';')]
    if any(len(pair) != 2 for pair in pairs):
        raise ValueError('Formato de recurrencia no válido')
    fields = dict(pairs)
    if len(fields) != len(pairs) or not fields.keys() <= FIELDS:
        raise ValueError('Campos de recurrencia no admitidos o repetidos')
    if fields.get('FREQ') not in ('DAILY', 'WEEKLY', 'MONTHLY', 'YEARLY'):
        raise ValueError('Frecuencia mínima diaria')
    if not 1 <= int(fields.get('INTERVAL', '1')) <= 1000:
        raise ValueError('Intervalo de recurrencia entre 1 y 1000')
    if 'COUNT' in fields and not 1 <= int(fields['COUNT']) <= 10000:
        raise ValueError('Recuento de recurrencia entre 1 y 10000')
    return fields


def validate_recurrence(lines, first):
    if len(lines) > 20:
        raise ValueError('Demasiadas reglas de recurrencia')
    for line in lines:
        if len(line) > 1000 or not line.startswith(('RRULE:', 'RDATE:', 'EXDATE:')):
            raise ValueError('Recurrencia no válida')
        if line.startswith('RRULE:'):
            rule_fields(line)
    rrulestr('\n'.join(lines), dtstart=first)


def bounded_recurrence(lines, first, upper, budget):
    """Cap even invisible iterator work (e.g. February 30) with an explicit UNTIL.

    Limit elapsed calendar days across all rules before invoking dateutil. Keep COUNT,
    exclusions and timezone semantics; never rebase DTSTART and change historical rules.
    """
    validate_recurrence(lines, first)
    bounded = rruleset()
    for line in lines:
        if line.startswith('RRULE:'):
            work = max(0, (upper - first).days + 1)
            budget[0] -= work
            if budget[0] < 0:
                raise ValueError('La recurrencia excede el presupuesto de cálculo; acota su inicio')
            fields = rule_fields(line)
            count = int(fields.pop('COUNT')) if 'COUNT' in fields else None
            if 'UNTIL' not in fields:
                fields['UNTIL'] = upper.strftime('%Y%m%dT%H%M%S') + ('Z' if upper.tzinfo else '')
            else:
                original = isoparse(fields['UNTIL'])
                if original > upper:
                    fields['UNTIL'] = upper.strftime('%Y%m%dT%H%M%S') + ('Z' if upper.tzinfo else '')
            text = 'RRULE:' + ';'.join(key + '=' + value for key, value in fields.items())
            rule = rrulestr(text, dtstart=first)
            if count is None:
                bounded.rrule(rule)
            else:
                # Preserve COUNT from the original DTSTART without COUNT+UNTIL,
                # which is deprecated by dateutil and forbidden by RFC 5545.
                for occurrence in islice(rule, count):
                    bounded.rdate(occurrence)
        else:
            add = bounded.exdate if line.startswith('EXDATE:') else bounded.rdate
            for value in line.split(':', 1)[1].split(','):
                add(isoparse(value))
    return bounded
