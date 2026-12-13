"""Desktop workspaces fill the available frame without hiding forms or history."""
import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,height', [(1440, 900), (2560, 1440)])
@pytest.mark.parametrize('theme', ['light', 'dark'])
def test_workspaces_fill_frame_and_keep_long_content_reachable(browser_page, live_app, live_api, width, height, theme):
    page = browser_page
    page.set_viewport_size({'width': width, 'height': height})
    page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}', theme)
    for number in range(36):
        live_api.post('/api/workouts', json={'title': f'Historial largo {number}',
                                           'exercises': [{'name': 'Remo', 'sets': 3, 'reps': 10}]}).raise_for_status()
    for number in range(12):
        for status in ('pending', 'in_progress', 'done'):
            live_api.post('/api/tasks', json={'title': f'Tarea larga {status} {number}',
                                             'status': status}).raise_for_status()
    for route in ['workouts', 'tasks', 'settings']:
        previous = page.locator('#main h1').element_handle()
        page.goto(live_app + '/#' + route)
        page.wait_for_function('(heading)=>!heading.isConnected', arg=previous)
        expect(page.locator('#main h1')).to_be_visible()
        main = page.locator('#main').bounding_box()
        sidebar = page.locator('#sidebar').bounding_box()
        assert abs(main['x'] - sidebar['width']) <= 1
        assert main['width'] >= width - sidebar['width'] - 1
        assert page.evaluate('document.documentElement.scrollHeight <= innerHeight+1')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        if route == 'workouts':
            grid = page.locator('.record-grid')
            assert grid.evaluate('(node)=>node.scrollHeight>node.clientHeight')
            expect(grid.locator('.record-card').first).to_be_in_viewport(ratio=1)
            expect(page.get_by_role('link', name='Elegir mi rutina', exact=True)).to_be_in_viewport()
            grid.locator('.record-card').last.scroll_into_view_if_needed()
            expect(grid.locator('.record-card').last).to_be_in_viewport()
        elif route == 'tasks':
            page.get_by_role('button', name='Tablero', exact=True).click()
            columns = page.locator('.task-column-list')
            for column in columns.all():
                assert column.evaluate('(node)=>node.scrollHeight>node.clientHeight')
                column.locator('[data-board-task]').last.scroll_into_view_if_needed()
                expect(column.locator('[data-board-task]').last).to_be_in_viewport()
        else:
            save = page.get_by_role('button', name='Guardar metas y hábitos', exact=True)
            save.focus()
            expect(save).to_be_in_viewport()
        page.screenshot(path=f'artifacts/quality/fit-179-{route}-{width}-{theme}.png')
