import os
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database.session import Base, get_db
from app.main import app, _attempts


@pytest.fixture
def db(tmp_path):
    # TEST_DATABASE_URL must point at a disposable database; tables are recreated.
    url = os.getenv("TEST_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    engine = create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {})
    if engine.dialect.name == 'sqlite':
        @event.listens_for(engine, 'connect')
        def enforce_foreign_keys(connection, _):
            connection.execute('PRAGMA foreign_keys=ON')
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory() as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(db, tmp_path, monkeypatch):
    # Real file-backed limiter per test: simultaneous SQLite/PG suites must not share a client budget.
    monkeypatch.setattr(_attempts, 'path', tmp_path / 'rate-limits.db')
    app.dependency_overrides[get_db] = lambda: db
    _attempts.clear()
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def users(client):
    result = []
    for index in range(3):
        response = client.post(
            "/api/auth/register",
            json={
                "email": f"user{index}@example.com",
                "password": "strong-test-password",
                "name": f"Persona {index}",
            },
        )
        assert response.status_code == 201, response.text
        data = response.json()
        result.append({"user": data["user"], "headers": {"Authorization": "Bearer " + data["access_token"]}})
    return result


def pytest_addoption(parser):
    parser.addoption('--run-e2e', action='store_true', help='Run real-browser and live-runtime quality tests')
    parser.addoption('--test-inventory', default=None, help='Write collected IDs with one exclusive test level')


def pytest_collection_modifyitems(config, items):
    import json
    from pathlib import Path
    inventory = []
    for item in items:
        parts = Path(str(item.path)).parts
        if 'e2e' in parts:
            level = 'e2e'
        elif 'unit' in parts:
            level = 'unit'
        elif 'system' in parts or item.name.startswith(('test_embedded_runtime_', 'test_tfm_demo_')):
            level = 'system'
        elif {'client', 'db', 'users'} & set(item.fixturenames):
            level = 'integration'
        else:
            level = 'component'
        item.add_marker(getattr(pytest.mark, level))
        if level == 'e2e' or 'system' in parts:
            if not config.getoption('--run-e2e'):
                item.add_marker(pytest.mark.skip(reason='Use --run-e2e with Chromium installed'))
        name = item.nodeid.lower()
        if any(word in name for word in ('auth_', 'password', 'csrf', 'isolation', 'private', 'security', 'vba')):
            item.add_marker(pytest.mark.security)
        if 'qa_regressions' in name:
            item.add_marker(pytest.mark.regression)
        inventory.append({'id': item.nodeid, 'level': level,
                          'aspects': sorted({m.name for m in item.iter_markers()
                                             if m.name in {'security', 'contract', 'regression', 'property',
                                                           'accessibility', 'performance', 'concurrency', 'observability'}})})
    target = config.getoption('--test-inventory')
    if target:
        destination = Path(target)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps({'tests': inventory}, indent=2) + '\n')


@pytest.fixture
def live_app(tmp_path_factory):
    """A migrated, seeded process whose data is separate from every personal installation."""
    import re
    import signal
    import subprocess
    import sys
    import time
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    folder = tmp_path_factory.mktemp('live-quality')
    path = folder / 'runtime.log'
    with path.open('w', encoding='utf-8') as log:
        options = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {}
        process = subprocess.Popen([sys.executable, str(root / 'scripts/run_tfm_demo.py')], cwd=root,
                                   stdout=log, stderr=log, env={**os.environ, 'PYTHONUTF8': '1'}, **options)
        try:
            for _ in range(150):
                if process.poll() is not None:
                    raise RuntimeError('The isolated quality runtime stopped before readiness')
                match = re.search(r'Demo temporal: (http://127\.0\.0\.1:\d+)', path.read_text(encoding='utf-8'))
                if match:
                    yield match[1]
                    break
                time.sleep(.2)
            else:
                raise RuntimeError('Isolated quality runtime readiness timeout')
        finally:
            if process.poll() is None:
                process.send_signal(signal.CTRL_BREAK_EVENT if os.name == 'nt' else signal.SIGINT)
                try:
                    process.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


@pytest.fixture
def live_api(live_app):
    import httpx
    with httpx.Client(base_url=live_app, timeout=15, trust_env=False) as client:
        login = client.post('/api/auth/login', json={
            'email': 'demo.tfm@example.com', 'password': 'FitLife-TFM-2026!',
        })
        login.raise_for_status()
        client.headers['Authorization'] = 'Bearer ' + login.json()['access_token']
        yield client


@pytest.fixture(scope='session')
def quality_browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def browser_page(live_app, quality_browser, request):
    from pathlib import Path
    from playwright.sync_api import expect
    context = quality_browser.new_context(viewport={'width': 1440, 'height': 1000})
    context.tracing.start(screenshots=True, snapshots=True, sources=False)
    page = context.new_page()
    page.goto(live_app)
    page.locator('#auth-email').fill('demo.tfm@example.com')
    page.get_by_label('Contraseña', exact=True).fill('FitLife-TFM-2026!')
    page.get_by_role('button', name='Entrar en FitLife').click()
    expect(page.locator('#shell')).to_be_visible()
    try:
        # A visible shell precedes the asynchronous dashboard and its weather request.
        # Finish that initial load before callers install mocks or navigate again.
        expect(page.locator('#summary-dashboard')).to_be_visible()
        expect(page.locator('#weather-result')).to_be_attached()
        expect(page.locator('#weather-result')).not_to_have_attribute('aria-busy', 'true')
        yield page
    finally:
        folder = Path(__file__).resolve().parents[1] / 'artifacts/quality/e2e'
        folder.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(folder / (request.node.name + '.png')), animations='disabled')
        context.tracing.stop(path=str(folder / (request.node.name + '.zip')))
        context.close()


@pytest.fixture
def summary_view(live_app):
    """Load a new summary document, not the previous header during a hash transition."""
    from playwright.sync_api import expect
    visits = 0

    def load(page, theme=None):
        nonlocal visits
        visits += 1
        if theme is not None:
            page.evaluate('(theme)=>localStorage.setItem("fitlife-theme",theme)', theme)
        page.goto(f'{live_app}/?e2e=summary-view-{visits}#summary')
        expect(page.locator('#summary-dashboard')).to_be_visible()
        expect(page.locator('#weather-result')).to_be_attached()
        expect(page.locator('#weather-result')).not_to_have_attribute('aria-busy', 'true')
        if theme is not None:
            expect(page.locator('html')).to_have_attribute('data-bs-theme', theme)
        # Remove the test query without navigation so later hash links remain real SPA transitions.
        page.evaluate('(url)=>history.replaceState(null,"",url)', live_app + '/#summary')
        return page

    return load
