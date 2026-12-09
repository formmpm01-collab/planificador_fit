import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,theme',[(1440,'light'),(1440,'dark'),(2560,'light'),(2560,'dark'),(320,'light'),(390,'dark')])
def test_purchase_and_no_purchase_headers_follow_reference_states(browser_page,live_app,width,theme):
    page=browser_page
    page.set_viewport_size({'width':width,'height':1000})
    page.evaluate('(theme)=>document.documentElement.dataset.bsTheme=theme',theme)
    count={'value':17}
    def summary(route):
        response=route.fetch()
        body=response.json()
        body['shopping']={'pending_count':count['value'],'pending':[]}
        route.fulfill(response=response,json=body)
    page.route('**/api/summary/today',summary)
    page.goto(live_app+'/#summary')
    header=page.locator('.summary-top')
    heading=page.locator('.summary-greeting h1')
    expect(page.locator('#shopping-notice')).to_be_visible()
    expect(page.locator('#weekly-progress .week-stat').first).to_have_css('border-top-style','solid')
    before=header.bounding_box()
    cards=page.locator('#weekly-progress .goal-grid').bounding_box()
    small=heading.evaluate('(element)=>parseFloat(getComputedStyle(element).fontSize)')
    page.screenshot(path=f'artifacts/quality/1.7.4-header-alert-{width}-{theme}.png')
    page.get_by_role('button',name='Cerrar aviso de compra',exact=True).focus()
    page.keyboard.press('Enter')
    expect(page.locator('#shopping-notice')).to_have_count(0)
    if width<=1000:
        assert heading.evaluate('(element)=>parseFloat(getComputedStyle(element).fontSize)')>=small*1.1
    if width>1000:
        assert heading.evaluate('(element)=>parseFloat(getComputedStyle(element).fontSize)')>=small*1.25
        assert abs(header.bounding_box()['height']-before['height'])<=1
        after=page.locator('#weekly-progress .goal-grid').bounding_box()
        assert abs(after['x']-cards['x'])<=1 and abs(after['y']-cards['y'])<=1
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path=f'artifacts/quality/1.7.4-header-dismissed-{width}-{theme}.png')
    count['value']=0
    page.reload()
    expect(page.locator('#shopping-notice')).to_have_count(0)
    if width>1000:
        assert abs(header.bounding_box()['height']-before['height'])<=1
        assert heading.evaluate('(element)=>parseFloat(getComputedStyle(element).fontSize)')>=small*1.25
        assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1')
    page.screenshot(path=f'artifacts/quality/1.7.4-header-empty-{width}-{theme}.png')
