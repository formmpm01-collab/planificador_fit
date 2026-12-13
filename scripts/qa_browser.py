"""Layout checks against an already populated, fictional FitLife workspace."""
from pathlib import Path

from playwright.sync_api import expect

from scripts.sample_browser import sign_in


def inspect_layouts(page, origin, auth, output):
    sign_in(page, origin, auth)
    results = []
    for width, height in [(320, 844), (390, 844), (430, 932), (1440, 900), (2560, 1440)]:
        page.set_viewport_size({'width': width, 'height': height})
        for theme in ('light', 'dark'):
            page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}', theme)
            for route in ('summary', 'workouts', 'nutrition', 'tasks', 'shopping', 'calendar', 'settings'):
                target = origin + '/#' + route
                previous = page.locator('#main h1').element_handle()
                changed = page.url != target
                page.goto(target)
                if changed:
                    page.wait_for_function('(heading)=>!heading.isConnected', arg=previous)
                expect(page.locator('#main h1')).to_be_visible()
                expect(page.locator('html')).to_have_attribute('data-bs-theme', theme)
                expect(page.locator('#main h1')).not_to_have_text('No hemos podido cargar esta vista')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), (width, theme, route)
                if route == 'summary':
                    expect(page.locator('#summary-dashboard')).to_be_visible()
                    page.screenshot(path=str(Path(output) / f'summary-{width}-{theme}.png'), animations='disabled')
            results.append({'width': width, 'height': height, 'theme': theme, 'routes': 7, 'overflow': False})
    return results


def register_from_browser(page, origin, password):
    """Use the public registration form in a fresh browser context."""
    from uuid import uuid4
    email = f'alta-{uuid4().hex[:8]}@example.com'
    page.goto(origin)
    page.locator('#auth-toggle').click()
    page.locator('#auth-name').fill('Alta de Pruebas')
    page.locator('#auth-email').fill(email)
    page.locator('#auth-password').fill(password)
    with page.expect_response('**/api/auth/register') as pending:
        page.locator('#auth-submit').click()
    response = pending.value
    assert response.status == 201
    assert response.json()['user']['email'] == email
    expect(page.locator('#summary-dashboard')).to_be_visible()
    expect(page.locator('#auth-password')).to_have_value('')
    page.reload()
    expect(page.locator('#summary-dashboard')).to_be_visible()
    return {'registration_form': True, 'refresh_after_reload': True, 'optional_location_skipped': True}
