from datetime import datetime, UTC
import pytest
from playwright.sync_api import expect


def test_training_picker_starts_the_selected_saved_routine(browser_page, live_app, live_api):
    page = browser_page
    response = live_api.post(
        "/api/routine",
        json={
            "title": "Rutina real del selector",
            "week_start": "2026-12-07",
            "active": True,
            "days": [
                {
                    "day": 2,
                    "exercises": [
                        {
                            "name": "Remo del selector",
                            "sets": 4,
                            "reps": 8,
                            "weight_kg": 27.5,
                            "rest_seconds": 85,
                        }
                    ],
                }
            ],
        },
    )
    response.raise_for_status()
    routine = response.json()
    page.goto(live_app + "/#summary")
    page.get_by_label("Rutina para entrenar", exact=True).select_option(routine["id"])
    page.get_by_label("Día de la rutina", exact=True).select_option("2")
    page.get_by_role("button", name="Iniciar entrenamiento", exact=True).click()
    expect(page.locator("#guided-session")).to_be_visible()
    expect(page.locator("#next-exercise-name")).to_have_text("Remo del selector")
    drafts = live_api.get("/api/training-sessions").json()["items"]
    draft = next(d for d in drafts if d["data"]["routine_id"] == routine["id"])
    exercise = draft["data"]["exercises"][0]
    assert (exercise["sets"], exercise["reps"], exercise["weight_kg"], exercise["rest_seconds"]) == (
        4,
        8,
        27.5,
        85,
    )
    assert all(s["reps"] is None for s in exercise["set_details"])
    page.goto(live_app + "/#summary")
    page.get_by_label("Rutina para entrenar", exact=True).select_option(routine["id"])
    page.get_by_label("Día de la rutina", exact=True).select_option("2")
    page.get_by_role("button", name="Continuar entrenamiento", exact=True).click()
    expect(page.locator("#guided-session")).to_be_visible()
    matches = [d for d in live_api.get("/api/training-sessions").json()["items"]
               if d["data"]["routine_id"] == routine["id"]]
    assert len(matches) == 1 and matches[0]["id"] == draft["id"]


@pytest.mark.parametrize(
    "width,height,theme", [(1280, 720, "dark"), (1366, 768, "light"), (1440, 900, "dark")]
)
def test_desktop_summary_keeps_tasks_and_bot_on_screen(
    browser_page, live_app, live_api, width, height, theme
):
    page = browser_page
    for i in range(8):
        live_api.post(
            "/api/tasks",
            json={
                "title": f"Tarea visible del resumen {i}",
                "priority": "high",
                "due_date": datetime.now(UTC).date().isoformat(),
            },
        ).raise_for_status()
    page.set_viewport_size({"width": width, "height": height})
    page.evaluate("(theme)=>document.documentElement.dataset.bsTheme=theme", theme)
    page.goto(live_app + "/#summary")
    expect(page.locator("#summary-tasks")).to_be_in_viewport()
    expect(page.locator("#assistant-panel")).not_to_have_attribute("open", "")
    page.get_by_role("button", name="Abrir asistente", exact=True).click()
    expect(page.locator("#assistant-panel")).to_be_in_viewport()
    expect(page.locator("#assistant-question")).to_be_visible()
    assert (
        page.locator("#assistant-panel").bounding_box()["x"]
        > page.locator("#summary-tasks").bounding_box()["x"]
    )
    assert page.evaluate("document.documentElement.scrollHeight <= innerHeight+1")
    page.screenshot(path=f"artifacts/quality/1.7.4-summary-{width}-{theme}.png")


def test_summary_includes_unscheduled_tasks_without_hiding_next_days(browser_page, live_app, live_api):
    page = browser_page
    live_api.post(
        "/api/tasks", json={"title": "Tarea sin fecha importante", "priority": "high"}
    ).raise_for_status()
    page.goto(live_app + "/#summary")
    page.get_by_role("button", name="Sin fecha", exact=False).click()
    expect(page.locator("#summary-tasks")).to_contain_text("Tarea sin fecha importante")
    page.get_by_role("button", name="Mañana", exact=True).click()
    expect(page.locator('[data-upcoming-day="1"]')).to_be_visible()


def test_mobile_bot_and_empty_routine_are_clear(browser_page, live_app):
    page = browser_page
    page.set_viewport_size({"width": 390, "height": 844})
    page.route("**/api/routine?limit=200", lambda route: route.fulfill(json={"items": []}))
    page.goto(live_app + "/#summary")
    expect(page.get_by_role("link", name="Crear o importar mi rutina", exact=True)).to_be_visible()
    expect(page.locator("#summary-start-training")).to_have_count(0)
    launcher = page.get_by_role("button", name="Abrir asistente", exact=True)
    expect(launcher).to_be_in_viewport()
    launcher.click()
    expect(page.locator("#assistant-panel")).to_have_attribute("open", "")
    page.keyboard.press("Escape")
    expect(page.locator("#assistant-panel")).not_to_have_attribute("open", "")
    expect(launcher).to_be_focused()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
