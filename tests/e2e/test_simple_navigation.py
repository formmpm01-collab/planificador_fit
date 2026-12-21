from datetime import datetime, UTC, timedelta
import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width,theme", [(320, "light"), (390, "dark"), (1440, "light")])
def test_daily_navigation_keeps_secondary_tools_out_of_the_way(browser_page, live_app, width, theme, summary_view):
    page = browser_page
    page.set_viewport_size({"width": width, "height": 844})
    summary_view(page, theme=theme)
    expect(page.locator("#main > .metric-grid")).to_have_count(0)
    expect(page.locator("#upcoming-panel")).to_be_visible()
    expect(page.get_by_text("Tu semana, de un vistazo", exact=True)).to_be_visible()
    expect(page.locator("#weekly-progress .goal-grid")).to_be_visible()
    page.goto(live_app + "/#workouts")
    expect(page.locator("[data-excel-import]").first).not_to_be_visible()
    excel = page.get_by_label("Importar o descargar Excel", exact=True)
    expect(excel).to_have_js_property("innerText", "Excel" if width <= 540 else "Importar o descargar Excel")
    excel.click()
    expect(page.get_by_role("button", name="Subir Excel", exact=True)).to_be_visible()
    page.goto(live_app + "/#calendar")
    expect(page.locator('[data-mobile-nav="planning"]')).to_have_attribute("aria-current", "page")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_meals_start_today_and_repeat_is_editable_without_saving_automatically(
    browser_page, live_app, live_api
):
    page = browser_page
    now = datetime.now(UTC)

    def add(title, day):
        r = live_api.post(
            "/api/nutrition",
            json={
                "title": title,
                "occurred_at": day.isoformat(),
                "items": [{"name": "Avena", "grams": 50, "calories": 370}],
            },
        )
        r.raise_for_status()
        return r.json()

    today = add("Comida reciente accesible", now)
    add("Comida antigua accesible", now - timedelta(days=10))
    page.goto(live_app + "/#nutrition")
    expect(page.get_by_role("heading", name=today["title"], exact=True)).to_be_visible()
    expect(page.get_by_role("heading", name="Comida antigua accesible", exact=True)).to_have_count(0)
    page.get_by_role("button", name="Ver historial", exact=True).click()
    expect(page.get_by_role("heading", name="Comida antigua accesible", exact=True)).to_be_visible()
    page.locator(".record-card").filter(
        has=page.get_by_role("heading", name=today["title"], exact=True)
    ).get_by_role("button", name="Repetir comida", exact=True).click()
    expect(page.get_by_role("heading", name="Registrar comida", exact=True)).to_be_visible()
    expect(page.get_by_label("Título", exact=True)).to_have_value(today["title"])
    page.get_by_role("button", name="Cancelar", exact=True).click()


def test_task_list_and_board_preserve_the_same_tasks(browser_page, live_app, live_api):
    page = browser_page
    result = live_api.post("/api/tasks", json={"title": "Lista accesible de prueba", "priority": "high"})
    result.raise_for_status()
    page.goto(live_app + "/#tasks")
    expect(page.locator(".task-board-wrap")).to_have_class("task-board-wrap task-list-view")
    card = page.locator("[data-board-task]").filter(
        has=page.get_by_role("heading", name="Lista accesible de prueba", exact=True)
    )
    card.get_by_label("Estado de Lista accesible de prueba", exact=True).select_option("in_progress")
    expect(page.locator('[data-task-column="in_progress"]')).to_contain_text("Lista accesible de prueba")
    page.get_by_role("button", name="Tablero", exact=True).click()
    expect(page.locator(".task-board-wrap")).not_to_have_class("task-board-wrap task-list-view")
    page.reload()
    expect(page.get_by_role("button", name="Tablero", exact=True)).to_have_attribute("aria-pressed", "true")
    expect(page.locator('[data-task-column="in_progress"]')).to_contain_text("Lista accesible de prueba")
