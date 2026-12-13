"""Charts expose units, real calendar spacing and keyboard-accessible data."""
import pytest
from playwright.sync_api import expect


def clear_measurements(client):
    for row in client.get('/api/progress?limit=200').json()['items']:
        client.delete('/api/progress/' + row['id'], headers={'If-Match': str(row['version'])}).raise_for_status()


@pytest.mark.parametrize('width', [320, 390, 1440, 2560])
@pytest.mark.parametrize('theme', ['light', 'dark'])
def test_progress_charts_have_axes_and_accessible_values(browser_page, live_app, live_api, width, theme):
    clear_measurements(live_api)
    for day, weight in [('2026-10-13', 80), ('2026-10-14', 79.9), ('2026-12-12', 78.8)]:
        live_api.post('/api/progress', json={'date': day, 'weight_kg': weight}).raise_for_status()
    page = browser_page
    page.set_viewport_size({'width': width, 'height': 900})
    page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}', theme)
    page.goto(live_app + '/#progress')
    chart = page.get_by_role('region', name='Tu evolución de peso', exact=True)
    expect(chart).to_be_visible()
    expect(chart.locator('svg')).to_contain_text('Peso (kg)')
    expect(chart.locator('svg')).to_contain_text('Fecha del registro')
    expect(chart).to_contain_text('−1,2 kg')
    select = chart.get_by_label('Consultar medición', exact=True)
    select.focus()
    select.select_option(index=0)
    expect(chart.locator('output')).to_contain_text('80 kg')
    select.select_option(index=2)
    expect(chart.locator('output')).to_contain_text('78,8 kg')
    circles = chart.locator('[data-point-index]')
    positions = circles.evaluate_all('(nodes)=>nodes.map(n=>Number(n.getAttribute("cx")))')
    assert positions[1] - positions[0] < (positions[2] - positions[1]) / 10
    chart.get_by_text('Ver datos', exact=True).click()
    expect(chart.get_by_role('table')).to_contain_text('78,8')
    sessions = page.get_by_role('region', name='Constancia de entrenamiento', exact=True)
    expect(sessions.locator('svg')).to_contain_text('Sesiones')
    expect(sessions.locator('.chart-bar-value')).to_have_count(4)
    assert sessions.locator('svg').evaluate('node=>[...node.querySelectorAll(".chart-bar-value")].every((label,index)=>Number(label.getAttribute("y"))<Number(node.querySelectorAll(".chart-bar")[index].getAttribute("y")))')
    expect(page.get_by_role('region', name='Volumen de entrenamiento', exact=True).locator('svg')).to_contain_text('Volumen (kg)')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    assert chart.locator('svg').evaluate('(node)=>getComputedStyle(node.querySelector("text")).fontSize') == '12px'
    page.screenshot(path=f'artifacts/quality/progress-181-{width}-{theme}.png')


@pytest.mark.parametrize('values', [[], [80], [80, 80]])
def test_progress_charts_handle_empty_single_and_flat_series(browser_page, live_app, live_api, values):
    clear_measurements(live_api)
    for index, value in enumerate(values):
        live_api.post('/api/progress', json={'date': f'2026-12-{10+index}', 'weight_kg': value}).raise_for_status()
    page = browser_page
    page.goto(live_app + '/#progress')
    chart = page.get_by_role('region', name='Tu evolución de peso', exact=True)
    expect(chart).to_be_visible()
    if values:
        expect(chart.locator('[data-point-index]')).to_have_count(len(values))
        assert chart.locator('svg').evaluate('(node)=>!node.outerHTML.includes("NaN")&&!node.outerHTML.includes("Infinity")')
    else:
        expect(chart).to_contain_text('Añade tu primera medida')
