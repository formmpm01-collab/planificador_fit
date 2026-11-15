"""Disposable loopback demo for assessment. Never opens the personal database."""
import argparse
from datetime import datetime, time as clock_time, timedelta, UTC
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# Intentionally public synthetic credentials. Only valid in this disposable demo.
DEMO_EMAIL = 'demo.tfm@example.com'
DEMO_PASSWORD = 'FitLife-TFM-2026!'


def seed(client):
    today = datetime.now(ZoneInfo('Europe/Madrid')).date()
    monday = today - timedelta(days=today.weekday())
    response = client.post('/api/auth/register', json={
        'email': DEMO_EMAIL, 'password': DEMO_PASSWORD, 'name': 'Alex Demo',
    })
    response.raise_for_status()
    client.headers['Authorization'] = 'Bearer ' + response.json()['access_token']

    def post(kind, body):
        response = client.post('/api/' + kind, json=body)
        response.raise_for_status()
        return response.json()

    exercises = [{'name': 'Sentadilla demo', 'sets': 3, 'reps': 8, 'weight_kg': 20, 'rest_seconds': 10},
                 {'name': 'Remo demo', 'sets': 2, 'reps': 10, 'weight_kg': 12, 'rest_seconds': 10}]
    routine = post('routine', {'title': 'Rutina TFM', 'week_start': monday.isoformat(), 'active': True,
                              'days': [{'day': today.isoweekday(), 'exercises': exercises}]})
    ingredient = {'name': 'Alimento ficticio TFM', 'grams': 150, 'calories': 200, 'protein': 10,
                  'carbs': 25, 'fat': 6}
    diet = post('diet', {'title': 'Dieta TFM', 'week_start': monday.isoformat(), 'active': True,
                        'days': [{'day': today.isoweekday(), 'meals': [{'title': 'Comida demo', 'items': [ingredient]}]}]})
    volumes = []
    for offset, weight in [(2, 16), (1, 18), (0, 20)]:
        occurred = datetime.combine(today - timedelta(days=offset), clock_time(10), ZoneInfo('Europe/Madrid'))
        workout = post('workouts', {'title': 'Histórico demo', 'routine_id': routine['id'],
                                   'occurred_at': occurred.astimezone(UTC).isoformat(), 'duration_minutes': 30,
                                   'exercises': [{**exercises[0], 'weight_kg': weight}]})
        volumes.append(workout['volume_kg'])
    meal = post('nutrition', {'title': 'Comida registrada demo', 'occurred_at': datetime.now(UTC).isoformat(),
                             'items': [ingredient]})
    post('nutrition/goals', {'date': today.isoformat(), 'calories': 2200, 'protein': 120, 'carbs': 250, 'fat': 70})
    for title, status, priority in [('Preparar la semana', 'pending', 'high'),
                                    ('Revisar mi progreso', 'in_progress', 'medium')]:
        post('tasks', {'title': title, 'status': status, 'priority': priority, 'due_date': today.isoformat()})
    for store, title in [('Mercado demo', 'Avena de ejemplo'), ('Tienda demo', 'Fruta de ejemplo')]:
        post('shopping', {'title': title, 'supermarket': store, 'quantity': 1, 'unit': 'kg'})
    start = datetime.now(UTC) + timedelta(hours=1)
    post('calendar', {'title': 'Sesión de prueba TFM', 'start_at': start.isoformat(),
                      'end_at': (start + timedelta(minutes=30)).isoformat()})
    post('reminders', {'title': 'Preparar la compra demo', 'remind_at': start.isoformat(), 'repeat': 'none'})
    post('progress', {'date': (today - timedelta(days=7)).isoformat(), 'weight_kg': 78})
    post('progress', {'date': today.isoformat(), 'weight_kg': 77.5})
    login = client.post('/api/auth/login', json={'email': DEMO_EMAIL, 'password': DEMO_PASSWORD})
    login.raise_for_status()
    return {'demo_login': True, 'routine_and_diet': bool(routine['id'] and diet['id']),
            'workout_volume': volumes[-1], 'nutrition_calories': meal['totals']['calories']}


def main():
    parser = argparse.ArgumentParser(description='FitLife TFM: demo temporal con datos ficticios, sin tocar cuentas personales')
    parser.add_argument('--check', action='store_true', help='Comprobar arranque, cuenta y datos, y cerrar/borrar la demo')
    args = parser.parse_args()
    import httpx
    import uvicorn
    from alembic import command
    from alembic.config import Config
    from app.desktop import prepare_data, reserve_loopback_port

    with tempfile.TemporaryDirectory(prefix='fitlife-tfm-demo-') as directory:
        class EphemeralStore:
            def __init__(self):
                self.values = {}
            def get(self, key):
                return self.values.get(key)
            def set(self, key, value):
                self.values[key] = value
        data = prepare_data(Path(directory) / 'personal', credential_store=EphemeralStore())
        listener = reserve_loopback_port()
        origin = f'http://127.0.0.1:{listener.getsockname()[1]}'
        os.environ.update(APP_ENV='desktop', DATABASE_URL='sqlite:///' + str(data.database),
                          SECRET_KEY=data.secret_key, ENCRYPTION_KEY=data.encryption_key,
                          PUBLIC_URL=origin, COOKIE_SECURE='false', SMTP_HOST='', SMTP_USERNAME='',
                          SMTP_PASSWORD='', SMTP_FROM='')
        from app.core.config import get_settings
        get_settings.cache_clear()
        get_settings()
        config = Config()
        config.set_main_option('script_location', str(ROOT / 'alembic'))
        command.upgrade(config, 'head')
        from app.main import app
        server = uvicorn.Server(uvicorn.Config(app, loop='asyncio', http='h11', access_log=False,
                                               log_level='warning'))
        worker = threading.Thread(target=server.run, kwargs={'sockets': [listener]}, daemon=True)
        worker.start()
        try:
            with httpx.Client(base_url=origin, timeout=15, trust_env=False) as client:
                for _ in range(100):
                    if not worker.is_alive():
                        raise RuntimeError('La demo no pudo arrancar')
                    try:
                        if client.get('/health/ready').status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    time.sleep(.1)
                else:
                    raise RuntimeError('La demo no respondió')
                result = seed(client)
            if not args.check:
                print('Demo temporal: ' + origin, flush=True)
                print('Credenciales ficticias en README.md. Ctrl+C cierra y borra esta demo.', flush=True)
                while worker.is_alive():
                    worker.join(timeout=.5)
        except KeyboardInterrupt:
            pass
        finally:
            server.should_exit = True
            worker.join(timeout=10)
            listener.close()
            # Release SQLite before TemporaryDirectory cleanup, including on Windows.
            from app.database.session import engine
            engine.dispose()
            if worker.is_alive():
                raise RuntimeError('El servidor de demo no se detuvo')
    if args.check:
        print(json.dumps({**result, 'isolated': True, 'loopback_only': True,
                          'temporary_directory': directory}))


if __name__ == '__main__':
    main()
