"""Exercise the real SPA against an isolated SQLite database, no external services."""

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
BASE = "http://127.0.0.1:8766"
BROWSER_QA_EMAIL = "alex-browser@example.com"
ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)


def assert_responsive_layout(page, context):
    issues = page.evaluate("""() => {
        const problems = [];
        if (document.documentElement.scrollWidth > innerWidth + 1) problems.push('page overflows');
        const selectors = '.panel,.record-card,.form-control,.form-select,.settings-categories,.plan-navigation,.goal-card,.task-board,.task-column,dialog[open]';
        for (const element of document.querySelectorAll(selectors)) {
            if (!element.getClientRects().length) continue;
            const rect = element.getBoundingClientRect();
            if (rect.width > innerWidth + 1 || rect.left < -1 || rect.right > innerWidth + 1)
                problems.push(element.className + ' crosses viewport');
            if (element.matches('.form-control,.form-select')) {
                if (rect.width < 65) problems.push('input too narrow: ' + element.name);
                if (innerWidth <= 700 && parseFloat(getComputedStyle(element).fontSize) < 16)
                    problems.push('mobile input text too small: ' + element.name);
            }
        }
        return problems;
    }""")
    assert not issues, f'{context}: {issues}'


def compact_progress_review(page):
    page.goto(BASE + '#summary')
    expect(page.locator('.progress-overview')).to_be_visible()
    for theme in ['light', 'dark']:
        for width in [320, 390, 430]:
            page.set_viewport_size({'width':width, 'height':844})
            page.evaluate('(theme) => document.documentElement.dataset.bsTheme = theme', theme)
            grid = page.locator('.progress-overview .goal-grid')
            assert grid.bounding_box()['height'] <= 310, 'Progress summary consumes the mobile screen'
            cards = grid.locator('.goal-card')
            a, b, weight = [card.bounding_box() for card in cards.all()]
            assert abs(a['y'] - b['y']) < 2, 'Training and habits should share one row'
            assert weight['width'] > a['width'] * 1.8
            expect(grid.get_by_role('progressbar', name='Entrenamientos', exact=True)).to_be_visible()
            expect(grid.get_by_role('link', name='Registrar medidas', exact=False)).to_be_visible()
            assert_responsive_layout(page, f'compact progress {width} {theme}')
            if width == 390:
                page.locator('.progress-overview').scroll_into_view_if_needed()
                page.screenshot(path=str(ARTIFACTS / f'compact-progress-{theme}.png'), animations='disabled')
    page.set_viewport_size({'width':390,'height':844})
    page.evaluate("""async () => {
        const {api} = await import('/static/js/api.js');
        const {progressView} = await import('/static/js/wellness.js');
        const progress = await api('/wellness/progress');
        progress.weight = {initial:80, latest:77, target:75, percent:60};
        document.querySelector('.progress-overview').outerHTML = progressView(progress);
    }""")
    expect(page.get_by_role('progressbar', name='Avance hacia el peso objetivo')).to_have_attribute('aria-valuenow','60')
    assert page.locator('.progress-overview .goal-grid').bounding_box()['height'] <= 310
    assert_responsive_layout(page, 'compact progress with weight target')
    page.reload()
    expect(page.locator('.progress-overview')).to_be_visible()
    page.set_viewport_size({'width':1440,'height':1100})
    page.evaluate('document.documentElement.dataset.bsTheme = "light"')
    positions = page.locator('.progress-overview .goal-card').evaluate_all('(cards) => cards.map(c=>c.getBoundingClientRect().top)')
    assert max(positions) - min(positions) < 2, 'Keep three progress cards on desktop'
    page.goto(BASE + '#summary')


def adversarial_journey_review(page):
    # User text stays literal in the board, editor and delete confirmation.
    title = '<img src=x onerror="window.qaXss=1">'
    page.goto(BASE + '#tasks')
    page.locator('#new-record').click()
    page.get_by_label('Título', exact=True).fill(title)
    page.get_by_label('Notas', exact=True).fill('<script>window.qaXss=1</script>')
    page.locator('#editor-form [type=submit]').click()
    card = page.locator('[data-board-task]').filter(has=page.get_by_role('heading', name=title, exact=True))
    expect(card).to_be_visible()
    assert page.evaluate('window.qaXss === undefined')
    expect(card.locator('img,script')).to_have_count(0)
    card.get_by_role('button', name='Editar', exact=True).click()
    expect(page.get_by_label('Título', exact=True)).to_have_value(title)
    page.get_by_role('button', name='Cancelar', exact=True).click()
    card.get_by_role('button', name='Eliminar ' + title, exact=True).click()
    page.locator('#confirm-yes').click()
    expect(card).to_have_count(0)

    # Editing a recurring event in a different profile zone must not change its zone.
    event = page.evaluate("""async () => {
        const {api,session} = await import('/static/js/api.js');
        const {dateToday} = await import('/static/js/forms.js');
        const day = dateToday();
        const event = await api('/calendar',{method:'POST',body:{title:'Recurrencia QA',
            start_at:day+'T12:00:00Z',end_at:day+'T13:00:00Z',timezone:'Europe/Madrid',
            recurrence:['RRULE:FREQ=DAILY;COUNT=3']}});
        const user = await api('/profile',{method:'PUT',body:{name:session().name,timezone:'America/New_York'}});
        Object.assign(session(),user);
        return event;
    }""")
    page.goto(BASE + '#calendar')
    page.locator('[data-event="' + event['id'] + '"]').first.click()
    page.get_by_label('Título', exact=True).fill('Recurrencia QA editada')
    page.locator('#editor-form [type=submit]').click()
    expect(page.get_by_role('dialog')).not_to_be_visible()
    saved = page.evaluate("""async id => {
        const {api} = await import('/static/js/api.js');
        return api('/calendar/'+id);
    }""", event['id'])
    assert saved['timezone'] == 'Europe/Madrid', saved
    assert saved['recurrence'] == event['recurrence']
    assert saved['start_at'] == event['start_at']
    page.evaluate("""async event => {
        const {api,session} = await import('/static/js/api.js');
        await api('/calendar/'+event.id,{method:'DELETE',headers:{'If-Match':String(event.version)}});
        Object.assign(session(),await api('/profile',{method:'PUT',body:{name:session().name,timezone:'Europe/Madrid'}}));
    }""", saved)
    page.goto(BASE + '#summary')


def mobile_plan_review(page):
    for theme in ['light', 'dark']:
        page.set_viewport_size({'width': 390, 'height': 844})
        page.evaluate('(theme) => document.documentElement.dataset.bsTheme = theme', theme)
        page.goto(BASE + '#workouts')
        expect(page.locator('#main h1')).to_have_text('Entrenamiento')
        expect(page.locator('#download-shopping')).to_have_count(0)
        expect(page.locator('#shopping-reminder')).to_have_count(0)
        expect(page.get_by_label('Sección del plan', exact=True)).to_be_visible()
        assert page.locator('.plan-navigation').bounding_box()['height'] <= 60
        action = page.get_by_role('link', name='Elegir mi rutina', exact=True)
        assert action.bounding_box()['y'] + action.bounding_box()['height'] < 600
        expect(page.locator('.advanced-tools')).not_to_have_attribute('open', '')
        expect(page.locator('#copy-week')).not_to_be_visible()
        page.screenshot(path=str(ARTIFACTS / f'plan-simple-mobile-{theme}.png'), animations='disabled')
        page.get_by_label('Sección del plan', exact=True).select_option('nutrition')
        expect(page.locator('#main h1')).to_have_text('Nutrición')
        expect(page.locator('#download-shopping')).to_have_count(0)
        expect(page.get_by_role('link', name='Elegir comida del plan', exact=True)).to_be_in_viewport()
        page.goto(BASE + '#calendar')
        expect(page.locator('#main h1')).to_have_text('Tu tiempo, en equilibrio')
    page.set_viewport_size({'width':1440, 'height':1100})
    page.evaluate('document.documentElement.dataset.bsTheme = "light"')
    page.goto(BASE + '#summary')


def mobile_navigation_review(page):
    touch = page.context.new_cdp_session(page)
    for theme in ['light', 'dark']:
        for width, height in [(320,568),(390,844),(412,865),(667,375),(844,390)]:
            touch.send('Emulation.setTouchEmulationEnabled', {'enabled':True,'maxTouchPoints':1})
            page.set_viewport_size({'width':width,'height':height})
            page.evaluate('(theme) => document.documentElement.dataset.bsTheme = theme', theme)
            expect(page.locator('#sidebar')).to_be_hidden()
            expect(page.locator('#menu-toggle')).to_have_count(0)
            expect(page.locator('#mobile-navigation a')).to_have_count(4)
            for route, title in [('summary','Hola, Alex'),('plan','Entrenamiento'),('planning','Organización'),('settings','Ajustes')]:
                page.locator(f'#mobile-navigation a[data-mobile-nav="{route}"]').click()
                expect(page.locator('#main h1')).to_contain_text(title)
            page.get_by_role('tab',name='Mi cuenta',exact=False).click()
            expect(page.locator('#settings-logout')).to_be_visible()
            page.locator('[name="profile-name"]').fill('Borrador sin perder')
            page.get_by_role('tab',name='Aplicación',exact=False).click()
            toggle = page.locator('#settings-theme-toggle')
            before = toggle.get_attribute('aria-pressed')
            toggle.focus()
            page.keyboard.press('Space')
            expect(toggle).to_have_attribute('aria-pressed', 'false' if before == 'true' else 'true')
            assert page.evaluate('localStorage.getItem("fitlife-theme") === document.documentElement.dataset.bsTheme')
            page.get_by_role('tab',name='Mi cuenta',exact=False).click()
            expect(page.locator('[name="profile-name"]')).to_have_value('Borrador sin perder')
            page.locator('[name="profile-name"]').fill('Alex Martín')
            assert_responsive_layout(page, f'bottom navigation {width} {theme}')
    touch.send('Emulation.setTouchEmulationEnabled', {'enabled':False})
    touch.detach()
    page.set_viewport_size({'width':1440,'height':1100})
    expect(page.locator('#sidebar')).to_be_visible()
    expect(page.locator('#mobile-navigation')).to_be_hidden()
    page.evaluate('localStorage.setItem("fitlife-theme","light")')
    page.reload()
    expect(page.locator('#main h1')).to_be_visible()


def responsive_design_review(page):
    routes = ['summary', 'workouts', 'routine', 'nutrition', 'diet', 'tasks', 'shopping', 'calendar', 'settings']
    cases = [(320, 740), (390, 844), (844, 390), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)]
    for theme in ['light', 'dark']:
        for width, height in cases:
            page.set_viewport_size({'width': width, 'height': height})
            page.evaluate('(theme) => document.documentElement.dataset.bsTheme = theme', theme)
            for route in routes:
                page.goto(BASE + '#' + route)
                expect(page.locator('#main h1')).to_be_visible()
                assert_responsive_layout(page, f'{theme} {width}x{height} {route}')
                if route == 'tasks' and width in (390, 1440):
                    page.screenshot(path=str(ARTIFACTS / f'task-board-{width}-{theme}.png'), full_page=True, animations='disabled')
                if route == 'settings':
                    for category in ['Metas y hábitos', 'Mi cuenta', 'Mis datos', 'Aplicación']:
                        page.get_by_role('tab', name=category, exact=False).click()
                        assert_responsive_layout(page, f'{theme} {width} settings/{category}')
                    if width in (390, 1440):
                        page.get_by_role('tab', name='Mi cuenta', exact=False).click()
                        page.screenshot(path=str(ARTIFACTS / f'settings-{width}-{theme}.png'), animations='disabled')
                if route in ('routine', 'diet') and width in (320, 390, 1440):
                    if route == 'diet' and width in (390, 1440):
                        page.screenshot(path=str(ARTIFACTS / f'excel-page-{width}-{theme}.png'), animations='disabled')
                    if page.locator('.excel-tools').get_attribute('open') is None:
                        page.locator('.excel-tools > summary').click()
                    page.get_by_role('button', name='Subir Excel', exact=True).click()
                    assert_responsive_layout(page, f'{theme} {width} {route}/import')
                    if route == 'diet' and width in (390, 1440):
                        page.screenshot(path=str(ARTIFACTS / f'excel-{width}-{theme}.png'), animations='disabled')
                    page.get_by_role('button', name='Cancelar', exact=True).click()
                if width <= 700:
                    expect(page.locator('#mobile-navigation')).to_be_visible()
                else:
                    expect(page.locator('#mobile-navigation')).to_be_hidden()
    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(BASE + '#workouts')
    page.locator('#new-record').click()
    page.get_by_label('Registrar peso y repeticiones por serie').check()
    assert_responsive_layout(page, 'mobile workout dialog')
    page.screenshot(path=str(ARTIFACTS / 'editor-mobile.png'), animations='disabled')
    page.get_by_role('button', name='Cancelar', exact=True).click()
    page.locator('#mobile-navigation a[data-mobile-nav="settings"]').click()
    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
    page.get_by_role('tab', name='Mi cuenta', exact=False).press('ArrowRight')
    expect(page.get_by_role('tab', name='Mis datos', exact=False)).to_have_attribute('aria-selected', 'true')
    page.set_viewport_size({'width': 1440, 'height': 1100})
    page.evaluate('document.documentElement.dataset.bsTheme = "light"')


def guided_diary_review(page):
    page.goto(BASE + '#summary')
    page.get_by_role('link', name='Añadir o editar hábitos').click()
    expect(page.get_by_role('button', name='＋ Añadir hábito', exact=True)).to_be_visible()
    page.goto(BASE + '#routine')
    page.evaluate("""async () => {
        const {api} = await import('/static/js/api.js');
        const routine = (await api('/routine')).items.find(r => r.title === 'Rutina personal');
        routine.days[0].exercises.push({name:'Remo con mancuerna',sets:2,reps:12,weight_kg:10,rest_seconds:45});
        const body = Object.fromEntries(['title','week_start','days','active','notes'].map(k => [k,routine[k]]));
        await api('/routine/' + routine.id,{method:'PUT',headers:{'If-Match':String(routine.version)},body});
    }""")
    page.reload()
    card = page.locator('.record-card').filter(has=page.get_by_role('heading', name='Rutina personal', exact=True))
    card.get_by_role('button', name='Iniciar entrenamiento', exact=False).first.click()
    expect(page.locator('#guided-session')).to_be_visible()
    expect(page.locator('#exercise-intro')).to_be_visible()
    expect(page.locator('.session-exercise:visible')).to_have_count(0)
    expect(page.locator('#next-exercise-name')).to_have_text('Sentadilla')
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    expect(page.locator('.session-exercise:visible')).to_have_count(1)
    expect(page.locator('#session-review')).to_be_hidden()
    for theme in ['light', 'dark']:
        page.evaluate('(theme) => document.documentElement.dataset.bsTheme = theme', theme)
        for width in [320, 390, 1440]:
            page.set_viewport_size({'width': width, 'height': 900})
            assert_responsive_layout(page, f'guided {width} {theme}')
            if width in [390, 1440]:
                page.screenshot(path=str(ARTIFACTS / f'guided-{width}-{theme}.png'), full_page=True, animations='disabled')
    first = page.locator('.live-set').first
    first.get_by_label('Peso (kg)', exact=True).fill('32.5')
    first.get_by_label('Repeticiones', exact=True).fill('8')
    first.get_by_label('Tiempo (s)', exact=True).fill('40')
    # Observe real Web Audio scheduling without replacing the audio engine.
    page.evaluate("""() => {
        window.alarmStarts = 0;
        const create = AudioContext.prototype.createOscillator;
        AudioContext.prototype.createOscillator = function(...args) {
            const osc = create.apply(this,args), start = osc.start;
            osc.start = function(...values) {window.alarmStarts++; return start.apply(this,values);};
            return osc;
        };
    }""")
    for theme in ['light', 'dark']:
        page.evaluate('(theme) => document.documentElement.dataset.bsTheme = theme', theme)
        for width in [390,1440]:
            page.set_viewport_size({'width':width,'height':900})
            page.get_by_label('Descanso (segundos)', exact=True).fill('60')
            page.get_by_role('button', name='Iniciar descanso', exact=True).click()
            expect(page.locator('#rest-overlay')).to_be_visible()
            assert page.locator('#rest-overlay').evaluate('(el) => el.getBoundingClientRect().width === innerWidth && el.getBoundingClientRect().height === innerHeight')
            assert_responsive_layout(page, f'rest {width} {theme}')
            page.screenshot(path=str(ARTIFACTS / f'rest-{width}-{theme}.png'), animations='disabled')
            page.get_by_role('button', name='+15 segundos', exact=True).click()
            expect(page.locator('#rest-countdown')).to_have_text('01:15')
            page.keyboard.press('Escape')
            expect(page.locator('#rest-overlay')).to_have_count(0)
            expect(page.get_by_role('button', name='Iniciar descanso', exact=True)).to_be_focused()
    assert page.evaluate('window.alarmStarts') == 0
    page.get_by_label('Descanso (segundos)', exact=True).fill('1')
    page.get_by_role('button', name='Iniciar descanso', exact=True).click()
    expect(page.locator('#rest-title')).to_have_text('¡Descanso terminado!')
    page.wait_for_function('() => window.alarmStarts >= 3')
    page.get_by_role('button', name='Detener alarma y continuar', exact=True).click()
    alarms = page.evaluate('window.alarmStarts')
    page.wait_for_timeout(2700)
    assert page.evaluate('window.alarmStarts') == alarms
    # Muting suppresses audio but retains the visual completion signal.
    page.get_by_role('button', name='Iniciar descanso', exact=True).click()
    page.get_by_role('button', name='Silenciar alarma', exact=True).click()
    expect(page.locator('#rest-title')).to_have_text('¡Descanso terminado!')
    assert page.evaluate('window.alarmStarts') == alarms
    page.get_by_role('button', name='Detener alarma y continuar', exact=True).click()
    first.get_by_role('button', name='Medir serie', exact=True).click()
    first.get_by_role('button', name='Detener serie', exact=False).click()
    expect(first.get_by_label('Tiempo (s)', exact=True)).not_to_have_value('')
    first.get_by_label('Tiempo (s)', exact=True).fill('40')
    # Failed writes keep the live data available for a retry.
    page.route('**/api/training-sessions/*', lambda route: route.abort() if route.request.method == 'PUT' else route.continue_())
    first.get_by_role('button', name='Guardar serie', exact=True).click()
    expect(page.locator('#session-status')).to_contain_text('No se pudo guardar')
    expect(first.get_by_label('Peso (kg)', exact=True)).to_have_value('32.5')
    page.unroute('**/api/training-sessions/*')
    # Keyboard-accessible save, followed by a real reload to check durable drafts.
    page.get_by_role('button', name='Guardar avance', exact=True).focus()
    page.keyboard.press('Enter')
    expect(page.locator('#session-status')).to_contain_text('Avance guardado')
    page.reload()
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    expect(page.locator('.live-set').first.get_by_label('Peso (kg)', exact=True)).to_have_value('32.5')
    page.get_by_role('link', name='Volver a mis rutinas').click()
    page.get_by_role('link', name='Continuar entrenamiento', exact=True).first.click()
    expect(page.locator('#guided-session')).to_be_visible()
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    page.get_by_role('button', name='Guardar y siguiente ejercicio', exact=False).click()
    expect(page.locator('#next-exercise-name')).to_have_text('Remo con mancuerna')
    expect(page.locator('.session-exercise:visible')).to_have_count(0)
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    expect(page.locator('.session-exercise:visible')).to_have_count(1)
    second = page.locator('.session-exercise:visible .live-set').first
    second.get_by_label('Peso (kg)', exact=True).fill('12')
    second.get_by_label('Repeticiones', exact=True).fill('10')
    page.get_by_role('button', name='Ejercicio anterior', exact=False).click()
    expect(page.locator('#next-exercise-name')).to_have_text('Sentadilla')
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    expect(first.get_by_label('Peso (kg)', exact=True)).to_have_value('32.5')
    page.get_by_role('button', name='Guardar y siguiente ejercicio', exact=False).click()
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    expect(second.get_by_label('Repeticiones', exact=True)).to_have_value('10')
    page.get_by_role('button', name='Guardar y revisar entrenamiento', exact=False).click()
    expect(page.locator('#session-review')).to_be_visible()
    expect(page.locator('.session-exercise:visible')).to_have_count(0)
    expect(page.locator('#review-summary')).to_contain_text('2 de 5 series')
    page.get_by_role('button', name='Finalizar entrenamiento', exact=True).click()
    expect(page.locator('#guided-session')).to_have_count(0)
    card = page.locator('.record-card').filter(has=page.get_by_role('heading', name='Rutina personal', exact=True))
    card.locator('.record-details > summary').click()
    expect(card).to_contain_text('32,5 kg × 8 · 40 s')
    card.get_by_role('button', name='Ver evolución', exact=True).first.click()
    expect(page.locator('#editor-fields')).to_contain_text('32.5 kg × 8 rep · 40 s')
    page.get_by_role('button', name='Cancelar', exact=True).click()
    page.goto(BASE + '#diet')
    page.get_by_role('button', name='Registrar esta comida:', exact=False).first.click()
    expect(page.get_by_role('heading', name='Registrar comida del plan')).to_be_visible()
    page.get_by_label('Cantidad (g)', exact=True).first.fill('123')
    page.get_by_label('Título', exact=True).fill('Comida guiada de prueba')
    page.locator('#editor-form [type=submit]').click()
    expect(page.get_by_role('dialog')).not_to_be_visible()
    page.goto(BASE + '#nutrition')
    card = page.locator('.record-card').filter(has=page.get_by_role('heading', name='Comida guiada de prueba', exact=True))
    card.locator('.record-details > summary').click()
    expect(card).to_contain_text('123 g')
    page.set_viewport_size({'width':1440,'height':1100})
    page.evaluate('document.documentElement.dataset.bsTheme = "light"')


def main():
    with tempfile.TemporaryDirectory(prefix="fitlife-browser-") as temporary:
        env = {
            **os.environ,
            "DATABASE_URL": f"sqlite:///{temporary}/browser.db",
            "PUBLIC_URL": BASE,
            "APP_ENV": "development",
            "COOKIE_SECURE": "false",
        }
        subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env, check=True)
        with (ARTIFACTS / "browser-server.log").open("w") as output:
            server = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "8766",
                    "--no-access-log",
                ],
                cwd=ROOT,
                env=env,
                stdout=output,
                stderr=subprocess.STDOUT,
            )
            try:
                for _ in range(80):
                    try:
                        if httpx.get(BASE + "/health/ready").status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    time.sleep(0.1)
                else:
                    raise RuntimeError("Test server did not start")
                with sync_playwright() as pw:
                    browser = pw.chromium.launch()
                    page = browser.new_page(viewport={"width": 1440, "height": 1100}, color_scheme="light")
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(BASE)
                    page.get_by_role("button", name="Crear una cuenta").click()
                    page.get_by_label("Tu nombre", exact=True).fill("Alex Martín")
                    page.locator("#auth-email").fill(BROWSER_QA_EMAIL)
                    page.get_by_label("Contraseña", exact=True).fill("strong-browser-password")
                    page.get_by_role("button", name="Crear mi cuenta").click()
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    compact_progress_review(page)
                    adversarial_journey_review(page)
                    mobile_plan_review(page)
                    mobile_navigation_review(page)
                    page.locator('a[data-nav="settings"]').click()
                    page.get_by_label('Entrenamientos por semana', exact=True).fill('4')
                    page.get_by_label('Peso objetivo (kg, opcional)', exact=True).fill('75')
                    page.get_by_role('button', name='＋ Añadir hábito', exact=True).click()
                    page.get_by_label('Nombre del hábito', exact=True).fill('Caminar 20 minutos')
                    page.get_by_role('button', name='Guardar metas y hábitos').click()
                    expect(page.locator('#toast')).to_have_text('Metas y hábitos guardados')
                    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
                    expect(page.locator('#password-change-form')).to_be_visible()
                    expect(page.locator('#wellness-form')).to_be_hidden()
                    page.locator('[name="profile-name"]').fill('Alex editado')
                    page.get_by_role('tab', name='Metas y hábitos', exact=False).click()
                    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
                    expect(page.locator('[name="profile-name"]')).to_have_value('Alex editado')
                    page.locator('[name="profile-name"]').fill('Alex Martín')
                    page.get_by_label("Contraseña actual").fill("strong-browser-password")
                    page.locator('[name="new-password"]').fill("changed-browser-password")
                    page.locator('[name="confirm-password"]').fill("changed-browser-password")
                    page.get_by_role("button", name="Cambiar contraseña").click()
                    expect(page.get_by_role("heading", name="Qué bien verte de nuevo")).to_be_visible()
                    page.locator("#auth-email").fill(BROWSER_QA_EMAIL)
                    page.get_by_label("Contraseña", exact=True).fill("changed-browser-password")
                    page.get_by_role("button", name="Entrar en FitLife").click()
                    page.goto(BASE + "#summary")
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    expect(page.locator('#navigation a')).to_have_count(4)
                    page.get_by_label('Caminar 20 minutos', exact=False).check()
                    expect(page.locator('.habit-check')).to_have_class('habit-check is-done')
                    page.locator('a[data-nav="planning"]').click()
                    expect(page.locator('#organization-overview')).to_be_visible()
                    page.goto(BASE + '#tasks')
                    page.get_by_role('button', name='Tablero', exact=True).click()
                    page.locator('#new-record').click()
                    page.get_by_label("Título", exact=True).fill("Preparar las comidas de la semana")
                    page.locator('#editor-form [type=submit]').click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Preparar las comidas de la semana")
                    ).to_be_visible()
                    page.locator("[data-board-task]").filter(has=page.get_by_role("heading",name="Preparar las comidas de la semana",exact=True)).get_by_role("button", name="Editar", exact=True).click()
                    page.get_by_label("Título", exact=True).fill("Preparar comidas saludables")
                    page.locator('#editor-form [type=submit]').click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Preparar comidas saludables")
                    ).to_be_visible()
                    task = page.locator('[data-board-task]').filter(has=page.get_by_role('heading', name='Preparar comidas saludables', exact=True))
                    task.drag_to(page.locator('[data-task-column="in_progress"] .task-column-list'), source_position={'x':30, 'y':65})
                    expect(page.locator('[data-task-column="in_progress"]')).to_contain_text('Preparar comidas saludables')
                    task.get_by_label('Prioridad de Preparar comidas saludables', exact=True).select_option('high')
                    expect(page.locator('#toast')).to_have_text('Prioridad actualizada')
                    page.reload()
                    expect(task.get_by_label('Prioridad de Preparar comidas saludables', exact=True)).to_have_value('high')
                    task.get_by_label('Estado de Preparar comidas saludables', exact=True).focus()
                    expect(task.get_by_label('Estado de Preparar comidas saludables', exact=True)).to_be_focused()
                    page.keyboard.press('c')
                    page.keyboard.press('Tab')
                    expect(page.locator('[data-task-column="done"]')).to_contain_text('Preparar comidas saludables')
                    # Trusted browser touch events exercise the same handle used on Android.
                    touch = page.context.new_cdp_session(page)
                    touch.send('Emulation.setTouchEmulationEnabled', {'enabled':True, 'maxTouchPoints':1})
                    handle = task.locator('.task-drag-handle').bounding_box()
                    target = page.locator('[data-task-column="pending"] .task-column-list').bounding_box()
                    source_x, source_y = handle['x'] + handle['width']/2, handle['y'] + handle['height']/2
                    target_x, target_y = target['x'] + target['width']/2, target['y'] + 70
                    touch.send('Input.dispatchTouchEvent', {'type':'touchStart', 'touchPoints':[{'x':source_x, 'y':source_y}]})
                    touch.send('Input.dispatchTouchEvent', {'type':'touchMove', 'touchPoints':[{'x':target_x, 'y':target_y}]})
                    touch.send('Input.dispatchTouchEvent', {'type':'touchEnd', 'touchPoints':[]})
                    expect(page.locator('[data-task-column="pending"]')).to_contain_text('Preparar comidas saludables')
                    touch.send('Emulation.setTouchEmulationEnabled', {'enabled':False})
                    touch.detach()
                    page.evaluate("""async () => {
                        const {api} = await import('/static/js/api.js');
                        const task = (await api('/tasks')).items.find(task => task.title === 'Preparar comidas saludables');
                        await api('/tasks/' + task.id, {method:'PATCH', headers:{'If-Match':String(task.version)}, body:{priority:'low'}});
                    }""")
                    task.get_by_label('Prioridad de Preparar comidas saludables', exact=True).select_option('medium')
                    expect(page.locator('#toast')).to_contain_text('El registro ha cambiado')
                    expect(task.get_by_label('Prioridad de Preparar comidas saludables', exact=True)).to_have_value('low')
                    task.get_by_label('Prioridad de Preparar comidas saludables', exact=True).select_option('high')
                    expect(page.locator('#toast')).to_have_text('Prioridad actualizada')
                    def fail_task_update(route):
                        route.abort() if route.request.method == 'PATCH' else route.continue_()
                    page.route('**/api/tasks/*', fail_task_update)
                    task.get_by_label('Prioridad de Preparar comidas saludables', exact=True).select_option('medium')
                    expect(task.get_by_label('Prioridad de Preparar comidas saludables', exact=True)).to_have_value('high')
                    expect(task.get_by_label('Prioridad de Preparar comidas saludables', exact=True)).to_be_enabled()
                    expect(page.locator('#task-board-status')).not_to_be_empty()
                    page.unroute('**/api/tasks/*', fail_task_update)
                    page.set_viewport_size({'width':390, 'height':844})
                    task.locator('.task-drag-handle').scroll_into_view_if_needed()
                    task.locator('.task-drag-handle').evaluate('(element) => element.scrollIntoView({block:"center",behavior:"instant"})')
                    touch = page.context.new_cdp_session(page)
                    touch.send('Emulation.setTouchEmulationEnabled', {'enabled':True, 'maxTouchPoints':1})
                    handle = task.locator('.task-drag-handle').bounding_box()
                    touch.send('Input.dispatchTouchEvent', {'type':'touchStart', 'touchPoints':[{'x':handle['x']+22, 'y':handle['y']+22}]})
                    touch.send('Input.dispatchTouchEvent', {'type':'touchMove', 'touchPoints':[{'x':195, 'y':754}]})
                    page.wait_for_function('() => document.querySelector(\'[data-task-column="in_progress"]\').getBoundingClientRect().top < innerHeight - 180', timeout=5000)
                    target = page.locator('[data-task-column="in_progress"]').bounding_box()
                    touch.send('Input.dispatchTouchEvent', {'type':'touchMove', 'touchPoints':[{'x':195, 'y':target['y']+75}]})
                    page.wait_for_function('() => document.querySelector(\'[data-task-column="in_progress"]\').classList.contains("drop-active")', timeout=5000)
                    touch.send('Input.dispatchTouchEvent', {'type':'touchEnd', 'touchPoints':[]})
                    expect(page.locator('[data-task-column="in_progress"]')).to_contain_text('Preparar comidas saludables')
                    touch.send('Emulation.setTouchEmulationEnabled', {'enabled':False})
                    touch.detach()
                    task.get_by_label('Estado de Preparar comidas saludables', exact=True).select_option('pending')
                    expect(page.locator('[data-task-column="pending"]')).to_contain_text('Preparar comidas saludables')
                    page.set_viewport_size({'width':1440, 'height':1100})
                    page.get_by_text('Buscar y filtrar', exact=True).click()
                    page.get_by_label('Buscar por nombre').fill('no-existe')
                    page.get_by_role('button', name='Aplicar filtros').click()
                    expect(page.locator('.record-card')).to_have_count(0)
                    page.get_by_role('button', name='Limpiar', exact=True).click()
                    expect(page.locator('.record-card')).to_have_count(1)
                    page.get_by_role("button", name="Compra", exact=True).click()
                    page.get_by_role("button", name="＋ Añadir artículo").click()
                    page.get_by_label("Título", exact=True).fill("Tomates")
                    page.get_by_label("Cantidad", exact=True).fill("6")
                    page.get_by_label("Unidad", exact=True).fill("ud")
                    page.get_by_label("Categoría", exact=True).fill("Verdura")
                    page.get_by_label("Supermercado (opcional)", exact=True).fill("Mercado Norte")
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.locator("#main").get_by_role("heading", name="Tomates")).to_be_visible()
                    expect(page.locator('.shopping-store-title')).to_have_text('🛒 Mercado Norte')
                    with page.expect_download() as shopping_download:
                        page.get_by_role('button', name='Descargar lista', exact=True).click()
                    assert 'Mercado Norte' in shopping_download.value.path().read_text()
                    page.locator('.shopping-tools > summary').click()
                    page.get_by_role('button', name='Recordarme la compra', exact=True).click()
                    expect(page.get_by_label('Título', exact=True)).to_have_value('Hacer la compra')
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.get_by_role('dialog')).not_to_be_visible()
                    page.locator('.shopping-tools > summary').click()
                    page.get_by_role('button', name='Guardar lista favorita', exact=True).click()
                    page.get_by_label('Nombre de la lista', exact=True).fill('Compra de verduras')
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.locator('#toast')).to_have_text('Lista guardada como favorita')
                    page.locator('[data-purchase]').click()
                    expect(page.locator("#shopping-history-grid h3")).to_have_text("Tomates")
                    page.locator('.shopping-history > summary').click()
                    expect(page.locator("#main").get_by_text("Comprado", exact=True)).to_be_visible()
                    page.locator('.shopping-tools > summary').click()
                    page.get_by_role('button', name='☆ Favoritos', exact=True).click()
                    page.get_by_role('button', name='Usar', exact=True).click()
                    expect(page.locator('#toast')).to_have_text('1 artículos añadidos a tu compra')
                    page.locator('a[data-nav="summary"]').click()
                    expect(page.get_by_role('heading', name='Hola, Alex')).to_be_visible()
                    expect(page.locator('#shopping-notice').get_by_role('link', name='Ver mi compra', exact=True)).to_be_visible()
                    page.goto(BASE + '#nutrition')
                    page.locator('#new-record').click()
                    page.get_by_label("Título", exact=True).fill("Desayuno con energía")
                    page.get_by_label("Alimento", exact=True).fill("Avena con yogur")
                    page.get_by_label("Cantidad (g)", exact=True).fill("250")
                    page.get_by_label("Calorías (kcal)", exact=True).fill("160")
                    page.get_by_label("Proteínas (g)", exact=True).fill("9")
                    page.get_by_label("Carbohidratos (g)", exact=True).fill("22")
                    page.get_by_label("Grasas (g)", exact=True).fill("4")
                    page.locator('#editor-form [type=submit]').click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Desayuno con energía")
                    ).to_be_visible()
                    page.get_by_role('button', name='Guardar Desayuno con energía como favorito').click()
                    expect(page.locator('#toast')).to_have_text('Guardado como favorito')
                    page.locator('.advanced-tools > summary').click()
                    page.get_by_role('button', name='☆ Favoritos', exact=True).click()
                    page.get_by_role('button', name='Usar', exact=True).click()
                    page.get_by_label('Título', exact=True).fill('Desayuno repetido')
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.locator('#main').get_by_role('heading', name='Desayuno repetido')).to_be_visible()
                    page.get_by_role("button", name="Objetivos", exact=True).click()
                    expect(page.locator("#main .record-card .eyebrow").first).to_have_text("Objetivos diarios")
                    page.locator(".record-card").first.get_by_role("button", name="Editar", exact=True).click()
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.get_by_role("dialog")).not_to_be_visible()
                    page.goto(BASE + '#workouts')
                    page.locator('#new-record').click()
                    page.get_by_label("Título", exact=True).fill("Fuerza · Tren superior")
                    page.get_by_label("Nombre", exact=True).fill("Remo con mancuernas")
                    page.get_by_label("Carga (kg)", exact=True).fill("12")
                    page.locator('#editor-form [type=submit]').click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Fuerza · Tren superior")
                    ).to_be_visible()
                    page.goto(BASE + '#calendar')
                    page.get_by_role("button", name="＋ Crear evento").click()
                    page.get_by_label("Título", exact=True).fill("Paseo al aire libre")
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.get_by_role("dialog")).not_to_be_visible()
                    page.goto(BASE + '#workouts')
                    page.get_by_role("button", name="Rutinas", exact=True).click()
                    if page.locator('.excel-tools').get_attribute('open') is None:
                        page.locator('.excel-tools > summary').click()
                    with page.expect_download() as routine_download:
                        page.get_by_role('button', name='Descargar plantilla', exact=True).click()
                    routine_file = Path(temporary) / routine_download.value.suggested_filename
                    routine_download.value.save_as(routine_file)
                    if page.locator('.excel-tools').get_attribute('open') is None:
                        page.locator('.excel-tools > summary').click()
                    page.get_by_role('button', name='Subir Excel', exact=True).click()
                    expect(page.get_by_role('button', name='Guardar importación')).to_be_disabled()
                    page.locator('#excel-file').set_input_files(routine_file)
                    page.get_by_role('button', name='Revisar archivo', exact=True).click()
                    expect(page.locator('#excel-preview')).to_contain_text('Sentadilla')
                    page.get_by_role('button', name='Guardar importación', exact=True).click()
                    expect(page.get_by_role('dialog')).not_to_be_visible()
                    expect(page.locator('#main').get_by_role('heading', name='Mi rutina', exact=True)).to_be_visible()
                    page.locator('#new-record').click()
                    page.get_by_label("Título", exact=True).fill("Rutina personal")
                    page.get_by_label("Nombre", exact=True).fill("Sentadilla")
                    page.locator('#editor-form [type=submit]').click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Rutina personal")
                    ).to_be_visible()
                    if page.locator('.excel-tools').get_attribute('open') is None:
                        page.locator('.excel-tools > summary').click()
                    page.get_by_role('button', name='Subir Excel', exact=True).click()
                    with page.expect_download() as series_download:
                        page.get_by_role('button', name='Descargar plantilla por series', exact=True).click()
                    series_file = Path(temporary) / 'registro-sesiones.xlsm'
                    series_download.value.save_as(series_file)
                    page.get_by_label('Nombre de la rutina', exact=True).fill('Histórico por series')
                    page.locator('#excel-file').set_input_files(series_file)
                    page.get_by_role('button', name='Revisar archivo', exact=True).click()
                    expect(page.locator('#excel-preview')).to_contain_text('1 sesión registrada')
                    page.get_by_label('Día 1 del Excel', exact=True).select_option('6')
                    page.locator('#excel-preview').scroll_into_view_if_needed()
                    page.screenshot(path=str(ARTIFACTS / 'training-import-desktop.png'), animations='disabled')
                    page.get_by_role('button', name='Guardar importación', exact=True).click()
                    expect(page.get_by_role('dialog')).not_to_be_visible()
                    imported = page.locator('.record-card').filter(has=page.get_by_role('heading', name='Histórico por series', exact=False))
                    expect(imported).to_contain_text('Sin fecha')
                    expect(imported).to_contain_text('S2: 20 kg × 10')
                    imported.get_by_role('button', name='Editar', exact=True).click()
                    expect(page.get_by_label('Registrar peso y repeticiones por serie')).to_be_checked()
                    page.get_by_role('group', name='Serie 2', exact=True).get_by_label('Peso (kg)', exact=True).fill('22.5')
                    page.get_by_role('group', name='Serie 2', exact=True).get_by_label('Repeticiones de la serie', exact=True).fill('9')
                    page.set_viewport_size({'width': 390, 'height': 844})
                    page.get_by_role('group', name='Serie 2', exact=True).scroll_into_view_if_needed()
                    assert_responsive_layout(page, 'individual series on mobile')
                    page.screenshot(path=str(ARTIFACTS / 'training-series-mobile.png'), animations='disabled')
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.get_by_role('dialog')).not_to_be_visible()
                    expect(imported).to_contain_text('S2: 22,5 kg × 9')
                    expect(imported).to_contain_text('622,5 kg de volumen')
                    page.set_viewport_size({'width': 1440, 'height': 1100})
                    page.goto(BASE + '#nutrition')
                    page.get_by_role("button", name="Plan semanal", exact=True).click()
                    page.locator('#new-record').click()
                    page.get_by_label("Título", exact=True).fill("Mi semana equilibrada")
                    page.get_by_label("Alimento", exact=True).fill("Yogur")
                    page.locator('#editor-form [type=submit]').click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Mi semana equilibrada")
                    ).to_be_visible()
                    if page.locator('.excel-tools').get_attribute('open') is None:
                        page.locator('.excel-tools > summary').click()
                    with page.expect_download() as diet_download:
                        page.get_by_role('button', name='Descargar plantilla', exact=True).click()
                    diet_file = Path(temporary) / diet_download.value.suggested_filename
                    diet_download.value.save_as(diet_file)
                    page.get_by_role("button", name="Subir Excel", exact=True).click()
                    page.locator('#excel-file').set_input_files({
                        'name': 'archivo-invalido.xlsx', 'mimeType': 'application/octet-stream', 'buffer': b'not an Excel file',
                    })
                    page.get_by_role('button', name='Revisar archivo', exact=True).click()
                    expect(page.locator('#editor-error')).to_contain_text('No es un archivo Excel válido')
                    expect(page.get_by_role('button', name='Guardar importación')).to_be_disabled()
                    page.locator("#excel-file").set_input_files(diet_file)
                    page.get_by_role("button", name="Revisar archivo").click()
                    expect(page.locator("#excel-preview")).to_contain_text("filas válidas")
                    revised_diet_file = Path(temporary) / 'mi-dieta-revisada.xlsx'
                    revised_diet_file.write_bytes(diet_file.read_bytes())
                    page.locator('#excel-file').set_input_files(revised_diet_file)
                    expect(page.get_by_role('button', name='Guardar importación')).to_be_disabled()
                    expect(page.locator('#excel-preview')).not_to_contain_text('filas válidas')
                    page.get_by_role('button', name='Revisar archivo', exact=True).click()
                    expect(page.locator('#excel-preview')).to_contain_text('660 kcal')
                    page.get_by_role("button", name="Guardar importación", exact=True).click()
                    expect(page.get_by_role("dialog")).not_to_be_visible()
                    expect(page.locator("#main").get_by_role("heading", name="Mi plan semanal")).to_be_visible()
                    page.locator('.advanced-tools > summary').click()
                    page.get_by_role('button', name='Copiar semana', exact=True).click()
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.get_by_role('dialog')).not_to_be_visible()
                    page.goto(BASE + '#reminders')
                    page.locator('#new-record').click()
                    page.get_by_label('Título', exact=True).fill('Beber agua')
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.locator('#main').get_by_role('heading', name='Beber agua')).to_be_visible()
                    page.evaluate("""async () => {
                        const {api} = await import('/static/js/api.js');
                        const {dateToday, toISO} = await import('/static/js/forms.js');
                        for (let offset = 0; offset < 4; offset++) {
                            const date = new Date(dateToday() + 'T12:00:00Z');
                            date.setUTCDate(date.getUTCDate() + offset);
                            const iso = date.toISOString().slice(0, 10);
                            await api('/tasks', {method:'POST', body:{title:'Pendiente del día ' + offset, due_date:iso}});
                            await api('/reminders', {method:'POST', body:{title:'Aviso del día ' + offset, remind_at:toISO(iso + 'T09:30'), repeat:'none', enabled:true}});
                        }
                    }""")
                    page.goto(BASE + '#summary')
                    upcoming = page.locator('#upcoming-panel')
                    expect(upcoming.locator('.upcoming-day')).to_have_count(3)
                    for offset in range(3):
                        group = upcoming.locator(f'[data-upcoming-day="{offset}"]')
                        expect(group).to_contain_text('Pendiente del día ' + str(offset))
                        expect(group).to_contain_text('Aviso del día ' + str(offset))
                    expect(upcoming).not_to_contain_text('del día 3')
                    upcoming.get_by_role('checkbox', name='Completar Pendiente del día 0', exact=True).check()
                    expect(upcoming).not_to_contain_text('Pendiente del día 0')
                    page.get_by_role('button', name='Mañana', exact=True).click()
                    upcoming.get_by_role('button', name='Editar recordatorio Aviso del día 1', exact=True).click()
                    page.get_by_label('Título', exact=True).fill('Aviso de mañana actualizado')
                    page.locator('#editor-form [type=submit]').click()
                    expect(page.get_by_role('dialog')).not_to_be_visible()
                    expect(upcoming).to_contain_text('Aviso de mañana actualizado')
                    upcoming.scroll_into_view_if_needed()
                    page.screenshot(path=str(ARTIFACTS / 'upcoming-desktop.png'), animations='disabled')
                    for route in [
                        "training", "workouts", "routine", "progress", "limitations",
                        "nutrition", "nutrition/goals", "diet", "foods", "food-preferences",
                        "planning", "tasks", "shopping", "calendar", "reminders", "plan", "settings", "summary",
                    ]:
                        page.goto(BASE + "/#" + route)
                        expect(page.locator("#main h1")).to_be_visible()
                        expect(page.locator(".loading-state")).not_to_be_visible()
                    page.evaluate("""async () => {
                        const {api} = await import('/static/js/api.js');
                        for (let i = 0; i < 51; i++) await api('/shopping', {method:'POST', body:{title:'Artículo de prueba ' + i}});
                    }""")
                    page.goto(BASE + '#shopping')
                    expect(page.locator('#shopping-pending-grid .record-card')).to_have_count(50)
                    page.get_by_role('button', name='Cargar más artículos', exact=True).click()
                    expect(page.locator('#shopping-pending-grid .record-card')).to_have_count(52)
                    page.get_by_text('Buscar y filtrar', exact=True).click()
                    page.get_by_label('Buscar por nombre').fill('Artículo de prueba 50')
                    page.get_by_role('button', name='Aplicar filtros', exact=True).click()
                    expect(page.locator('#shopping-pending-grid .record-card')).to_have_count(1)
                    page.goto(BASE + '#summary')
                    page.reload()
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    expect(
                        page.locator("#main").get_by_role("heading",name="Tu alimentación de hoy",exact=True)
                    ).to_be_visible()
                    page.screenshot(
                        path=str(ARTIFACTS / "dashboard-desktop.png"), full_page=True, animations="disabled"
                    )
                    page.locator("#theme-toggle").click()
                    expect(page.locator("html")).to_have_attribute("data-bs-theme", "dark")
                    page.screenshot(
                        path=str(ARTIFACTS / "dashboard-dark.png"), full_page=True, animations="disabled"
                    )
                    page.set_viewport_size({"width": 390, "height": 844})
                    expect(page.locator('#mobile-navigation')).to_be_visible()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
                        "Horizontal overflow on mobile"
                    )
                    page.screenshot(
                        path=str(ARTIFACTS / "dashboard-mobile.png"), full_page=True, animations="disabled"
                    )
                    for mobile_route in ['plan', 'calendar', 'shopping', 'settings']:
                        page.goto(BASE + '#' + mobile_route)
                        expect(page.locator('#main h1')).to_be_visible()
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), mobile_route
                    page.goto(BASE + '#summary')
                    page.locator('#mobile-navigation a[data-mobile-nav="settings"]').click()
                    page.get_by_role('tab',name='Aplicación',exact=False).click()
                    page.locator('#settings-theme-toggle').click()
                    page.locator('#mobile-navigation a[data-mobile-nav="summary"]').click()
                    expect(page.locator('html')).to_have_attribute('data-bs-theme', 'light')
                    page.screenshot(path=str(ARTIFACTS / 'dashboard-mobile-light.png'), full_page=True, animations='disabled')
                    page.locator('#mobile-navigation a[data-mobile-nav="planning"]').click()
                    expect(page.locator("#main h1")).to_have_text("Organización")
                    expect(page.locator("#organization-overview")).to_be_visible()
                    page.goto(BASE + "#tasks")
                    task_card = page.locator('.record-card').filter(has=page.get_by_role('heading', name='Preparar comidas saludables', exact=True))
                    task_card.get_by_label('Estado de Preparar comidas saludables', exact=True).select_option('done')
                    expect(page.locator('[data-task-column="done"]')).to_contain_text('Preparar comidas saludables')
                    page.keyboard.press("Tab")
                    assert page.evaluate("document.activeElement !== document.body"), "Keyboard focus missing"
                    page.locator('#mobile-navigation a[data-mobile-nav="settings"]').click()
                    page.get_by_role('tab',name='Mi cuenta',exact=False).click()
                    page.locator('#settings-logout').click()
                    expect(page.locator('#main')).to_be_empty()
                    expect(page.get_by_role("heading", name="Qué bien verte de nuevo")).to_be_visible()
                    page.get_by_role("button", name="He olvidado mi contraseña").click()
                    page.locator("#reset-email").fill(BROWSER_QA_EMAIL)
                    page.get_by_role("button", name="Enviar instrucciones").click()
                    expect(page.get_by_role("heading", name="Crea una nueva contraseña")).to_be_visible()
                    page.get_by_label("Nueva contraseña", exact=True).fill("new-strong-browser-password")
                    page.get_by_role("button", name="Guardar nueva contraseña").click()
                    expect(page.get_by_role("heading", name="Contraseña actualizada")).to_be_visible()
                    page.locator("#auth-email").fill(BROWSER_QA_EMAIL)
                    page.get_by_label("Contraseña", exact=True).fill("new-strong-browser-password")
                    page.get_by_role("button", name="Entrar en FitLife").click()
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    page.set_viewport_size({'width': 1440, 'height': 1100})
                    guided_diary_review(page)
                    responsive_design_review(page)
                    page.goto(BASE + '#settings')
                    page.get_by_role('tab', name='Mis datos', exact=False).click()
                    page.locator('[name="backup-password"]').fill('private-backup-password')
                    with page.expect_download() as download_info:
                        page.get_by_role('button', name='Descargar copia cifrada').click()
                    path = download_info.value.path()
                    assert b'Desayuno' not in path.read_bytes()
                    page.locator('#backup-file').set_input_files(path)
                    page.locator('[name="restore-password"]').fill('private-backup-password')
                    page.get_by_role('button', name='Restaurar datos', exact=True).click()
                    expect(page.locator('#data-result')).to_contain_text('0 registros restaurados')
                    page.locator('[name="offline-password"]').fill('private-offline-password')
                    page.get_by_role('button', name='Guardar resumen sin conexión').click()
                    expect(page.locator('#data-result')).to_have_text('Resumen cifrado guardado en este dispositivo.')
                    stored = page.evaluate('localStorage.getItem("fitlife-offline")')
                    assert 'Desayuno' not in stored
                    page.evaluate('navigator.serviceWorker.ready')
                    cached = page.evaluate('async () => (await Promise.all((await caches.keys()).map(async key => (await (await caches.open(key)).keys()).map(r => r.url)))).flat()')
                    assert not any('/api/' in url for url in cached), 'Private API responses were cached'
                    page.context.set_offline(True)
                    page.goto(BASE + '/?offline-test=1')
                    expect(page.get_by_role('heading', name='Tu resumen privado')).to_be_visible()
                    page.get_by_label('Contraseña del resumen').fill('wrong-password')
                    page.get_by_role('button', name='Abrir resumen', exact=True).click()
                    expect(page.locator('#offline-error')).to_contain_text('Contraseña incorrecta')
                    page.get_by_label('Contraseña del resumen').fill('private-offline-password')
                    page.get_by_role('button', name='Abrir resumen', exact=True).click()
                    expect(page.locator('#offline-content')).to_contain_text('Desayuno con energía')
                    page.get_by_role('button', name='Bloquear resumen').click()
                    expect(page.locator('#offline-content')).to_be_hidden()
                    page.context.set_offline(False)
                    page.goto(BASE + "/docs")
                    expect(page.locator(".swagger-ui")).to_be_visible()
                    expect(page.locator(".info .title")).to_contain_text("FitLife")
                    # A native post-save failure must not turn a committed write into an API failure.
                    native_hook = page.evaluate("""async () => {
                        const {api}=await import('/static/js/api.js');
                        const original=window.fetch, calls=[];
                        window.fetch=async()=>new Response(JSON.stringify({saved:true}),{status:201,headers:{'Content-Type':'application/json'}});
                        window.fitlifeAfterWrite=async path=>{calls.push(path);throw new Error('native scheduling failed')};
                        try {const result=await api('/tasks',{method:'POST',body:{title:'test'}});await api('/tasks');return {result,calls};}
                        finally {window.fetch=original;delete window.fitlifeAfterWrite;}
                    }""")
                    assert native_hook == {'result':{'saved':True},'calls':['/tasks']}
                    # Android downloads must work with connect-src self, without fetching blob URLs.
                    page.evaluate("() => {window.nativeProof = null; window.FitLifeDocuments = {syncReminders:()=>{},saveDownload:(name,type,data)=>window.nativeProof={name,type,data}};}")
                    page.evaluate((ROOT / 'android-offline/app/src/main/assets/mobile-downloads.js').read_text())
                    page.evaluate("() => {const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['Prueba privada Android'],{type:'text/plain'}));a.download='proof.txt';a.click();}")
                    page.wait_for_function('() => window.nativeProof !== null')
                    assert page.evaluate('window.nativeProof.name') == 'proof.txt'
                    assert page.evaluate('atob(window.nativeProof.data)') == 'Prueba privada Android'
                    assert not errors, errors
                    browser.close()
                    print(
                        "Browser smoke passed: goals, habits, favorites, copy week, filters, reminders, encrypted backups, offline unlock, password changes and recovery, Excel, shopping, CRUD, calendar, themes/mobile/keyboard."
                    )
            finally:
                server.terminate()
                server.wait(timeout=10)


if __name__ == "__main__":
    main()
