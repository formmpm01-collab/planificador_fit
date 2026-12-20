"""Accessible labels, link affordance and task selector contrast."""
import pytest
from playwright.sync_api import expect


@pytest.mark.accessibility
def test_plan_dates_task_counts_and_selector(browser_page, live_app):
    page = browser_page
    page.goto(live_app + '/#workouts')
    expect(page.get_by_role('navigation', name='Áreas del plan')).to_be_attached()
    badge = page.locator('time.workout-date').first
    expect(badge.locator('.visually-hidden')).not_to_be_empty()
    page.goto(live_app + '/#tasks')
    page.locator('[data-task-view="board"]').click()
    expect(page.locator('.task-column-count').first).to_be_visible()
    expect(page.locator('.task-column-head .visually-hidden').first).to_contain_text('Tareas mostradas')
    for theme in ['light', 'dark']:
        page.evaluate('t => document.documentElement.dataset.bsTheme=t', theme)
        button = page.locator('.task-view-controls [aria-pressed=true]')
        ratio = button.evaluate(r"""async b => {
          await Promise.all(b.getAnimations().map(a=>a.finished));
          function light(color) {
            const rgb = color.match(/\d+/g).map(Number).map(v=>v/255)
              .map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4);
            return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];
          }
          const style=getComputedStyle(b);
          const values=[light(style.color),light(style.backgroundColor)];
          return (Math.max(...values)+.05)/(Math.min(...values)+.05);
        }""")
        assert ratio >= 4.5, (theme, ratio)
