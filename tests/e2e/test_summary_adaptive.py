import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,height', [(1440,900),(2560,1440)])
def test_summary_uses_screen_and_shows_routine_and_progress_without_accordions(browser_page,live_app,live_api,width,height):
    page=browser_page
    result=live_api.post('/api/routine',json={
        'title':'Rutina compacta de cinco ejercicios','week_start':'2026-12-07','active':True,
        'days':[{'day':2,'exercises':[{'name':f'Ejercicio compacto {i}','sets':3,'reps':10,'weight_kg':20,'rest_seconds':60} for i in range(1,6)]}],
    })
    result.raise_for_status()
    page.set_viewport_size({'width':width,'height':height})
    page.evaluate("document.documentElement.dataset.bsTheme='dark'")
    page.goto(live_app+'/#summary')
    page.get_by_label('Rutina para entrenar',exact=True).select_option(result.json()['id'])
    page.get_by_label('Día de la rutina',exact=True).select_option('2')
    expect(page.get_by_text('Ejercicio compacto 5',exact=True)).to_be_in_viewport()
    expect(page.get_by_role('button',name='Iniciar entrenamiento',exact=True)).to_be_in_viewport()
    expect(page.locator('.summary-exercises details,details.summary-exercises')).to_have_count(0)
    expect(page.locator('#weekly-progress .goal-grid')).to_be_visible()
    expect(page.locator('#weekly-progress')).not_to_have_js_property('tagName','DETAILS')
    rect=page.locator('#summary-dashboard').bounding_box()
    main=page.locator('#main').bounding_box()
    assert rect['width'] >= main['width']-50
    assert abs(rect['y']+rect['height']-height) <= 35
    assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1')
    assert page.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(13, 20, 38)'
    page.screenshot(path=f'artifacts/quality/1.7.4-adaptive-{width}.png')
