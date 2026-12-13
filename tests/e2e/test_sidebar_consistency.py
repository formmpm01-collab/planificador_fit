"""The persistent desktop shell must not resize when the workspace changes."""
import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,height', [(900, 900), (1440, 900), (2560, 1440)])
@pytest.mark.parametrize('theme', ['light', 'dark'])
def test_sidebar_geometry_is_identical_across_sections(browser_page, live_app, width, height, theme):
    page = browser_page
    page.set_viewport_size({'width': width, 'height': height})
    page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}', theme)
    snapshots = []
    for route in ['workouts', 'summary', 'nutrition', 'tasks', 'shopping', 'calendar', 'settings']:
        previous = page.locator('#main h1').element_handle()
        page.goto(live_app + '/#' + route)
        page.wait_for_function('(heading)=>!heading.isConnected', arg=previous)
        expect(page.locator('#main h1')).to_be_visible()
        expect(page.locator('#sidebar')).to_be_visible()
        page.evaluate('document.fonts.ready')
        snapshots.append(page.evaluate("""() => ['#sidebar','#sidebar .brand','#sidebar .brand-mark',
            '#navigation a','#sidebar .wellness-note','#sidebar .profile-chip','.sidebar-action'].map(selector=>{
                const node=document.querySelector(selector), style=getComputedStyle(node), box=node.getBoundingClientRect();
                return {selector,x:box.x,y:box.y,width:box.width,height:box.height,
                    padding:style.padding,fontSize:style.fontSize};
            })"""))
    for route, snapshot in zip(['summary', 'nutrition', 'tasks', 'shopping', 'calendar', 'settings'], snapshots[1:], strict=True):
        for expected, actual in zip(snapshots[0], snapshot, strict=True):
            assert actual == expected, {'route': route, 'expected': expected, 'actual': actual}
