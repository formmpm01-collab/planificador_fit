import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width,theme", [(320, "light"), (390, "dark"), (1440, "light")])
def test_pending_purchase_notice_can_be_dismissed_without_returning_on_navigation(
    browser_page, live_app, width, theme
):
    page = browser_page
    page.set_viewport_size({"width": width, "height": 844})
    page.evaluate("(theme)=>document.documentElement.dataset.bsTheme=theme", theme)

    def summary(route):
        response = route.fetch()
        body = response.json()
        body["shopping"] = {"pending_count": 3, "pending": []}
        route.fulfill(response=response, json=body)

    page.route("**/api/summary/today", summary)
    page.goto(live_app + "/#summary")
    notice = page.locator("#shopping-notice")
    expect(notice).to_be_visible()
    expect(notice).to_contain_text("3 artículos por comprar")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    notice.get_by_role("button", name="Cerrar aviso de compra", exact=True).focus()
    page.keyboard.press("Enter")
    expect(notice).to_have_count(0)
    page.goto(live_app + "/#workouts")
    page.goto(live_app + "/#summary")
    expect(notice).to_have_count(0)


def test_notice_uses_pending_items_only_and_links_to_shopping(browser_page, live_app, live_api):
    page = browser_page
    # The fixture account may contain prior demo purchases: control the summary count.
    count = {"value": 0}

    def summary(route):
        response = route.fetch()
        body = response.json()
        body["shopping"] = {"pending_count": count["value"], "pending": []}
        route.fulfill(response=response, json=body)

    page.route("**/api/summary/today", summary)
    page.goto(live_app + "/#summary")
    expect(page.locator("#shopping-notice")).to_have_count(0)
    count["value"] = 1
    page.goto(live_app + "/#workouts")
    page.goto(live_app + "/#summary")
    expect(page.locator("#shopping-notice")).to_contain_text("1 artículo por comprar")
    page.locator("#shopping-notice").get_by_role("link", name="Ver mi compra", exact=True).click()
    expect(page.locator("#main h1")).to_have_text("Lista de la compra")


def test_late_calendar_response_cannot_clear_current_meals(browser_page, live_app, live_api):
    from datetime import datetime, UTC

    page = browser_page
    live_api.post(
        "/api/nutrition",
        json={
            "title": "Comida protegida de carrera",
            "occurred_at": datetime.now(UTC).isoformat(),
            "items": [{"name": "Avena", "grams": 50, "calories": 370}],
        },
    ).raise_for_status()
    calendar = []
    progress = []
    page.route("**/api/calendar/agenda?*", lambda route: calendar.append(route))
    with page.expect_request("**/api/calendar/agenda?*"):
        page.goto(live_app + "/#calendar")
    page.route("**/api/wellness/progress", lambda route: progress.append(route))
    with page.expect_request("**/api/wellness/progress"):
        page.goto(live_app + "/#nutrition")
    with page.expect_response("**/api/calendar/agenda?*"):
        calendar[0].fulfill(content_type="application/json", json={"items": []})
    page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(resolve))")
    progress[0].fulfill(response=progress[0].fetch())
    expect(page.get_by_role("heading", name="Comida protegida de carrera", exact=True)).to_be_visible()
