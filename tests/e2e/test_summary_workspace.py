import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,height',[(1440,900),(2560,1440),(390,844)])
def test_header_weather_drawer_and_brief_progress(browser_page,live_app,width,height):
    page=browser_page
    page.set_viewport_size({'width':width,'height':height})
    page.goto(live_app+'/#summary')
    expect(page.locator('.topbar #weather-menu')).to_be_visible()
    expect(page.locator('.summary-top #weather-panel')).to_have_count(0)
    expect(page.locator('#assistant-panel')).not_to_have_attribute('open','')
    expect(page.locator('#weekly-progress .goal-grid')).to_be_visible()
    expect(page.locator('#weekly-progress .goal-grid')).to_have_css('background-color','rgba(0, 0, 0, 0)')
    before=page.locator('.summary-health').bounding_box()
    page.get_by_role('button',name='Abrir asistente',exact=True).click()
    expect(page.locator('#assistant-question')).to_be_visible()
    if width>1000:
        page.wait_for_function('(before)=>document.querySelector(".summary-health").getBoundingClientRect().width<before-100',arg=before['width'])
        after=page.locator('.summary-health').bounding_box()
        assert after['width']<before['width']
        panel=page.locator('#assistant-panel').bounding_box()
        assert abs(panel['x']+panel['width']-width)<2
    page.keyboard.press('Escape')
    expect(page.get_by_role('button',name='Abrir asistente',exact=True)).to_be_focused()
    page.get_by_role('button',name='Ver evolución semanal',exact=True).click()
    expect(page.locator('#weekly-dialog')).to_be_visible()
    page.keyboard.press('Escape')
    expect(page.locator('#weekly-dialog')).not_to_be_visible()
    if width>1000:
        assert page.locator('#weekly-progress').bounding_box()['height']<=page.locator('.summary-top').bounding_box()['height']-20
        assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path=f'artifacts/quality/1.7.4-workspace-{width}.png')
