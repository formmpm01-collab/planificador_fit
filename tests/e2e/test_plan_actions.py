"""Plan actions use the selected day, real files and only the food rows the user needs."""
import pytest
from openpyxl import load_workbook
from playwright.sync_api import expect


def test_routine_header_starts_selected_day_and_resumes(browser_page, live_app, live_api):
    page = browser_page
    plan = live_api.get('/api/routine').json()['items'][0]
    page.goto(live_app + '/#routine')
    panel = page.locator('.guided-intro')
    expect(panel).to_be_visible()
    expect(panel.get_by_label('Rutina para entrenar', exact=True)).to_have_value(plan['id'], timeout=1500)
    panel.get_by_role('button', name='Iniciar entrenamiento', exact=True).press('Enter')
    expect(page.locator('#guided-session')).to_be_visible()
    first = page.url
    page.get_by_role('link', name='Volver a mis rutinas').click()
    panel.get_by_role('button', name='Continuar entrenamiento', exact=True).click()
    expect(page).to_have_url(first)
    page.get_by_role('link', name='Volver a mis rutinas').click()
    page.locator('[data-start-routine]').first.click()
    expect(page).to_have_url(first)
    assert len(live_api.get('/api/training-sessions').json()['items']) == 1


def test_history_gives_the_whole_row_to_activity(browser_page, live_app):
    page = browser_page
    page.goto(live_app + '/#workouts')
    activity = page.locator('.training-activity')
    expect(activity).to_be_visible()
    expect(page.locator('.guided-intro')).to_have_count(0, timeout=1000)
    assert activity.bounding_box()['width'] >= .95 * page.locator('.training-workspace').bounding_box()['width']
    expect(page.locator('#new-record')).to_be_visible()


def test_saved_food_reuses_blank_row_and_preserves_partial_input(browser_page, live_api):
    food = live_api.post('/api/foods', json={
        'name': 'Nueces', 'calories': 650, 'protein': 15, 'carbs': 14, 'fat': 65, 'estimated': True,
    })
    food.raise_for_status()
    page = browser_page
    page.get_by_role('button', name='Registrar desayuno', exact=True).click()
    choice = page.locator('[name=food_choice]')
    rows = page.locator('#ingredients .ingredient-row')
    choice.select_option(label='Nueces')
    expect(rows).to_have_count(1, timeout=1000)
    expect(rows.first.locator('[name=name]')).to_have_value('Nueces')
    expect(rows.first.locator('[name=estimated]')).to_be_checked()
    expect(rows.first.locator('[name=grams]')).to_be_focused()
    page.get_by_role('button', name='+ Añadir alimento', exact=True).click()
    rows.last.locator('[name=grams]').fill('40')
    choice.select_option(label='Nueces')
    expect(rows).to_have_count(3)
    expect(rows.nth(1).locator('[name=grams]')).to_have_value('40')
    rows.nth(1).get_by_role('button', name='Quitar').click()
    page.locator('#editor-form [type=submit]').click()
    expect(page.locator('#editor')).not_to_be_visible()
    logged = live_api.get('/api/summary/today').json()['nutrition']['meals']
    assert any(m['title'] == 'Desayuno' and m['totals']['calories'] == 1300 for m in logged)


@pytest.mark.parametrize('route,kind', [('routine', 'rutina'), ('diet', 'dieta')])
def test_excel_template_can_be_opened(browser_page, live_app, tmp_path, route, kind):
    page = browser_page
    page.goto(live_app + '/#' + route)
    page.locator('.excel-tools > summary').click()
    with page.expect_download() as waiting:
        page.locator('[data-excel-template]').click()
    file = waiting.value
    assert file.suggested_filename == kind + '-fitlife.xlsx'
    path = tmp_path / file.suggested_filename
    file.save_as(path)
    book = load_workbook(path, read_only=True)
    try:
        assert book.active.max_row > 0
    finally:
        book.close()


def test_mobile_history_keeps_decimal_volume_together(browser_page, live_app):
    page = browser_page
    page.route('**/api/progress/stats', lambda route: route.fulfill(json={
        'sessions': 14, 'minutes': 598, 'volume_kg': 36425.5,
    }))
    page.goto(live_app + '/#workouts')
    volume = page.locator('.training-activity-values dd strong').last
    expect(volume).to_have_text('36.425,5')
    for width in (390, 320, 430):
        page.set_viewport_size({'width': width, 'height': 844})
        assert volume.evaluate('''item => {
          const range = document.createRange();
          range.selectNodeContents(item);
          return range.getClientRects().length === 1 && item.scrollWidth <= item.clientWidth + 1;
        }''')
