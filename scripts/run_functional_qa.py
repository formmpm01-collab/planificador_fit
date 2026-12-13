"""Launch an isolated fictional QA workspace and verify its sustained diary."""
import argparse
from datetime import date, datetime, time as clock_time, timedelta
import json
import os
from pathlib import Path
import socket
import sys
import threading
import time
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
EMAIL = 'pruebas.fitlife@example.com'
PASSWORD = 'FitLife-Pruebas-2026!'


def daily_tools(client, today):
    from scripts.qa_history import ingredients
    from scripts.sample_scenarios import call
    from uuid import uuid4
    zone = ZoneInfo('Europe/Madrid')
    for title, hour, item in [
        ('Tostadas con tomate', 8, ingredients('Pan integral', 90, 250, 9, 43, 4)),
        ('Lentejas con verduras', 14, ingredients('Lentejas cocidas', 300, 116, 9, 20, 1)),
        ('Tortilla de patata', 21, ingredients('Tortilla', 200, 190, 8, 15, 11)),
    ]:
        call(client, 'POST', '/diary/meals', headers={'Idempotency-Key': str(uuid4())}, json={
            'title': title, 'occurred_at': datetime.combine(today, clock_time(hour), zone).isoformat(),
            'items': [item], 'estimated': True, 'notes': 'Registro ficticio de pruebas.'})
    call(client, 'POST', '/foods', 201, json={
        'name': 'Avena integral', 'calories': 370, 'protein': 13, 'carbs': 60, 'fat': 7})
    call(client, 'POST', '/limitations', 201, json={
        'title': 'Evitar saltos · restricción ficticia', 'notes': 'Únicamente para comprobar el formulario.'})
    call(client, 'POST', '/food-preferences', 201, json={
        'title': 'Priorizar platos caseros', 'kind': 'preference'})
    call(client, 'POST', '/favorites', 201, json={
        'title': 'Compra habitual de fruta', 'kind': 'shopping',
        'data': {'title': 'Manzanas', 'quantity': 1, 'unit': 'kg', 'supermarket': 'Mercado municipal'}})
    return {'meals_today': 3, 'foods': 1, 'limitations': 1, 'preferences': 1, 'favorites': 1}


def organization(client, today):
    from scripts.sample_scenarios import call
    call(client, 'POST', '/wellness/setup', headers={'If-Match': '0'}, json={
        'timezone': 'Europe/Madrid', 'nutrition': {'calories': 2300, 'protein': 150, 'carbs': 270, 'fat': 70},
        'settings': {'weekly_workouts': 3, 'training_days': [2, 4, 6], 'target_weight_kg': 78,
                     'onboarding_complete': True,
                     'habits': [{'id': 'water', 'title': 'Llevar agua al trabajo'},
                                {'id': 'walk', 'title': 'Dar un paseo'}]}})
    for offset in range(1, 62):
        day = today - timedelta(days=offset)
        for habit in ('water', 'walk'):
            call(client, 'PUT', f'/wellness/habits/{habit}/{day}', json={'done': offset % 5 != 0})
    titles = ['Preparar la mochila', 'Revisar el plan semanal', 'Comprar fruta',
              'Reservar pista', 'Lavar la ropa deportiva', 'Organizar los menús']
    for number in range(18):
        call(client, 'POST', '/tasks', 201, json={
            'title': titles[number % 6] + f' · {number + 1}',
            'priority': ['high', 'medium', 'low'][number % 3],
            'status': ['pending', 'in_progress', 'done'][number % 3],
            'due_date': (today + timedelta(days=number % 5 - 1)).isoformat() if number < 15 else None})
    for number, name in enumerate(['Avena', 'Yogur', 'Arroz', 'Pollo', 'Salmón', 'Patatas',
                                    'Manzanas', 'Huevos', 'Tomates', 'Pan integral', 'Leche', 'Café']):
        item = call(client, 'POST', '/shopping', 201, json={
            'title': name, 'quantity': 1, 'unit': 'ud',
            'supermarket': ['Mercadona', 'Lidl', 'Mercado municipal'][number % 3]})
        if number < 4:
            call(client, 'POST', '/shopping/' + item['id'] + '/purchase',
                 headers={'If-Match': str(item['version'])})
    zone = ZoneInfo('Europe/Madrid')
    for offset in range(3):
        start = datetime.combine(today + timedelta(days=offset), clock_time(18), zone)
        call(client, 'POST', '/calendar', 201, json={
            'title': ['Entrenamiento de fuerza', 'Paseo por el parque', 'Preparar la semana'][offset],
            'start_at': start.isoformat(), 'end_at': (start + timedelta(hours=1)).isoformat()})
        call(client, 'POST', '/reminders', 201, json={
            'title': ['Preparar mochila', 'Hacer la compra', 'Revisar menús'][offset],
            'remind_at': (start - timedelta(hours=1)).isoformat(), 'repeat': 'none'})
    assert len(call(client, 'GET', '/shopping?status=pending')['items']) == 8
    assert len(call(client, 'GET', '/shopping/history')['items']) == 4
    for path in ('/summary/today', '/wellness/progress', '/progress/stats',
                 f'/calendar/agenda?start={today}&end={today + timedelta(days=3)}'):
        call(client, 'GET', path)
    return {'tasks': 18, 'shopping_pending': 8, 'purchases_today': 4,
            'events': 3, 'reminders': 3, 'habit_checkins': 122}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Stop after browser verification')
    args = parser.parse_args()
    import httpx
    import uvicorn
    from cryptography.fernet import Fernet
    from alembic import command
    from alembic.config import Config
    from playwright.sync_api import sync_playwright
    from scripts.qa_history import seed_history
    from scripts.qa_browser import inspect_layouts, register_from_browser
    from scripts.sample_browser import browse
    from scripts.sample_scenarios import call, exercise_imports, sample

    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    directory = ROOT / '.cache' / 'functional-qa' / stamp
    directory.mkdir(parents=True, mode=0o700)
    output = ROOT / 'artifacts' / 'quality' / ('functional-' + stamp)
    output.mkdir(parents=True)
    listener = socket.socket()
    listener.bind(('127.0.0.1', 0))
    origin = f'http://127.0.0.1:{listener.getsockname()[1]}'
    os.environ.update(APP_ENV='development', DATABASE_URL='sqlite:///' + str(directory / 'fictional.db'),
                      SECRET_KEY=os.urandom(48).hex(), ENCRYPTION_KEY=Fernet.generate_key().decode(),
                      PUBLIC_URL=origin, COOKIE_SECURE='false', LOG_DIRECTORY=str(directory / 'logs'), GROQ_API_KEY='',
                      GROQ_FREE_PLAN_CONFIRMED='false', SMTP_HOST='', SMTP_USERNAME='',
                      SMTP_PASSWORD='', SMTP_FROM='')
    from app.core.config import get_settings
    get_settings.cache_clear()
    config = Config()
    config.set_main_option('script_location', str(ROOT / 'alembic'))
    command.upgrade(config, 'head')
    from app.main import app
    server = uvicorn.Server(uvicorn.Config(app, log_level='warning'))
    thread = threading.Thread(target=server.run, kwargs={'sockets': [listener]}, daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(.1)
        assert server.started, 'Local server did not start'
        with httpx.Client(base_url=origin, timeout=30) as client:
            auth = call(client, 'POST', '/auth/register', 201,
                        json={'email': EMAIL, 'password': PASSWORD, 'name': 'Alex Pruebas'})
            client.headers['Authorization'] = 'Bearer ' + auth['access_token']
            report = {'origin': origin, 'fictional': True, 'database': str(directory),
                      'history': seed_history(client, date(2026, 12, 13)),
                      'organization': organization(client, date(2026, 12, 13)),
                      'daily_tools': daily_tools(client, date(2026, 12, 13))}
            assert report['history']['workouts'] == 27
            assert report['history']['volume_kg'] == 86751
            token = client.headers['Authorization']
            other = call(client, 'POST', '/auth/register', 201, json={
                'email': 'aislamiento.fitlife@example.com', 'password': PASSWORD, 'name': 'Segunda cuenta'})
            client.headers['Authorization'] = 'Bearer ' + other['access_token']
            assert call(client, 'GET', '/workouts')['items'] == []
            report['excel'] = exercise_imports(client, sample('01_lucia_martin'))
            client.headers['Authorization'] = token
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                page = browser.new_page(viewport={'width': 1440, 'height': 900})
                report['browser'] = browse(page, origin, {'email': EMAIL, 'password': PASSWORD}, output)
                report['layouts'] = inspect_layouts(page, origin, {'email': EMAIL, 'password': PASSWORD}, output)
                registration_page = browser.new_page()
                report['registration_browser'] = register_from_browser(registration_page, origin, PASSWORD)
                browser.close()
            report['isolation'] = True
            (output / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))
            print(json.dumps({'origin': origin, 'email': EMAIL, 'password': PASSWORD,
                              'report': str(output / 'report.json')}, ensure_ascii=False), flush=True)
        if not args.check:
            thread.join()
    finally:
        server.should_exit = True
        thread.join(timeout=10)


if __name__ == '__main__':
    main()
