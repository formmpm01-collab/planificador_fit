import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,theme',[(320,'light'),(390,'dark'),(1440,'light'),(2560,'dark')])
def test_plan_order_and_daily_organization(browser_page,live_app,live_api,width,theme):
    page=browser_page
    page.set_viewport_size({'width':width,'height':900})
    page.evaluate('(theme)=>{localStorage.setItem("fitlife-theme",theme);document.documentElement.dataset.bsTheme=theme;}',theme)
    page.goto(live_app+'/#plan')
    expect(page.locator('.workspace-tabs > button')).to_have_text(['Evolución','Rutinas','Historial'])
    expect(page.locator('#progress-charts')).to_be_visible()
    live_api.post('/api/tasks',json={'title':'Preparar mochila integrada','due_date':'2026-12-13','priority':'high'}).raise_for_status()
    live_api.post('/api/reminders',json={'title':'Aviso integrado','remind_at':'2026-12-13T08:00:00Z'}).raise_for_status()
    live_api.post('/api/calendar',json={'title':'Evento integrado','start_at':'2026-12-13T18:00:00Z','end_at':'2026-12-13T19:00:00Z'}).raise_for_status()
    live_api.post('/api/calendar',json={'title':'Evento recurrente temprano','start_at':'2026-12-12T07:30:00Z','end_at':'2026-12-12T08:00:00Z','timezone':'Europe/Madrid','recurrence':['RRULE:FREQ=DAILY;COUNT=3']}).raise_for_status()
    page.goto(live_app+'/#planning')
    page.get_by_label('Desde el día',exact=True).fill('2026-12-13')
    page.get_by_label('Desde el día',exact=True).press('Tab')
    expect(page.locator('#organization-overview')).to_contain_text('Preparar mochila integrada')
    expect(page.locator('#organization-overview')).to_contain_text('Aviso integrado')
    expect(page.locator('#organization-overview')).to_contain_text('Evento integrado')
    names=page.locator('.organizer-day').first.locator('h3').all_text_contents()
    assert names.index('Evento recurrente temprano') < names.index('Aviso integrado')
    task=page.locator('.organizer-item').filter(has_text='Preparar mochila integrada')
    task.get_by_role('button',name='Completar tarea',exact=True).click()
    expect(task).to_have_count(0)
    page.get_by_role('button',name='Añadir recordatorio',exact=True).click()
    expect(page.locator('#editor')).to_be_visible()
    page.get_by_role('button',name='Cancelar',exact=True).click()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')


def test_abandoned_organizer_request_cannot_write_into_another_page(browser_page,live_app):
    page=browser_page
    pending=[]
    page.route('**/api/planning/overview*',lambda route:pending.append(route))
    page.goto(live_app+'/#planning')
    page.goto(live_app+'/#foods')
    expect(page.locator('#main h1')).to_be_visible()
    for route in pending:
        route.fulfill(json={'days':[],'overdue':{'items':[]},'undated':{'items':[]}})
    expect(page.locator('#organization-overview')).to_have_count(0)


def test_organization_failed_writes_preserve_tasks_and_edit_responses_do_not_cross_views(browser_page,live_app,live_api):
    page=browser_page
    row=live_api.post('/api/tasks',json={'title':'<img src=x onerror="window.orgInjected=1"> Mi tarea','notes':'Conservar nota'}).json()
    page.goto(live_app+'/#planning')
    page.get_by_text('Tareas sin fecha',exact=False).first.click()
    task=page.locator('.organizer-item').filter(has_text=row['title'])
    expect(task).to_be_visible()
    assert page.evaluate('window.orgInjected') is None
    page.route('**/api/tasks/'+row['id'],lambda route:route.fulfill(status=409,json={'error':{'message':'Conflicto'}}) if route.request.method=='PATCH' else route.continue_())
    task.get_by_role('button',name='Completar tarea',exact=True).click()
    expect(page.locator('#toast')).to_contain_text('El registro ha cambiado')
    expect(task).to_be_visible()
    page.unroute('**/api/tasks/'+row['id'])
    page.route('**/api/tasks/'+row['id'],lambda route:route.abort() if route.request.method=='PATCH' else route.continue_())
    task.get_by_role('button',name='Completar tarea',exact=True).click()
    expect(task.get_by_role('button',name='Completar tarea',exact=True)).to_be_enabled()
    assert live_api.get('/api/tasks/'+row['id']).json()['status']=='pending'
    page.unroute('**/api/tasks/'+row['id'])
    pending=[]
    page.route('**/api/tasks/'+row['id'],lambda route:pending.append(route))
    task.get_by_role('button',name='Editar',exact=True).click()
    page.goto(live_app+'/#foods')
    for route in pending:
        route.fulfill(json=row)
    expect(page.locator('#editor')).not_to_be_visible()
    expect(page.locator('#organization-overview')).to_have_count(0)
