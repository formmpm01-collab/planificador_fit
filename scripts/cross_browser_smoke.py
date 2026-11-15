"""Check WebKit/Firefox product routes and responsive forms with synthetic data."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import httpx
from playwright.sync_api import Error as PlaywrightError, expect, sync_playwright
import browser_smoke as review

ROOT = Path(__file__).resolve().parents[1]


def main():
    results = {}
    with tempfile.TemporaryDirectory(prefix='fitlife-cross-browser-') as directory:
        env = {**os.environ, 'DATABASE_URL': f'sqlite:///{directory}/qa.db',
               'PUBLIC_URL': review.BASE, 'APP_ENV': 'development', 'COOKIE_SECURE': 'false'}
        subprocess.run([sys.executable, '-m', 'alembic', 'upgrade', 'head'], cwd=ROOT,
                       env=env, check=True, capture_output=True)
        with (ROOT / 'artifacts/qa/cross-browser-server.log').open('w') as log:
            server = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.main:app',
                                       '--host', '127.0.0.1', '--port', '8766', '--no-access-log'],
                                      cwd=ROOT, env=env, stdout=log, stderr=log)
            try:
                for _ in range(100):
                    try:
                        if httpx.get(review.BASE + '/health/ready').status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    time.sleep(.1)
                else:
                    raise RuntimeError('QA server not ready')
                spec = importlib.util.spec_from_file_location('journeys', ROOT / 'tests/test_resource_journeys.py')
                journeys = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(journeys)
                with sync_playwright() as pw:
                    for engine in ['webkit', 'firefox']:
                        try:
                            browser = getattr(pw, engine).launch()
                        except PlaywrightError:
                            results[engine] = {'status': 'blocked', 'reason': 'El motor no pudo abrir el perfil temporal en este equipo', 'app_tested': False}
                            print(engine + ': blocked before app startup', flush=True)
                            continue
                        try:
                            page = browser.new_page(viewport={'width': 1440, 'height': 1100})
                            errors = []
                            page.on('pageerror', lambda error: errors.append(str(error)))
                            page.goto(review.BASE)
                            page.get_by_role('button', name='Crear una cuenta').click()
                            page.get_by_label('Tu nombre', exact=True).fill('Alex QA')
                            page.locator('#auth-email').fill(engine + '-qa@example.com')
                            page.get_by_label('Contraseña', exact=True).fill('strong-cross-browser-password')
                            page.get_by_role('button', name='Crear mi cuenta').click()
                            expect(page.locator('#shell')).to_be_visible()
                            for kind, body in journeys.CASES:
                                page.evaluate('''async ({kind,body}) => {
                                    const {api}=await import('/static/js/api.js');
                                    return api('/'+kind,{method:'POST',body});
                                }''', {'kind': kind, 'body': body})
                            review.compact_progress_review(page)
                            review.adversarial_journey_review(page)
                            review.mobile_plan_review(page)
                            review.responsive_design_review(page)
                            assert not errors, errors
                            results[engine] = {'registration': True, 'resource_creation': 14,
                                               'routes_forms_keyboard': True, 'themes': ['light', 'dark'],
                                               'widths': [320, 390, 768, 844, 1024, 1440, 1920],
                                               'xss_literal': True, 'calendar_timezone_edit': True,
                                               'native_container_test': False}
                            print(engine + ': passed', flush=True)
                        finally:
                            browser.close()
            finally:
                server.terminate()
                server.wait(timeout=10)
    (ROOT / 'artifacts/qa/cross-browser-20261115.json').write_text(json.dumps(results, indent=2) + '\n')
    if any(result.get('status') == 'blocked' for result in results.values()):
        raise SystemExit('Compatibilidad parcial: consulta el informe, hay un motor bloqueado')


if __name__ == '__main__':
    main()
