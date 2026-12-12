"""Desktop browser journeys for the five published fictional accounts."""
from pathlib import Path
from playwright.sync_api import expect

ROUTES = ['summary','workouts','routine','progress','limitations','nutrition','diet','foods',
          'nutrition/goals','food-preferences','tasks','shopping','reminders','calendar','settings']


def sign_in(page, origin, auth):
    page.goto(origin)
    page.locator('#auth-email').fill(auth['email'])
    page.get_by_label('Contraseña', exact=True).fill(auth['password'])
    page.get_by_role('button', name='Entrar en FitLife', exact=False).click()
    expect(page.locator('#shell')).to_be_visible()


def browse(page, origin, auth, output):
    errors = []
    page.on('pageerror', lambda error: errors.append(type(error).__name__))
    sign_in(page, origin, auth)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for theme in ['light','dark']:
        page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}', theme)
        for route in ROUTES:
            page.goto(origin + '/#' + route)
            expect(page.locator('#main h1')).to_be_visible()
            expect(page.locator('#main')).not_to_contain_text('No se pudo completar')
            expect(page.locator('#main h1')).not_to_have_text('No hemos podido cargar esta vista')
            expect(page.locator('html')).to_have_attribute('data-bs-theme',theme)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), route
        page.screenshot(path=str(output / (theme + '.png')), animations='disabled')
    page.goto(origin + '/#settings')
    for name in ['Metas y hábitos','Mi cuenta','Mis datos','Aplicación']:
        page.get_by_role('tab', name=name, exact=False).click()
        expect(page.get_by_role('tabpanel')).to_be_visible()
    page.goto(origin + '/#tasks')
    card = page.locator('[data-board-task]').first
    title = card.locator('h3').inner_text()
    card.get_by_label('Estado de ' + title, exact=True).select_option('done')
    expect(page.locator('[data-task-column="done"]')).to_contain_text(title)
    page.reload()
    expect(page.locator('[data-task-column="done"]')).to_contain_text(title)
    page.goto(origin + '/#shopping')
    with page.expect_download() as downloaded:
        page.get_by_role('button', name='Descargar lista', exact=True).click()
    text = Path(downloaded.value.path()).read_text()
    assert text.strip()
    page.goto(origin + '/#summary')
    if page.locator('#assistant-panel').get_attribute('open') is None:
        page.get_by_role('button',name='Abrir asistente',exact=True).click()
    expect(page.locator('#assistant-status')).to_contain_text('3 de 3')
    expect(page.get_by_role('button', name='Enviar pregunta', exact=True)).to_be_disabled()
    page.goto(origin + '/#settings')
    page.get_by_role('tab', name='Mi cuenta', exact=False).click()
    page.locator('#settings-logout').click()
    expect(page.locator('#auth-email')).to_be_visible()
    expect(page.locator('#shell')).to_be_hidden()
    assert not errors, errors
    return {'routes':ROUTES, 'themes':['light','dark'], 'javascript_errors':0,
            'task_status_saved_after_reload':True, 'shopping_download':True,
            'assistant_unconfigured':True,'logout_clears_private_view':True}
