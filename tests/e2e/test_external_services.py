import json
import pytest
from playwright.sync_api import expect


def visit_summary(page, live_app):
    # A hash-only goto can reuse the fixture's dashboard while a second render replaces it.
    # Change the query to load a fresh document after installing the provider mocks.
    page.goto(live_app + "/?e2e=external-services#summary")


def open_weather(page):
    menu = page.locator("#weather-menu")
    result = page.locator("#weather-result")
    expect(result).to_be_attached()
    # Loading changes both the header's width and the placeholder DOM.
    expect(result).not_to_have_attribute("aria-busy", "true")
    if menu.get_attribute("open") is None:
        menu.locator(":scope > summary").click()
    expect(menu).to_have_attribute("open", "")
    expect(page.locator("#weather-panel")).to_be_visible()


def open_assistant(page):
    if page.locator('#assistant-panel').get_attribute('open') is None:
        page.get_by_role('button',name='Abrir asistente',exact=True).click()


@pytest.mark.parametrize("width,theme", [(320, "light"), (390, "dark"), (1280, "light"), (1280, "dark")])
def test_external_services_are_opt_in_resilient_and_render_answers_as_text(
    browser_page, live_app, width, theme
):
    page = browser_page
    page.set_viewport_size({"width": width, "height": 844})
    page.evaluate(
        '(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}',
        theme,
    )
    calls = []
    page.route(
        "**/api/weather/location",
        lambda route: route.fulfill(
            content_type="application/json",
            body=json.dumps(
                {"municipality": {"id": "28079", "name": "Madrid", "province": "Madrid"}, "version": 1}
            ),
        ),
    )

    def weather(route):
        calls.append("weather")
        route.fulfill(
            content_type="application/json",
            body=json.dumps(
                {
                    "city": "Madrid",
                    "municipality": "28079",
                    "timezone": "Europe/Madrid",
                    "issued_at": "2026-12-07T08:00:00",
                    "retrieved_at": "2026-12-07T09:00:00Z",
                    "forecast_at": "2026-12-07T10:00:00+01:00",
                    "temperature_c": 12.5,
                    "wind_kmh": 8,
                    "sky_code": "12",
                    "sky_description": "Poco nuboso",
                    "source": "AEMET",
                    "cached": False,
                    "hours": [],
                    "days": [
                        {
                            "date": f"2026-12-{7 + i:02d}",
                            "temperature_max_c": 16 + i,
                            "temperature_min_c": 5,
                            "rain_probability_percent": 10,
                            "sky_code": "12",
                        }
                        for i in range(5)
                    ],
                }
            ),
        )

    page.route("**/api/weather", weather)
    state = {"remaining": 3, "answers": [], "connection": "shared"}
    page.route(
        "**/api/assistant/status",
        lambda route: route.fulfill(
            content_type="application/json",
            body=json.dumps({**state, "configured": True, "limit": 3, "provider": "Groq", "model": "test"}),
        ),
    )
    answer = '<img src=x onerror="window.aiInjected=1"> Respuesta literal'

    def question(route):
        body = route.request.post_data_json
        assert body == {"question": "Cómo organizo mi semana", "consent": True}
        assert len(route.request.headers["idempotency-key"]) == 36
        state.update(remaining=2, answers=[{"status": "completed", "answer": answer}])
        route.fulfill(
            content_type="application/json",
            body=json.dumps({"answer": answer, "remaining": 2, "limit": 3, "provider": "Groq"}),
        )

    page.route("**/api/assistant/questions", question)
    visit_summary(page, live_app)
    open_weather(page)
    expect(page.locator("#weather-panel")).to_be_visible()
    expect(page.locator("#weather-result")).to_contain_text("Madrid")
    expect(page.locator(".weather-temperature")).to_have_text("13°")
    assert calls == ["weather"]
    assert page.locator("#weather-panel").bounding_box()["height"] <= 190
    expect(page.locator(".weather-forecast-details")).not_to_have_attribute("open", "")
    page.get_by_text("Ver previsión · 5 días", exact=True).click()
    expect(page.locator(".weather-daily").first).to_be_visible()
    expect(page.locator(".weather-daily")).to_have_count(5)
    expect(page.locator(".weather-hero")).to_be_visible()
    expect(page.locator("#weather-result")).to_contain_text("Máx.")
    open_assistant(page)
    expect(page.locator("#assistant-status")).to_contain_text("3 de 3")
    expect(page.locator("#assistant-config")).to_be_hidden()
    expect(page.locator("#assistant-key-form")).to_be_hidden()
    expect(page.locator(".assistant-composer")).to_be_visible()
    assert page.locator("#assistant-question").bounding_box()["height"] < 160
    page.get_by_label("Tu pregunta general", exact=True).fill("Cómo organizo mi semana")
    page.locator("#assistant-consent").check()
    page.get_by_role("button", name="Enviar pregunta", exact=True).click()
    expect(page.locator("#assistant-answers")).to_contain_text(answer)
    expect(page.locator("#assistant-answers img")).to_have_count(0)
    assert page.evaluate("window.aiInjected===undefined")
    expect(page.locator("#assistant-status")).to_contain_text("2 de 3")
    page.unroute("**/api/weather", weather)
    page.route(
        "**/api/weather",
        lambda route: route.fulfill(
            status=503,
            content_type="application/json",
            body=json.dumps({"error": {"message": "Proveedor de tiempo no disponible"}}),
        ),
    )
    page.get_by_role("button", name="Actualizar", exact=True).click()
    expect(page.locator("#weather-result")).to_contain_text("Proveedor de tiempo no disponible")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


@pytest.mark.parametrize("width,theme", [(320, "dark"), (390, "light"), (1440, "dark"), (1920, "light")])
def test_assistant_connection_is_separate_and_suggestions_never_send(browser_page, live_app, width, theme):
    from pathlib import Path

    page = browser_page
    page.set_viewport_size({"width": width, "height": 1000})
    page.evaluate(
        '(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}',
        theme,
    )
    calls = []
    page.route(
        "**/api/assistant/status",
        lambda route: route.fulfill(
            content_type="application/json",
            body=json.dumps(
                {"configured": False, "remaining": 3, "limit": 3, "provider": "Groq", "answers": []}
            ),
        ),
    )
    page.route("**/api/assistant/questions", lambda route: (calls.append("question"), route.abort()))
    visit_summary(page, live_app)
    open_weather(page)
    open_assistant(page)
    expect(page.locator("#assistant-status")).to_contain_text("3 de 3")
    expect(page.locator("#assistant-key-form")).to_be_hidden()
    page.get_by_role("button", name="Crear un hábito", exact=True).click()
    expect(page.locator("#assistant-question")).to_have_value("¿Cómo puedo crear un hábito que se mantenga?")
    expect(page.locator("#assistant-question")).to_be_focused()
    expect(page.get_by_role("button", name="Enviar pregunta", exact=True)).to_be_disabled()
    assert calls == []
    page.locator("#assistant-panel").screenshot(
        path=str(Path("artifacts/quality/e2e") / f"assistant-design-{width}-{theme}.png")
    )
    page.locator("#assistant-config > summary").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#assistant-key-form")).to_be_visible()
    expect(page.get_by_label("Clave API de Groq", exact=True)).to_have_attribute("type", "password")
    page.get_by_label("Contraseña actual de FitLife", exact=True).fill("synthetic-password")
    page.get_by_role("button", name="Guardar clave", exact=True).click()
    expect(page.locator("#assistant-result")).to_contain_text("Introduce una clave")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")


@pytest.mark.parametrize("permission", ["granted", "denied"])
def test_registration_asks_location_with_manual_fallback_and_shows_weather_first(
    live_app, quality_browser, permission
):
    import uuid
    from pathlib import Path

    with quality_browser.new_context(
        viewport={"width": 390, "height": 1000},
        geolocation={"latitude": 40.4168, "longitude": -3.7038},
        permissions=["geolocation"] if permission == "granted" else [],
    ) as context:
        page = context.new_page()
        sent = []
        if permission == "denied":
            page.add_init_script("navigator.geolocation.getCurrentPosition=(ok,fail)=>fail({code:1})")

        def locate(route):
            sent.append(route.request.post_data_json)
            route.fulfill(
                content_type="application/json",
                body=json.dumps({"id": "28079", "name": "Madrid", "province": "Madrid"}),
            )

        page.route("**/api/weather/locate", locate)
        page.route(
            "**/api/weather",
            lambda route: route.fulfill(
                content_type="application/json",
                body=json.dumps(
                    {
                        "city": "Madrid",
                        "municipality": "28079",
                        "timezone": "Europe/Madrid",
                        "issued_at": "2026-12-07T08:00:00",
                        "forecast_at": "2026-12-07T10:00:00+01:00",
                        "temperature_c": 12,
                        "wind_kmh": 8,
                        "sky_code": "12",
                        "sky_description": "Poco nuboso",
                        "cached": False,
                        "days": [
                            {
                                "date": f"2026-12-{7 + i:02d}",
                                "temperature_max_c": 16 + i,
                                "temperature_min_c": 5,
                                "rain_probability_percent": 10,
                                "sky_code": "12",
                            }
                            for i in range(5)
                        ],
                    }
                ),
            ),
        )
        page.goto(live_app)
        page.get_by_role("button", name="Crear una cuenta", exact=True).click()
        expect(page.get_by_role("heading", name="¿Dónde quieres ver el tiempo?", exact=True)).to_be_visible()
        page.get_by_role("button", name="Usar mi ubicación", exact=True).click()
        if permission == "denied":
            expect(page.locator("#register-location .location-status")).to_contain_text("Puedes buscar")
            page.locator("#register-location-query").fill("Madrid")
            page.locator('#register-location [data-municipality="28079"]').click()
            assert sent == []
        else:
            expect(page.locator("#register-location-query")).to_have_value("Madrid · Madrid")
            assert sent == [{"latitude": 40.42, "longitude": -3.7}]
        page.get_by_label("Tu nombre", exact=True).fill("Ubicación QA")
        page.locator("#auth-email").fill("location-" + uuid.uuid4().hex[:8] + "@example.com")
        page.get_by_label("Contraseña", exact=True).fill("Synthetic-location-2026!")
        page.get_by_role("button", name="Crear mi cuenta", exact=False).click()
        open_weather(page)
        expect(page.locator(".weather-place h2")).to_have_text("Madrid")
        assert (
            page.locator("#weather-panel").bounding_box()["y"]
            < page.locator(".summary-workspace").bounding_box()["y"]
        )
        expect(page.locator("#weather-panel")).not_to_have_attribute("hidden", "")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
        page.locator("#weather-panel").screenshot(
            path=str(Path("artifacts/quality/e2e") / f"aemet-registration-{permission}.png")
        )
        page.reload()
        open_weather(page)
        expect(page.locator(".weather-place h2")).to_have_text("Madrid")


@pytest.mark.parametrize('width,theme', [(320,'light'), (390,'dark'), (1440,'light'), (1920,'dark')])
def test_weather_is_compact_without_saved_location(browser_page, live_app, width, theme):
    page = browser_page
    page.set_viewport_size({'width':width,'height':844})
    page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}',theme)
    page.route('**/api/weather/location', lambda route: route.fulfill(
        content_type='application/json',body=json.dumps({'municipality':None,'version':0})))
    visit_summary(page, live_app)
    open_weather(page)
    expect(page.locator('#weather-result')).to_contain_text('Tu día empieza aquí')
    assert page.locator('#weather-panel').bounding_box()['height'] <= 190
    sticker = page.locator('#weather-panel .weather-sticker').first
    expect(sticker).to_be_visible()
    assert sticker.bounding_box()['width'] <= 72
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')


@pytest.mark.parametrize("width", [390, 1280, 1920])
def test_weather_interaction_waits_for_the_final_location_state(browser_page, live_app, width):
    """A slow location reply must not race the header click or placeholder measurement."""
    page = browser_page
    page.set_viewport_size({"width": width, "height": 844})
    page.add_init_script("""(() => {
        const original = window.fetch;
        window.fetch = async (...args) => {
            const response = await original(...args);
            if (String(args[0]).endsWith('/api/weather/location')) {
                await new Promise(resolve => { window.releaseLocation = resolve; });
            }
            return response;
        };
    })();""")
    page.route("**/api/weather/location", lambda route: route.fulfill(
        content_type="application/json", body=json.dumps({"municipality": None, "version": 0})))
    visit_summary(page, live_app)
    result = page.locator("#weather-result")
    expect(result).to_have_attribute("aria-busy", "true")
    page.wait_for_function("typeof window.releaseLocation === 'function'")
    page.evaluate("""() => {
        window.clickedWhileLoading = false;
        document.querySelector('#weather-menu > summary').addEventListener('click', () => {
            window.clickedWhileLoading = document.querySelector('#weather-result')
                .getAttribute('aria-busy') === 'true';
        });
        // Controlled provider latency, not a sleep used to wait for the UI.
        setTimeout(() => window.releaseLocation(), 400);
    }""")
    open_weather(page)
    expect(result).to_contain_text("Tu día empieza aquí")
    assert page.evaluate("window.clickedWhileLoading") is False
    expect(page.locator("#weather-menu")).to_have_attribute("open", "")
    sticker = page.locator("#weather-panel .weather-sticker").first
    expect(sticker).to_be_visible()
    assert sticker.bounding_box()["width"] <= 72
