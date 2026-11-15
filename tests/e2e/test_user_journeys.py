"""Real browser actions through the SPA and migrated local backend."""
import pytest
from playwright.sync_api import expect


def test_guided_workout_saved_from_browser_and_visible_after_reload(browser_page, live_app):
    page = browser_page
    page.goto(live_app + '/#routine')
    card = page.locator('.record-card').filter(has=page.get_by_role('heading', name='Rutina TFM', exact=True))
    card.get_by_role('button', name='Iniciar entrenamiento', exact=False).first.click()
    expect(page.locator('#next-exercise-name')).to_have_text('Sentadilla demo')
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    series = page.locator('.session-exercise:visible .live-set').first
    series.get_by_label('Peso (kg)', exact=True).fill('25')
    series.get_by_label('Repeticiones', exact=True).fill('8')
    page.get_by_role('button', name='Guardar y siguiente ejercicio', exact=False).click()
    expect(page.locator('#next-exercise-name')).to_have_text('Remo demo')
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    second = page.locator('.session-exercise:visible .live-set').first
    second.get_by_label('Peso (kg)', exact=True).fill('12')
    second.get_by_label('Repeticiones', exact=True).fill('10')
    page.get_by_role('button', name='Ejercicio anterior', exact=False).click()
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    expect(page.locator('.session-exercise:visible .live-set').first.get_by_label('Peso (kg)', exact=True)).to_have_value('25')
    page.get_by_role('button', name='Guardar y siguiente ejercicio', exact=False).click()
    page.get_by_role('button', name='Empezar ejercicio', exact=True).click()
    page.get_by_role('button', name='Guardar y revisar entrenamiento', exact=False).click()
    page.get_by_role('button', name='Finalizar entrenamiento', exact=True).click()
    expect(page.locator('#guided-session')).to_have_count(0)
    page.goto(live_app + '/#workouts')
    expect(page.get_by_role('heading', name='Rutina TFM', exact=True)).to_be_visible()
    page.reload()
    expect(page.get_by_role('heading', name='Rutina TFM', exact=True)).to_be_visible()


def test_task_creation_and_state_survive_a_browser_reload(browser_page, live_app):
    page = browser_page
    page.goto(live_app + '/#tasks')
    page.get_by_role('button', name='＋ Añadir', exact=True).click()
    page.get_by_label('Título', exact=True).fill('Entrega TFM E2E')
    page.get_by_label('Prioridad', exact=True).select_option('high')
    page.get_by_role('button', name='Guardar cambios', exact=True).click()
    card = page.locator('[data-board-task]').filter(has=page.get_by_role('heading', name='Entrega TFM E2E', exact=True))
    expect(card).to_be_visible()
    card.get_by_label('Estado de Entrega TFM E2E', exact=True).select_option('in_progress')
    expect(page.locator('[data-task-column="in_progress"]')).to_contain_text('Entrega TFM E2E')
    page.reload()
    expect(page.locator('[data-task-column="in_progress"]')).to_contain_text('Entrega TFM E2E')


@pytest.mark.security
def test_html_in_a_task_stays_literal_in_the_browser(browser_page, live_app):
    page = browser_page
    title = '<img src=x onerror="window.e2eInjected=1">'
    page.goto(live_app + '/#tasks')
    page.get_by_role('button', name='＋ Añadir', exact=True).click()
    page.get_by_label('Título', exact=True).fill(title)
    page.get_by_role('button', name='Guardar cambios', exact=True).click()
    card = page.locator('[data-board-task]').filter(has=page.get_by_role('heading', name=title, exact=True))
    expect(card).to_be_visible()
    expect(card.locator('img')).to_have_count(0)
    assert page.evaluate('window.e2eInjected === undefined')


@pytest.mark.accessibility
@pytest.mark.parametrize('theme', ['light', 'dark'])
def test_mobile_navigation_keyboard_theme_and_form_labels(browser_page, live_app, theme):
    page = browser_page
    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(live_app + '/#settings')
    page.evaluate('(theme) => localStorage.setItem("fitlife-theme",theme)', theme)
    page.reload()
    page.get_by_role('tab', name='Aplicación', exact=False).click()
    toggle = page.locator('#settings-theme-toggle')
    toggle.focus()
    page.keyboard.press('Space')
    expect(page.locator('html')).to_have_attribute('data-bs-theme', 'dark' if theme == 'light' else 'light')
    nav = page.locator('#mobile-navigation')
    expect(nav).to_be_visible()
    expect(page.locator('#sidebar')).to_be_hidden()
    expect(nav.get_by_role('link')).to_have_count(4)
    for link in nav.get_by_role('link').all():
        rect = link.bounding_box()
        assert rect['width'] >= 44 and rect['height'] >= 44
    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
    expect(page.get_by_label('Nombre', exact=True)).to_be_visible()
    expect(page.get_by_label('Contraseña actual', exact=True)).to_be_visible()
    expect(page.locator('#main').get_by_label('Nueva contraseña', exact=True)).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')


@pytest.mark.security
def test_user_can_generate_offline_recovery_and_delete_own_account(browser_page, live_app):
    import uuid
    page = browser_page
    page.goto(live_app + '/#settings')
    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
    page.locator('#settings-logout').click()
    page.get_by_role('button', name='Crear una cuenta', exact=True).click()
    email = 'lifecycle-' + uuid.uuid4().hex[:10] + '@example.com'
    page.get_by_label('Tu nombre', exact=True).fill('Lifecycle QA')
    page.locator('#auth-email').fill(email)
    page.locator('#auth-password').fill('Lifecycle-Password-123')
    page.get_by_role('button', name='Crear mi cuenta', exact=False).click()
    page.goto(live_app + '/#settings')
    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
    page.get_by_label('Contraseña para generar el código', exact=True).fill('Lifecycle-Password-123')
    page.get_by_role('button', name='Generar código de recuperación', exact=True).click()
    expect(page.locator('#recovery-code-result')).to_be_visible()
    code = page.locator('#recovery-code-value').inner_text()
    assert len(code) >= 32
    assert page.evaluate("Object.keys(localStorage).every(k => !localStorage[k].includes(" + repr(code) + "))")
    page.locator('#settings-logout').click()
    page.get_by_role('button', name='He olvidado mi contraseña', exact=True).click()
    expect(page.locator('#code-recovery-form')).to_be_visible()
    page.get_by_label('Correo de la cuenta', exact=True).fill(email)
    page.get_by_label('Código guardado', exact=True).fill(code)
    page.get_by_label('Nueva contraseña de acceso', exact=True).fill('Lifecycle-New-Password-123')
    page.get_by_role('button', name='Volver a iniciar sesión', exact=True).click()
    expect(page.locator('#code-value')).to_have_value('')
    expect(page.locator('#code-password')).to_have_value('')
    page.get_by_role('button', name='Usar mi código de recuperación', exact=True).click()
    page.get_by_label('Correo de la cuenta', exact=True).fill(email)
    page.get_by_label('Código guardado', exact=True).fill(code)
    page.get_by_label('Nueva contraseña de acceso', exact=True).fill('Lifecycle-New-Password-123')
    page.get_by_role('button', name='Recuperar con mi código', exact=True).click()
    expect(page.locator('#auth-form')).to_be_visible()
    page.locator('#auth-email').fill(email)
    page.locator('#auth-password').fill('Lifecycle-New-Password-123')
    page.get_by_role('button', name='Entrar en FitLife', exact=False).click()
    page.goto(live_app + '/#settings')
    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
    page.get_by_label('Contraseña para eliminar la cuenta', exact=True).fill('Lifecycle-New-Password-123')
    page.get_by_label('Escribe ELIMINAR', exact=True).fill('ELIMINAR')
    page.get_by_role('button', name='Eliminar mi cuenta y sus datos', exact=True).click()
    expect(page.locator('#auth-screen')).to_be_visible()
    expect(page.locator('#main')).to_be_empty()


@pytest.mark.security
@pytest.mark.regression
def test_reset_link_can_submit_without_a_hidden_required_email(browser_page, live_app):
    page = browser_page
    page.goto(live_app + '/?reset-link-qa=1#reset/' + 'a'*64)
    expect(page.locator('#password-reset-form')).to_be_visible()
    page.get_by_label('Nueva contraseña', exact=True).fill('synthetic-new-password-123')
    with page.expect_response(lambda response: '/api/auth/password-reset/confirm' in response.url) as sent:
        page.get_by_role('button', name='Guardar nueva contraseña', exact=True).click()
    assert sent.value.status == 401  # A deliberately invalid link reaches the server and is rejected safely.
    expect(page.locator('#reset-error')).to_contain_text('válido')
