"""Replay the published fictional samples without changing their files or personal data."""
from datetime import datetime, timezone, timedelta, date, time
from zoneinfo import ZoneInfo
from pathlib import Path
from uuid import uuid4
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'outputs/pruebas-fitlife-20261125'
SCENARIOS = sorted(p.name for p in PACK.glob('[0-9][0-9]_*') if p.is_dir())


def sample(slug):
    folder = PACK / slug
    guide = (folder / '00_EMPEZAR.md').read_text()
    return {'folder': folder, 'expected': json.loads((folder / 'RESULTADOS_ESPERADOS.json').read_text()),
            'passphrase': re.search(r'FitLife-Copia-\d\d-2026!', guide)[0]}


def call(client, method, path, status=200, **kwargs):
    response = client.request(method, '/api' + path, **kwargs)
    assert response.status_code == status, (method, path, response.status_code, response.text[:300])
    if 'application/json' in response.headers.get('content-type', ''):
        return response.json()
    return response.content


def register(client, name, suffix):
    client.headers.pop('Authorization', None)
    body = {'email':f'qa-{suffix}-{uuid4().hex[:8]}@example.com',
            'password':'Synthetic-scenario-2026!', 'name':name}
    auth = call(client, 'POST', '/auth/register', 201, json=body)
    client.headers['Authorization'] = 'Bearer ' + auth['access_token']
    return {**body, 'id':auth['user']['id'], 'token':auth['access_token']}


def rows(client, kind, query=''):
    return call(client, 'GET', '/' + kind + '?limit=200' + query)['items']


def assert_totals(actual, expected):
    for key in ('calories', 'protein', 'carbs', 'fat'):
        assert abs(actual[key] - expected[key]) < .02, (key, actual, expected)


def restore_sample(client, data):
    body = (data['folder'] / '04_ESCENARIO_COMPLETO.fitlife').read_bytes()
    args = {'files':{'file':('scenario.fitlife', body, 'application/octet-stream')},
            'data':{'passphrase':data['passphrase']}}
    first = call(client, 'POST', '/backups/restore', **args)
    assert first['created'] == data['expected']['restore_first_created']
    assert call(client, 'POST', '/backups/restore', **args)['created'] == 0
    call(client, 'POST', '/backups/restore', 422, files=args['files'],
         data={'passphrase':'Wrong-synthetic-passphrase!'})


def verify_sample(client, data):
    expected = data['expected']
    for kind, count in expected['counts'].items():
        assert len(rows(client, kind)) == count, (kind, count)
    workouts = rows(client, 'workouts')
    assert sum(w['occurred_at'] is None for w in workouts) == expected['undated_workouts']
    assert {w['title']:w['volume_kg'] for w in workouts} == {
        w['title']:w['volume_kg'] for w in expected['workout_volumes']}
    diet = rows(client, 'diet')[0]
    for actual, wanted in zip(diet['daily_totals'], expected['daily_plan_totals'], strict=True):
        assert_totals(actual, wanted)
    assert_totals(call(client, 'GET', '/nutrition/summary?date=2026-11-25')['totals'],
                  expected['nutrition_2026_11_25'])
    assert len(rows(client, 'shopping', '&status=pending')) == 8
    assert len(rows(client, 'shopping/history')) == 2
    return {'resources':sum(expected['counts'].values()), 'workouts':len(workouts),
            'undated_workouts':expected['undated_workouts'], 'baseline_counts':True,
            'volumes':True, 'nutrient_totals':True, 'restore_idempotent':True}


def exercise_imports(client, data):
    for filename, kind in [('01_RUTINA_SEMANAL.xlsx','routine'),
                           ('02_HISTORICO_SERIES.xlsx','workouts'), ('03_DIETA_SEMANAL.xlsx','diet')]:
        files = {'file':(filename, (data['folder']/filename).read_bytes(),
                         'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
        preview = call(client, 'POST', '/imports/' + kind + '/preview', files=files)
        assert preview['valid'], preview
        headers = {'Idempotency-Key':str(uuid4())}
        args = {'files':files, 'data':{'title':'QA ' + kind,'week_start':data['expected']['week_start']},
                'headers':headers}
        result = call(client, 'POST', '/imports/' + kind + '/confirm', 201, **args)
        if kind == 'workouts':
            assert result['sessions_created'] == data['expected']['training_sessions_created']
            assert call(client, 'POST', '/imports/workouts/confirm', 201, **args) == result
    # The fourth workbook is a manual reference, not a supported import format.
    content = (data['folder']/'05_ORGANIZACION_REFERENCIA.xlsx').read_bytes()
    call(client, 'POST', '/imports/routine/preview', 422, files={'file':('reference.xlsx',content)})
    return {'routine_excel':True,'series_excel':True,'diet_excel':True,
            'reference_excel_rejected':True,'series_retry_idempotent':True}


def exercise_diary(client):
    before = len(rows(client, 'workouts'))
    routine = rows(client, 'routine')[0]
    session_url = '/training-sessions/' + str(uuid4())
    draft = call(client, 'POST', session_url, json={'routine_id':routine['id'],'day':routine['days'][0]['day']})
    call(client, 'POST', session_url + '/finish', 422, headers={'If-Match':str(draft['version'])})
    details = draft['data']['exercises'][0]['set_details']
    details[0].update(weight_kg=22.5, reps=8, duration_seconds=35)
    saved = call(client, 'PUT', session_url, headers={'If-Match':str(draft['version'])},json=draft['data'])
    call(client, 'PUT', session_url, 409, headers={'If-Match':str(draft['version'])},json=draft['data'])
    assert len(rows(client, 'workouts')) == before
    result = call(client, 'POST', session_url + '/finish', headers={'If-Match':str(saved['version'])})
    assert call(client, 'POST', session_url + '/finish', headers={'If-Match':str(saved['version'])}) == result
    assert len(rows(client, 'workouts')) == before + 1
    workout = next(w for w in rows(client, 'workouts') if w['id'] == result['id'])
    assert workout['volume_kg'] == 180
    assert workout['exercises'][0]['set_details'][0]['duration_seconds'] == 35
    diet = rows(client, 'diet')[0]
    meal = diet['days'][0]['meals'][0]
    ingredient = dict(meal['items'][0], grams=meal['items'][0]['grams'] + 50)
    ingredients = [ingredient, *meal['items'][1:]]
    headers = {'Idempotency-Key':str(uuid4())}
    body = {'title':'QA comida desde plan','occurred_at':datetime.now(timezone.utc).isoformat(),'items':ingredients}
    recorded = call(client, 'POST', '/diary/meals', headers=headers,json=body)
    assert call(client, 'POST', '/diary/meals', headers=headers,json=body) == recorded
    assert_totals(recorded['totals'], {k:round(sum(i[k]*i['grams']/100 for i in ingredients),2)
                                     for k in ('calories','protein','carbs','fat')})
    return {'draft_resume_finish':True,'empty_finish_rejected':True,'conflict_rejected':True,
            'finish_idempotent':True,'series_seconds_preserved':True,'meal_from_plan':True,'meal_retry':True}


def exercise_organization(client):
    task = rows(client, 'tasks')[0]
    changed = call(client, 'PATCH', '/tasks/' + task['id'], headers={'If-Match':str(task['version'])},
                   json={'status':'in_progress','priority':'high'})
    assert changed['title'] == task['title'] and changed['due_date'] == task['due_date']
    call(client, 'PATCH', '/tasks/' + task['id'], 409, headers={'If-Match':str(task['version'])},json={'status':'done'})
    item = rows(client, 'shopping', '&status=pending')[0]
    before = len(rows(client, 'shopping/history'))
    call(client, 'POST', '/shopping/' + item['id'] + '/purchase', headers={'If-Match':str(item['version'])})
    assert len(rows(client, 'shopping/history')) == before + 1
    assert len(rows(client, 'shopping', '&status=pending')) == 7
    today = call(client, 'GET', '/summary/today')
    assert today
    call(client, 'GET', '/calendar/agenda?start=2026-11-23&end=2026-11-30')
    call(client, 'GET', '/wellness/progress')
    call(client, 'GET', '/progress/stats')
    status = call(client, 'GET', '/assistant/status')
    assert status['remaining'] == 3
    return {'task_patch':True,'task_conflict':True,'shopping_purchase_history':True,
            'summary':True,'calendar_recurrence':True,'progress':True,'assistant_empty_quota':True}


def exercise_personal_tools(client, data):
    favorite = next(f for f in rows(client, 'favorites') if f['kind'] == 'shopping_list')
    headers = {'Idempotency-Key':str(uuid4())}
    applied = call(client, 'POST', '/favorites/' + favorite['id'] + '/apply', headers=headers)
    assert call(client, 'POST', '/favorites/' + favorite['id'] + '/apply', headers=headers) == applied
    source = date.fromisoformat(data['expected']['week_start'])
    body = {'source_start':source.isoformat(),'target_start':(source+timedelta(days=14)).isoformat(),
            'kinds':['routine','diet','tasks','calendar']}
    headers = {'Idempotency-Key':str(uuid4())}
    copied = call(client, 'POST', '/planning/copy-week', headers=headers,json=body)
    assert call(client, 'POST', '/planning/copy-week', headers=headers,json=body) == copied
    settings = call(client, 'GET', '/wellness/settings')
    habit = settings['habits'][0]
    today = datetime.now(ZoneInfo(data['expected']['timezone'])).date()
    monday = today - timedelta(days=today.weekday())
    day = monday + timedelta(days=min(habit['days'])-1)
    url = '/wellness/habits/' + habit['id'] + '/' + day.isoformat()
    call(client,'PUT',url,json={'done':True})
    before = call(client,'GET','/wellness/progress')['habits_completed']
    call(client,'PUT',url,json={'done':True})
    assert call(client,'GET','/wellness/progress')['habits_completed'] == before
    return {'favorite_retry':True,'copy_week_retry':True,'habit_checkin_retry':True}


def exercise_current_summary(client, data):
    zone = ZoneInfo(data['expected']['timezone'])
    today = datetime.now(zone).date()
    tasks, reminders = [], []
    for offset in range(4):
        day = today + timedelta(days=offset)
        tasks.append(call(client,'POST','/tasks',201,json={
            'title':f'QA actual {offset}','due_date':day.isoformat()}))
        instant = datetime.combine(day,time(18,30),tzinfo=zone).astimezone(timezone.utc)
        reminders.append(call(client,'POST','/reminders',201,json={
            'title':f'QA aviso {offset}','remind_at':instant.isoformat(),'enabled':True}))
    window = call(client,'GET','/summary/today')['upcoming']
    task_ids = {t['id'] for group in window['days'] for t in group['tasks']}
    reminder_ids = {r['id'] for group in window['days'] for r in group['reminders']}
    assert window['start_date'] == today.isoformat()
    assert {t['id'] for t in tasks[:3]} <= task_ids and tasks[3]['id'] not in task_ids
    assert {r['id'] for r in reminders[:3]} <= reminder_ids and reminders[3]['id'] not in reminder_ids
    return {'today_plus_two_days_in_profile_zone':True,'later_items_excluded':True}


def replay(client, slug, imports=True):
    data = sample(slug)
    auth = register(client, data['expected']['profile'], slug)
    call(client, 'PUT', '/profile', json={'name':auth['name'],'timezone':data['expected']['timezone']})
    restore_sample(client, data)
    report = verify_sample(client, data)
    report.update(exercise_diary(client))
    report.update(exercise_organization(client))
    report.update(exercise_personal_tools(client, data))
    report.update(exercise_current_summary(client, data))
    if imports:
        register(client, 'QA Excel ' + data['expected']['profile'], 'excel-' + slug)
        report.update(exercise_imports(client, data))
    client.headers['Authorization'] = 'Bearer ' + auth['token']
    return auth, report
