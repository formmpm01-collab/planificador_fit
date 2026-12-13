"""Training history should be scannable, factual and usable without a mouse."""
import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,height', [(320, 844), (390, 844), (1440, 900), (2560, 1440)])
@pytest.mark.parametrize('theme', ['light', 'dark'])
def test_training_history_shows_dates_metrics_and_keyboard_details(browser_page, live_app, live_api, width, height, theme):
    page = browser_page
    title = '<img src=x onerror="window.historyInjected=1"> Mi entrenamiento'
    row = live_api.post('/api/workouts', json={
        'title': title, 'occurred_at': '2026-10-25T01:30:00Z', 'duration_minutes': 45,
        'effort': 7, 'notes': 'Revisar la técnica del remo',
        'exercises': [{'name': 'Remo por series', 'set_details': [
            {'weight_kg': 20, 'reps': 8, 'duration_seconds': 40},
            {'weight_kg': None, 'reps': None, 'duration_seconds': None}]}],
    })
    row.raise_for_status()
    live_api.post('/api/workouts', json={'title': 'Registro sin fecha', 'exercises': []}).raise_for_status()
    stats = live_api.get('/api/progress/stats').json()
    page.set_viewport_size({'width': width, 'height': height})
    page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}', theme)
    page.goto(live_app + '/#workouts')
    expect(page.get_by_role('heading', name='Tu historial', exact=True)).to_be_visible()
    expect(page.get_by_role('region', name='Actividad de los últimos 28 días')).to_contain_text(str(stats['sessions']))
    card = page.locator('.workout-record').filter(has=page.get_by_role('heading', name=title, exact=True))
    card.scroll_into_view_if_needed()
    expect(card).to_contain_text('45 min')
    expect(card).to_contain_text('160 kg')
    expect(card).to_contain_text('1 ejercicio')
    expect(card.locator('.workout-date')).to_contain_text('25')
    expect(card.locator('img')).to_have_count(0)
    assert page.evaluate('window.historyInjected === undefined')
    summary = card.locator('.record-details > summary')
    summary.focus()
    summary.press('Enter')
    expect(card.get_by_role('button', name='Ver evolución', exact=True)).to_be_visible()
    expect(card).to_contain_text('S1: 20 kg × 8 · 40 s')
    expect(card).to_contain_text('S2: — kg × — · pendiente')
    expect(card).to_contain_text('Revisar la técnica del remo')
    card.get_by_role('button', name='Editar', exact=True).click()
    expect(page.get_by_role('dialog')).to_be_visible()
    page.get_by_role('button', name='Cancelar', exact=True).click()
    undated = page.locator('.workout-record').filter(has=page.get_by_role('heading', name='Registro sin fecha', exact=True))
    expect(undated).to_contain_text('Sin fecha')
    expect(undated).to_contain_text('Sin duración')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    if width >= 1180:
        assert page.evaluate('document.documentElement.scrollHeight <= innerHeight+1')
        assert page.locator('.workout-record').first.bounding_box()['width'] > 600


def test_training_activity_failure_does_not_block_manual_diary(browser_page, live_app):
    page = browser_page
    page.route('**/api/progress/stats', lambda route: route.fulfill(status=503, json={'error': 'unavailable'}))
    page.goto(live_app + '/#workouts')
    expect(page.get_by_role('heading', name='Tu historial', exact=True)).to_be_visible()
    expect(page.get_by_role('region', name='Actividad de los últimos 28 días')).to_contain_text('no está disponible')
    page.locator('#new-record').click()
    expect(page.get_by_role('dialog')).to_be_visible()
    page.get_by_role('button', name='Cancelar', exact=True).click()


def test_training_history_pagination_keeps_list_layout_and_count(browser_page, live_app, live_api):
    for number in range(53):
        live_api.post('/api/workouts', json={'title': f'Sesión paginada {number}', 'exercises': []}).raise_for_status()
    expected = len(live_api.get('/api/workouts?limit=200').json()['items'])
    page = browser_page
    page.goto(live_app + '/#workouts')
    expect(page.locator('.workout-record')).to_have_count(50)
    expect(page.locator('#training-record-count')).to_have_text('50 registros cargados')
    page.locator('#load-more').click()
    expect(page.locator('.workout-record')).to_have_count(expected)
    expect(page.locator('#training-record-count')).to_have_text(f'{expected} registros cargados')
