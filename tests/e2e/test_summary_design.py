import pytest
from playwright.sync_api import expect


@pytest.fixture
def delayed_summary_page(monkeypatch, quality_browser, request):
    """Keep the old weather header visible while the next dashboard is loading."""
    original = quality_browser.new_context

    def new_context(*args, **kwargs):
        context = original(*args, **{**kwargs, 'color_scheme': request.param})
        context.add_init_script("""(() => {
            const original = window.fetch;
            window.fetch = async (...args) => {
                const response = await original(...args);
                if (String(args[0]) === '/api/summary/today') {
                    await new Promise(resolve => setTimeout(resolve, 600));
                }
                return response;
            };
        })();""")
        return context

    monkeypatch.setattr(quality_browser, 'new_context', new_context)
    return request.getfixturevalue('browser_page')


@pytest.mark.parametrize('theme', ['dark', 'light'])
def test_bento_summary_is_compact_and_uses_real_nutrition(browser_page, live_app, live_api, theme, summary_view):
    page = browser_page
    today = page.evaluate("async()=>{const {dateToday}=await import('/static/js/forms.js');return dateToday();}")
    body = {'date': today, 'calories': 2400, 'protein': 160, 'carbs': 280, 'fat': 70}
    response = live_api.post('/api/nutrition/goals', json=body)
    if response.status_code == 409:
        goal = next(g for g in live_api.get('/api/nutrition/goals').json()['items'] if g['date'] == today)
        response = live_api.put('/api/nutrition/goals/' + goal['id'], json=body,
                                headers={'If-Match': str(goal['version'])})
    response.raise_for_status()
    page.set_viewport_size({'width': 1920, 'height': 1080})
    summary_view(page, theme=theme)
    expect(page.locator('.nutrition-ring')).to_contain_text('2400')
    expect(page.locator('.macro-protein')).to_contain_text('160')
    expect(page.locator('.macro-carbs')).to_contain_text('280')
    expect(page.locator('.macro-fat')).to_contain_text('70')
    expect(page.get_by_role('button', name='Crear tarea rápida', exact=True)).to_be_visible()
    cards = page.locator('.summary-health > .panel')
    assert cards.first.bounding_box()['height'] <= 1080 * .5
    habits = page.locator('.daily-habits').bounding_box()
    agenda = page.locator('.summary-agenda').bounding_box()
    assert abs(habits['y'] - agenda['y']) < 2
    assert agenda['x'] > habits['x']
    assert page.evaluate('document.documentElement.scrollHeight <= innerHeight+1')
    page.screenshot(path=f'artifacts/quality/1.7.4-summary-1920-{theme}.png')


def test_breakfast_shortcut_opens_an_editable_meal_without_saving(browser_page, live_app, live_api, summary_view):
    page = browser_page
    before = len(live_api.get('/api/nutrition').json()['items'])
    summary_view(page)
    page.get_by_role('button', name='Registrar desayuno', exact=True).click()
    expect(page.get_by_role('dialog')).to_be_visible()
    expect(page.get_by_label('Título', exact=True)).to_have_value('Desayuno')
    page.get_by_role('button', name='Cancelar', exact=True).click()
    assert len(live_api.get('/api/nutrition').json()['items']) == before


@pytest.mark.parametrize('delayed_summary_page', ['light', 'dark'], indirect=True)
def test_light_summary_keeps_navigation_and_weather_text_readable(delayed_summary_page, live_app, summary_view):
    page = delayed_summary_page
    page.set_viewport_size({'width': 1440, 'height': 900})
    summary_view(page, theme='light')
    page.locator('#weather-menu > summary').click()
    expect(page.locator('#weather-result')).to_contain_text('Tu día empieza aquí')
    colors = page.evaluate("""()=>['#sidebar .brand','#sidebar .wellness-note strong'].map(s=>getComputedStyle(document.querySelector(s)).color)""")
    assert all(color != 'rgb(255, 255, 255)' for color in colors)
    expect(page.locator('.weather-placeholder p')).to_be_visible()
    assert page.locator('#weather-panel').evaluate('(element)=>getComputedStyle(element).backgroundImage') != 'none'

    page.reload()
    expect(page.locator('#summary-dashboard')).to_be_visible()
    expect(page.locator('html')).to_have_attribute('data-bs-theme', 'light')
    expect(page.locator('#sidebar .brand')).to_have_css('color', colors[0])
