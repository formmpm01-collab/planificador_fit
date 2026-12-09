import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,height',[(1440,900),(2560,1440)])
@pytest.mark.parametrize('theme',['light','dark'])
def test_week_summary_has_compact_aligned_metrics(browser_page,live_app,width,height,theme):
    page=browser_page
    page.set_viewport_size({'width':width,'height':height})
    page.evaluate('(theme)=>document.documentElement.dataset.bsTheme=theme',theme)
    page.goto(live_app+'/#summary')
    expect(page.locator('.week-overview')).to_be_visible()
    section=page.locator('#weekly-progress').bounding_box()
    assert section['width']<=page.locator('.summary-top').bounding_box()['width']*.60
    cards=page.locator('#weekly-progress .week-stat')
    expect(cards).to_have_count(3)
    for card in cards.all():
        label=card.locator('.week-label').bounding_box()
        value=card.locator('.goal-value').bounding_box()
        assert abs(label['x']-value['x'])<=2
        assert value['y']>=label['y']+label['height']
        assert card.locator('.week-symbol svg').count()==1
    expect(page.locator('#weekly-progress').get_by_role('button',name='Ver evolución semanal',exact=True)).to_be_visible()
    expect(page.locator('#shopping-notice')).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert page.evaluate('document.documentElement.scrollHeight<=innerHeight+1')
    page.screenshot(path=f'artifacts/quality/1.7.4-week-{width}-{theme}.png')
