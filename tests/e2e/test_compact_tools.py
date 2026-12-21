import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width", [1440, 320, 390, 844, 2560])
@pytest.mark.parametrize("theme", ["dark", "light"])
def test_compact_tools(browser_page, live_app, width, theme):
    page = browser_page
    page.set_viewport_size({"width": width, "height": 390 if width == 844 else 900})
    page.evaluate(
        "theme=>{localStorage.setItem('fitlife-theme',theme);document.documentElement.dataset.bsTheme=theme;}",
        theme,
    )
    page.goto(live_app + "/#workouts")
    options = page.locator(".advanced-tools > summary")
    expect(options).to_be_visible()
    expect(page.locator("html")).to_have_attribute("data-bs-theme", theme)
    if width >= 1180:
        assert options.bounding_box()["width"] <= 300
    else:
        assert options.bounding_box()["height"] >= 44
    if width in (320, 1440):
        page.locator(".resource-tools").screenshot(path=f"artifacts/quality/plan-{width}-{theme}.png")
    options.press("Enter")
    copy = page.locator("#copy-week")
    expect(copy).to_be_visible()
    if width >= 1180:
        assert (
            abs(copy.bounding_box()["y"] - page.locator('[data-tab="limitations"]').bounding_box()["y"]) < 3
        )
    options.press("Space")
    page.locator(".filter-panel > summary").press("Enter")
    expect(page.locator("#filter-form")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.goto(live_app + "/#planning")
    help_toggle = page.locator(".organizer-toolbar summary")
    expect(help_toggle).to_be_visible()
    assert page.locator("#organizer-today").bounding_box()["height"] <= 48
    if width in (320, 1440):
        page.locator(".organizer-toolbar").screenshot(path=f"artifacts/quality/day-{width}-{theme}.png")
    help_toggle.press("Enter")
    expect(page.locator(".organizer-toolbar details")).to_contain_text("Evento")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_tools_touch_in_both_orientations(quality_browser, live_app, theme):
    context = quality_browser.new_context(has_touch=True, viewport={"width": 390, "height": 844})
    try:
        page = context.new_page()
        page.add_init_script(f"localStorage.setItem('fitlife-theme', '{theme}')")
        page.goto(live_app)
        page.locator("#auth-email").fill("demo.tfm@example.com")
        page.get_by_label("Contraseña", exact=True).fill("FitLife-TFM-2026!")
        page.get_by_role("button", name="Entrar en FitLife").tap()
        expect(page.locator("#summary-dashboard")).to_be_visible()
        for width, height in [(390, 844), (844, 390)]:
            page.set_viewport_size({"width": width, "height": height})
            page.goto(live_app + "/#routine")
            page.locator(".advanced-tools > summary").tap()
            expect(page.locator("#copy-week")).to_be_visible()
            page.locator(".advanced-tools > summary").tap()
            page.locator(".filter-panel > summary").tap()
            expect(page.locator("#filter-form")).to_be_visible()
            page.goto(live_app + "/#planning")
            page.locator(".organizer-help > summary").tap()
            expect(page.locator(".organizer-help dt")).to_have_text(["Tarea", "Recordatorio", "Evento"])
            page.locator(".organizer-help > summary").tap()
            expect(page.locator(".organizer-help dl")).to_be_hidden()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    finally:
        context.close()


def test_plan_has_one_navigation_row(browser_page, live_app):
    page = browser_page
    page.goto(live_app + "/#plan")
    for route in ["progress", "nutrition"]:
        page.goto(live_app + "/#" + route)
        expect(page.locator(f'.plan-area-links a[href="#{route}"]')).to_have_attribute("aria-current", "page")
        area = page.locator(".plan-area-links").bounding_box()
        tabs = page.locator(".workspace-tabs").bounding_box()
        assert abs(area["y"] - tabs["y"]) <= 2
        page.screenshot(path=f"artifacts/quality/plan-new-{route}.png")
    page.set_viewport_size({"width": 320, "height": 780})
    expect(page.locator(".workspace-tabs")).to_be_hidden()
    picker = page.get_by_label("Sección del plan", exact=True)
    for route in ["progress", "routine", "workouts", "nutrition", "diet", "nutrition/goals"]:
        picker.select_option(route)
        expect(page).to_have_url(live_app + "/#" + route)
        expect(picker).to_have_value(route)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
