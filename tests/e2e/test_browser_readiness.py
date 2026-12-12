"""The signed-in browser fixture must finish its initial requests before a scenario starts."""
import json

import pytest
from playwright.sync_api import expect


@pytest.fixture
def delayed_browser_context(monkeypatch, quality_browser):
    original = quality_browser.new_context

    def delayed_context(*args, **kwargs):
        context = original(*args, **kwargs)
        context.add_init_script("""(() => {
            const original = window.fetch;
            window.fetch = async (...args) => {
                const response = await original(...args);
                if (['/api/summary/today', '/api/weather/location'].includes(String(args[0]))) {
                    // Inject provider latency to expose a fixture that only waits for #shell.
                    await new Promise(resolve => setTimeout(resolve, 600));
                }
                return response;
            };
        })();""")
        return context

    monkeypatch.setattr(quality_browser, 'new_context', delayed_context)


def test_signed_in_fixture_finishes_initial_dashboard_and_weather(delayed_browser_context, request):
    page = request.getfixturevalue('browser_page')
    # Deliberately immediate: these are guarantees the fixture must provide to callers.
    assert page.evaluate("document.querySelector('#summary-dashboard') !== null")
    assert page.evaluate("document.querySelector('#weather-result')?.getAttribute('aria-busy') === null")
    assert 'Tu día empieza aquí' in page.locator('#weather-result').text_content()


def test_initial_dashboard_cannot_leak_weather_calls_into_the_next_document(
    delayed_browser_context, request, live_app
):
    page = request.getfixturevalue('browser_page')
    calls = []
    page.route('**/api/weather/location', lambda route: route.fulfill(
        content_type='application/json', body=json.dumps({
            'municipality': {'id': '28079', 'name': 'Madrid', 'province': 'Madrid'}, 'version': 1})))

    def weather(route):
        calls.append('weather')
        route.fulfill(content_type='application/json', body=json.dumps({
            'city': 'Madrid', 'timezone': 'Europe/Madrid', 'issued_at': '2026-12-07T08:00:00',
            'temperature_c': 12.5, 'sky_code': '12', 'sky_description': 'Poco nuboso',
            'wind_kmh': 8, 'days': [{'date': f'2026-12-{7+i:02d}', 'sky_code': '12',
                                   'temperature_max_c': 16, 'temperature_min_c': 5,
                                   'rain_probability_percent': 10} for i in range(5)]}))

    page.route('**/api/weather', weather)
    # Let any requests left by the fixture settle AFTER installing the scenario mocks.
    # The former fixture leaks one weather call here; the ready fixture has none left.
    expect(page.locator('#summary-dashboard')).to_be_visible()
    result = page.locator('#weather-result')
    expect(result).to_be_attached()
    expect(result).not_to_have_attribute('aria-busy', 'true')
    page.goto(live_app + '/?e2e=readiness-regression#summary')
    expect(result).to_be_attached()
    expect(result).not_to_have_attribute('aria-busy', 'true')
    page.locator('#weather-menu > summary').click()
    expect(result).to_contain_text('Madrid')
    assert calls == ['weather']
