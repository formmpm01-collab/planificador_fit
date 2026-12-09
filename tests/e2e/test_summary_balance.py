import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,height',[(1440,900),(2560,1440)])
@pytest.mark.parametrize('theme',['light','dark'])
def test_week_sits_beside_greeting_and_training_uses_its_space(browser_page,live_app,live_api,width,height,theme):
    page=browser_page
    routine=live_api.post('/api/routine',json={'title':'Fuerza equilibrada','week_start':'2026-12-07','active':True,'days':[{'day':2,'exercises':[{'name':f'Ejercicio de equilibrio {i}','sets':3,'reps':10,'weight_kg':20,'rest_seconds':60} for i in range(5)]}]})
    routine.raise_for_status()
    page.set_viewport_size({'width':width,'height':height})
    page.evaluate('(theme)=>document.documentElement.dataset.bsTheme=theme',theme)
    page.goto(live_app+'/#summary')
    page.get_by_label('Rutina para entrenar',exact=True).select_option(routine.json()['id'])
    page.get_by_label('Día de la rutina',exact=True).select_option('2')
    greeting=page.locator('.summary-greeting').bounding_box()
    week=page.locator('#weekly-progress').bounding_box()
    assert week['x']>=greeting['x']+greeting['width']
    assert abs((week['y']+week['height']/2)-(greeting['y']+greeting['height']/2))<8
    expect(page.locator('.summary-top #weekly-progress')).to_be_visible()
    expect(page.locator('#summary-start-training')).to_be_in_viewport()
    last=page.locator('#summary-exercise-preview li').last.bounding_box()
    button=page.locator('#summary-start-training').bounding_box()
    assert 0<=button['y']-last['y']-last['height']<=35
    assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1')
    page.screenshot(path=f'artifacts/quality/1.7.4-balance-{width}-{theme}.png')
