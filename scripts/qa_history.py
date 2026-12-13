"""Fictional two-month acceptance data, using authenticated HTTP endpoints."""
from copy import deepcopy
from datetime import datetime, time, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from dateutil.relativedelta import relativedelta

from scripts.sample_scenarios import call

ZONE = ZoneInfo('Europe/Madrid')


def ingredients(name, grams, calories, protein, carbs, fat):
    return {'name': name, 'grams': grams, 'calories': calories, 'protein': protein,
            'carbs': carbs, 'fat': fat, 'estimated': True}


def seed_history(client, end):
    """Populate an empty fictional account. End is exclusive; no direct DB writes."""
    start = end - relativedelta(months=2)
    monday = start - timedelta(days=start.weekday())
    meals = [
        {'title': 'Avena con yogur', 'items': [ingredients('Avena', 60, 370, 13, 60, 7),
                                              ingredients('Yogur natural', 200, 62, 4, 5, 3)]},
        {'title': 'Arroz con pollo', 'items': [ingredients('Arroz cocido', 200, 130, 3, 28, 1),
                                              ingredients('Pollo', 150, 165, 31, 0, 4)]},
        {'title': 'Salmón con patata', 'items': [ingredients('Salmón', 140, 208, 20, 0, 13),
                                                ingredients('Patata cocida', 250, 80, 2, 17, 0)]},
    ]
    routines = {}
    cursor = start
    sessions = 0
    volume = 0
    while cursor < end:
        week = (cursor - monday).days // 7
        if week not in routines:
            week_start = monday + timedelta(weeks=week)
            exercises = [{'name': name, 'sets': 3, 'reps': 10, 'weight_kg': weight + week * 2,
                          'rest_seconds': 75} for name, weight in
                         [('Sentadilla goblet', 30), ('Press de banca', 40), ('Remo con mancuerna', 25)]]
            exercises.append({'name': 'Plancha', 'sets': 3, 'rest_seconds': 45})
            routines[week] = call(client, 'POST', '/routine', 201, json={
                'title': f'Fuerza · semana {week + 1}', 'week_start': week_start.isoformat(),
                'days': [{'day': day, 'exercises': exercises} for day in (2, 4, 6)],
                'active': True, 'notes': 'Datos ficticios para pruebas funcionales.'})
            call(client, 'POST', '/diet', 201, json={
                'title': f'Plan semanal · semana {week + 1}', 'week_start': week_start.isoformat(),
                'days': [{'day': day, 'meals': meals} for day in range(1, 8)], 'active': True,
                'notes': 'Ejemplo ficticio; cantidades para probar cálculos, sin finalidad clínica.'})
            call(client, 'POST', '/progress', 201, json={
                'date': cursor.isoformat(), 'weight_kg': round(80 - week * .15, 2),
                'waist_cm': round(85 - week * .2, 2)})
        if cursor.isoweekday() in (2, 4, 6):
            url = '/training-sessions/' + str(uuid4())
            draft = call(client, 'POST', url, json={
                'routine_id': routines[week]['id'], 'day': cursor.isoweekday()})
            body = draft['data']
            body.update(occurred_at=datetime.combine(cursor, time(18, 30), ZONE).isoformat(),
                        duration_minutes=55, effort=7, notes='Actividad ficticia de aceptación.')
            for exercise in body['exercises'][:3]:
                exercise['set_details'] = [{'reps': rep, 'weight_kg': exercise['weight_kg'],
                                            'duration_seconds': None} for rep in (8, 9, 10)]
            body['exercises'][-1]['set_details'] = [
                {'reps': None, 'weight_kg': None, 'duration_seconds': 35 + 2 * week}
                for _ in range(3)]
            saved = call(client, 'PUT', url, headers={'If-Match': str(draft['version'])}, json=body)
            headers = {'If-Match': str(saved['version'])}
            workout = call(client, 'POST', url + '/finish', headers=headers)
            assert call(client, 'POST', url + '/finish', headers=headers)['id'] == workout['id']
            volume += workout['volume_kg']
            sessions += 1
        call(client, 'POST', '/nutrition/goals', 201, json={
            'date': cursor.isoformat(), 'calories': 2300, 'protein': 150, 'carbs': 270, 'fat': 70})
        for hour, meal in zip((8, 14, 21), meals, strict=True):
            body = deepcopy(meal)
            body.update(occurred_at=datetime.combine(cursor, time(hour), ZONE).isoformat(), estimated=True)
            headers = {'Idempotency-Key': str(uuid4())}
            recorded = call(client, 'POST', '/diary/meals', json=body, headers=headers)
            if cursor == start:
                assert call(client, 'POST', '/diary/meals', json=body, headers=headers)['id'] == recorded['id']
        cursor += timedelta(days=1)
    return {'start': start.isoformat(), 'end_exclusive': end.isoformat(), 'days': (end-start).days,
            'workouts': sessions, 'volume_kg': volume, 'meals': (end-start).days * 3,
            'routines': len(routines), 'diets': len(routines), 'timezone': str(ZONE)}
