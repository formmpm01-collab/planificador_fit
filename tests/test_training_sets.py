from datetime import datetime
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest
from openpyxl import Workbook
from openpyxl.styles import PatternFill


def session_workbook(bad_input=False, macros=False):
    book = Workbook()
    sheet = book.active
    sheet.title = "Día 1 - Empuje"
    sheet.append(["Entrenamiento personal"])
    sheet.append([])
    sheet.append(["SESIÓN 1", None, None, "Fecha", datetime(2026, 10, 20)])
    headers = ["Ejercicio", "Músculo", "Objetivo", "S1 kg", "S1 reps", "S2 kg", "S2 reps", "S3 kg", "S3 reps", "S4 kg", "S4 reps", "Volumen"]
    sheet.append(headers)
    sheet.append(["Press", "Pecho", "3 × 6-10", "12,5", 10, 15, 8, 15, None, None, None, "=1/0"])
    sheet.append(["SESIÓN 2", None, None, "Fecha"])
    sheet.append(headers)
    sheet.append(["Press", "Pecho", "3 × 6-10", "=1+2" if bad_input else 15, 10, 15, 9, 15, 8])
    sheet.append(["SESIÓN 3", None, None, "Fecha"])
    sheet.append(headers)
    sheet.append(["Press", "Pecho", "3 × 6-10"])
    # A formatted blank tail is common in workbooks exported by spreadsheet tools.
    sheet.cell(600, 1).fill = PatternFill('solid', fgColor='FFFFFF')
    book.create_sheet('Día 7 - Descanso')
    out = BytesIO()
    book.save(out)
    if macros:
        with ZipFile(out, 'a', ZIP_DEFLATED) as archive:
            archive.writestr('xl/vbaProject.bin', b'blocked test macro')
    return out.getvalue()


def test_individual_sets_volume_edit_history_and_privacy(client, users):
    headers = users[0]['headers']
    body = {
        'title': 'Series distintas', 'occurred_at': None, 'duration_minutes': None,
        'exercises': [{'name': 'Press', 'sets': 3, 'reps': 10, 'weight_kg': 999,
                       'set_details': [{'weight_kg': 12.5, 'reps': 10}, {'weight_kg': 15, 'reps': 8},
                                       {'weight_kg': 15, 'reps': None}]}],
    }
    created = client.post('/api/workouts', headers=headers, json=body)
    assert created.status_code == 201, created.text
    record = created.json()
    assert record['volume_kg'] == 245
    assert record['exercises'][0]['set_details'][2]['reps'] is None
    assert client.get('/api/workouts', headers=users[1]['headers']).json()['items'] == []
    body['exercises'][0]['set_details'][2]['reps'] = 7
    updated = client.put('/api/workouts/' + record['id'], headers={**headers, 'If-Match': '1'}, json=body)
    assert updated.status_code == 200
    assert updated.json()['volume_kg'] == 350
    history = client.get('/api/workouts/' + record['id'] + '/history', headers=headers).json()['items']
    assert len(history) == 2
    # Undated sessions must not become activity for today or an arbitrary week.
    assert client.get('/api/progress/stats', headers=headers).json()['sessions'] == 0
    body['exercises'][0]['set_details'][0]['reps'] = -1
    assert client.post('/api/workouts', headers=headers, json=body).status_code == 422


def test_import_session_workbook_atomically_and_idempotently(client, users):
    headers = {**users[0]['headers'], 'Idempotency-Key': 'test-training-import'}
    files = {'file': ('personal.xlsm', session_workbook())}
    preview = client.post('/api/imports/routine/preview', headers=headers, files=files)
    assert preview.status_code == 200, preview.text
    data = preview.json()
    assert data['valid'] and data['format'] == 'workout_log'
    assert len(data['days']) == 1  # Empty rest-day sheets do not create invalid routine days.
    assert len(data['sessions']) == 2
    assert data['sessions'][0]['exercises'][0]['set_details'][0]['weight_kg'] == 12.5
    assert data['sessions'][1]['date'] is None
    assert data['warnings']  # A partial set is preserved, not silently completed.
    assert client.get('/api/workouts', headers=headers).json()['items'] == []
    form = {'title': 'Plan importado', 'week_start': '2026-11-09'}
    saved = client.post('/api/imports/workouts/confirm', headers=headers, files=files, data=form)
    assert saved.status_code == 201, saved.text
    assert saved.json()['sessions_created'] == 2
    again = client.post('/api/imports/workouts/confirm', headers=headers, files=files, data=form)
    assert again.json() == saved.json()
    assert len(client.get('/api/workouts', headers=headers).json()['items']) == 2
    assert len(client.get('/api/routine', headers=headers).json()['items']) == 1
    assert client.get('/api/progress/stats', headers=headers).status_code == 200
    assert client.get('/api/workouts', headers=users[1]['headers']).json()['items'] == []
    assert client.get('/api/routine', headers=users[1]['headers']).json()['items'] == []
    assert any(w['occurred_at'] is None for w in client.get('/api/workouts', headers=headers).json()['items'])
    assert client.post('/api/imports/workouts/confirm', headers=headers, files=files,
                       data={**form, 'title': 'Distinto'}).status_code == 409


@pytest.mark.parametrize('bad_input,macros', [(True, False), (False, True)])
def test_session_import_rejects_formulas_in_inputs_and_vba(client, users, bad_input, macros):
    response = client.post('/api/imports/workouts/confirm',
                           headers={**users[0]['headers'], 'Idempotency-Key': 'invalid-training-import'},
                           files={'file': ('invalid.xlsm', session_workbook(bad_input, macros))},
                           data={'title': 'No guardar', 'week_start': '2026-11-09'})
    assert response.status_code == 422, response.text
    for kind in ('workouts', 'routine'):
        assert client.get('/api/' + kind, headers=users[0]['headers']).json()['items'] == []


def test_series_template_mapping_limits_and_backup_roundtrip(client, users):
    headers = {**users[0]['headers'], 'Idempotency-Key': 'series-template-import'}
    download = client.get('/api/imports/workouts/template', headers=headers)
    assert download.status_code == 200
    assert 'series-fitlife.xlsx' in download.headers['content-disposition']
    files = {'file': ('series.xlsx', download.content)}
    assert client.post('/api/imports/workouts/preview', headers=headers, files=files).json()['valid']
    form = {'title': 'Series', 'week_start': '2026-11-09', 'day_mapping': '{"1":6}'}
    assert client.post('/api/imports/workouts/confirm', files=files, data=form).status_code == 401
    invalid = {**form, 'day_mapping': '{"1":8}'}
    assert client.post('/api/imports/workouts/confirm', headers=headers, files=files, data=invalid).status_code == 422
    assert client.get('/api/routine', headers=headers).json()['items'] == []
    assert client.post('/api/imports/workouts/confirm', headers=headers, files=files,
                       data={**form, 'owner_id': users[1]['user']['id']}).status_code == 422
    assert client.post('/api/imports/workouts/confirm', headers=headers, files=files, data=form).status_code == 201
    routine = client.get('/api/routine', headers=headers).json()['items'][0]
    assert routine['days'][0]['day'] == 6
    exported = client.post('/api/backups/export', headers=headers,
                           json={'passphrase': 'very-long-backup-passphrase'})
    restored = client.post('/api/backups/restore', headers=users[1]['headers'],
                           files={'file': ('series.fitlife', exported.content)},
                           data={'passphrase': 'very-long-backup-passphrase'})
    assert restored.status_code == 200, restored.text
    workouts = client.get('/api/workouts', headers=users[1]['headers']).json()['items']
    assert len(workouts) == 1 and workouts[0]['occurred_at'] is None
    assert workouts[0]['exercises'][0]['set_details'][2] == {'weight_kg': 22.5, 'reps': 8, 'duration_seconds': None}
    assert workouts[0]['volume_kg'] == 620


def test_training_import_rolls_back_when_a_later_write_fails(client, users, monkeypatch):
    from app.services.resources import ResourceService
    from app.domain.errors import DomainError
    create = ResourceService.create
    calls = 0

    def interrupted(self, body, commit=True):
        nonlocal calls
        if self.kind == 'workouts':
            calls += 1
            if calls == 2:
                raise DomainError('Fallo simulado al guardar la segunda sesión', 422)
        return create(self, body, commit)

    monkeypatch.setattr(ResourceService, 'create', interrupted)
    headers = {**users[0]['headers'], 'Idempotency-Key': 'atomic-training-import'}
    response = client.post('/api/imports/workouts/confirm', headers=headers,
                           files={'file': ('series.xlsm', session_workbook())},
                           data={'title': 'No guardar parcialmente', 'week_start': '2026-11-09'})
    assert response.status_code == 422
    assert calls == 2
    for kind in ('workouts', 'routine'):
        assert client.get('/api/' + kind, headers=headers).json()['items'] == []
