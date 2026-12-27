"""Start the documented local application without touching an existing installation."""
from contextlib import contextmanager
import io
import json
import logging
import os
import secrets
from pathlib import Path
import subprocess
import sys
import time

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def opened(folder, sentinel):
    log = folder / 'salida.txt'
    with log.open('w') as stream:
        process = subprocess.Popen(
            [sys.executable, '-c', 'from iniciar import run; from pathlib import Path; '
             'import sys; run(Path(sys.argv[1]), launch_browser=False, profile_path=Path(sys.argv[2]))',
             str(folder / 'local'), str(folder / 'fixture.fitlife')],
            cwd=ROOT, env={**os.environ, 'DATABASE_URL': f'sqlite:///{sentinel}', 'PYTHONUTF8': '1'},
            stdout=stream, stderr=subprocess.STDOUT,
        )
        try:
            for _ in range(450):
                if process.poll() is not None:
                    pytest.fail('El lanzador se cerró antes de abrir FitLife')
                line = next((s for s in log.read_text(encoding='utf-8', errors='ignore').splitlines()
                             if s.startswith('FitLife: http://127.0.0.1:')), None)
                if line:
                    with httpx.Client(base_url=line.split(' ', 1)[1], trust_env=False, timeout=15) as client:
                        yield client
                    break
                time.sleep(.1)
            else:
                pytest.fail('FitLife no respondió a tiempo')
        finally:
            process.terminate()
            process.wait(15)


def test_first_visit_prompts_for_login_and_keeps_real_warnings(tmp_path):
    with opened(tmp_path, tmp_path / 'other.db') as client:
        assert client.get('/').is_success
        assert client.post('/api/auth/refresh').status_code == 401
        assert client.get('/api/tasks').status_code == 401
        assert client.get('/health/ready').is_success
    output = (tmp_path / 'salida.txt').read_text(encoding='utf-8')
    assert 'Inicia sesión en el navegador o crea tu cuenta.' in output
    assert '/api/auth/refresh' not in output
    assert '/api/tasks' in output


@pytest.mark.regression
def test_reminders_401_is_silent_only_for_local_reads(tmp_path):
    with opened(tmp_path, tmp_path / 'other.db') as client:
        assert client.get('/api/reminders?limit=200').status_code == 401
        assert client.post('/api/reminders', json={}).status_code == 401
        assert client.get('/api/tasks').status_code == 401
        assert client.post('/api/auth/refresh').status_code == 401
        assert client.get('/health/ready').is_success
    output = (tmp_path / 'salida.txt').read_text(encoding='utf-8')
    events = [json.loads(line) for line in output.splitlines() if line.startswith('{')]
    warnings = [(e['method'], e['route'], e['status']) for e in events if e['event'] == 'http_request']
    assert ('GET', '/api/reminders', 401) not in warnings
    assert ('POST', '/api/reminders', 401) in warnings
    assert ('GET', '/api/tasks', 401) in warnings
    assert 'Inicia sesión en el navegador o crea tu cuenta.' in output


@pytest.mark.observability
def test_local_console_keeps_other_diagnostics_and_original_record():
    from iniciar import LocalConsole

    output = io.StringIO()
    console = logging.StreamHandler(output)
    console.addFilter(LocalConsole())

    def send(status, slow=False):
        event = {'event': 'http_request', 'method': 'GET', 'route': '/api/reminders',
                 'status': status, 'slow': slow}
        message = json.dumps(event)
        level = logging.ERROR if status >= 500 else logging.WARNING
        record = logging.LogRecord('fitlife', level, __file__, 0, message, (), None)
        console.handle(record)
        assert record.getMessage() == message
        return message

    send(401)
    assert not output.getvalue()
    send(401, slow=True)
    assert 'recordatorios' in output.getvalue() and '401' not in output.getvalue()
    for status in (403, 429, 500):
        assert send(status) in output.getvalue()


def test_local_registration_isolated_and_persistent(tmp_path):
    sentinel = tmp_path / 'original.db'
    sentinel.write_bytes(b'NO CAMBIAR')
    credentials = {'email': 'personal@example.com', 'password': secrets.token_urlsafe(24)}
    with opened(tmp_path, sentinel) as client:
        assert client.get('/health/ready').is_success
        assert 'Crear una cuenta' in client.get('/').text
        assert client.get('/api/tasks').status_code == 401
        result = client.post('/api/auth/register', json={**credentials, 'name': 'Personal'})
        assert result.status_code == 201
        client.headers['Authorization'] = 'Bearer ' + result.json()['access_token']
        assert not client.get('/api/workouts').json()['items']
        t = client.post('/api/tasks', json={'title': 'Conservar al volver a abrir'}).json()
        result = client.post('/api/auth/register', json={
            'email': 'otra@example.com', 'name': 'Otra cuenta', 'password': secrets.token_urlsafe(24),
        })
        assert result.status_code == 201
        client.headers['Authorization'] = 'Bearer ' + result.json()['access_token']
        assert client.get('/api/tasks/' + t['id']).status_code == 404
    with opened(tmp_path, sentinel) as client:
        login = client.post('/api/auth/login', json=credentials)
        assert login.is_success
        client.headers['Authorization'] = 'Bearer ' + login.json()['access_token']
        assert client.get('/api/tasks/' + t['id']).is_success
    assert sentinel.read_bytes() == b'NO CAMBIAR'
    assert credentials['password'] not in (tmp_path / 'salida.txt').read_text(encoding='utf-8')


def test_local_alex_activation_requires_private_phrase_and_never_resets(tmp_path):
    from uuid import uuid4
    from app.services import backup
    from app.schemas.personal import SettingsIn
    access = secrets.token_urlsafe(27)
    salt = secrets.token_bytes(16)
    task = {'id': str(uuid4()), 'data': {'title': 'Preparar la semana', 'due_date': '2026-12-26'}}
    payload = {'format': 'fitlife-v2', 'settings': SettingsIn().model_dump(mode='json'),
               'resources': {'tasks': [task]}, 'purchases': [], 'checkins': []}
    sample = backup.MAGIC + salt + backup.cipher(access, salt).encrypt(json.dumps(payload).encode())
    (tmp_path / 'fixture.fitlife').write_bytes(sample)
    login = {'email': 'alex.tfm@example.com', 'password': access}
    sentinel = tmp_path / 'other.db'
    with opened(tmp_path, sentinel) as client:
        wrong = dict(login, password=secrets.token_urlsafe(24))
        assert client.post('/api/auth/login', json=wrong).status_code == 401
        assert client.post('/api/auth/register', json={**wrong, 'name': 'Otro Alex'}).status_code == 409
        result = client.post('/api/auth/login', json=login)
        assert result.status_code == 200
        assert result.json()['user']['name'] == 'Alex TFM'
        client.headers['Authorization'] = 'Bearer ' + result.json()['access_token']
        tasks = client.get('/api/tasks').json()['items']
        assert len(tasks) == 1
        assert tasks[0]['due_date'] == client.get('/api/summary/today').json()['date']
        assert client.delete('/api/tasks/' + tasks[0]['id'], headers={'If-Match': '1'}).is_success
    with opened(tmp_path, sentinel) as client:
        result = client.post('/api/auth/login', json=login)
        client.headers['Authorization'] = 'Bearer ' + result.json()['access_token']
        assert not client.get('/api/tasks').json()['items']
        assert client.post('/api/auth/login', json=wrong).status_code == 401
    assert not sentinel.exists()
    assert access not in (tmp_path / 'salida.txt').read_text(encoding='utf-8')
