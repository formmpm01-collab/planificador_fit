import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,theme',[(320,'light'),(390,'dark'),(1440,'light'),(1440,'dark'),(2560,'light'),(2560,'dark')])
def test_integrated_header_has_a_prominent_accessible_purchase_notice(browser_page,live_app,width,theme):
    page=browser_page
    page.set_viewport_size({'width':width,'height':1000})
    page.evaluate('(theme)=>document.documentElement.dataset.bsTheme=theme',theme)
    def summary(route):
        response=route.fetch()
        body=response.json()
        body['shopping']={'pending_count':17,'pending':[]}
        route.fulfill(response=response,json=body)
    page.route('**/api/summary/today',summary)
    page.goto(live_app+'/#summary')
    expect(page.locator('.summary-top')).to_have_css('border-top-style','solid')
    expect(page.locator('.summary-top .goal-card').first).to_have_css('border-top-style','solid')
    notice=page.locator('#shopping-notice')
    expect(notice.locator('.shopping-notice-count')).to_have_text('17')
    assert notice.locator('.shopping-notice-count').evaluate('(element)=>parseFloat(getComputedStyle(element).fontSize)')>=22
    expect(notice.locator('strong')).to_be_visible()
    if width<=390:
        assert notice.locator('strong').bounding_box()['height']<=30
        for card in page.locator('#weekly-progress .goal-card').all():
            value=card.locator('.goal-value').bounding_box()
            bounds=card.bounding_box()
            assert value['x']+value['width']<=bounds['x']+bounds['width']+1
    expect(notice.get_by_role('link',name='Ver mi compra',exact=True)).to_be_visible()
    assert notice.get_by_role('link',name='Ver mi compra',exact=True).bounding_box()['height']>=36
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert notice.bounding_box()['height']<=140
    page.screenshot(path=f'artifacts/quality/1.7.4-header-{width}-{theme}.png')
    notice.get_by_role('button',name='Cerrar aviso de compra',exact=True).click()
    expect(notice).to_have_count(0)
