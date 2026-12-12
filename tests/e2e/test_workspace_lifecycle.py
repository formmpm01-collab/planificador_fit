"""A result from an abandoned page must never contaminate the next workspace."""
from playwright.sync_api import expect


def test_abandoned_pagination_cannot_insert_records_in_another_section(browser_page,live_app):
    page=browser_page
    page.goto(live_app+'/#foods')
    expect(page.locator('#main h1')).to_be_visible()
    # Model a populated first page without creating fifty persistent rows.
    page.locator('#load-more').evaluate('(button)=>button.hidden=false')
    pending=[]
    def hold(route):pending.append(route)
    page.route('**/api/foods?**offset=0**',lambda route:route.continue_())
    page.route('**/api/foods?**',hold)
    page.locator('#load-more').click()
    page.wait_for_function('document.querySelector("#load-more").disabled')
    page.goto(live_app+'/#nutrition')
    expect(page.locator('#main h1')).to_have_text('Nutrición')
    assert pending
    pending[0].fulfill(json={'items':[{'id':'abandoned-food','name':'ALIMENTO DE LA VISTA ANTERIOR',
                                     'calories':10,'protein':0,'carbs':1,'fat':0}]})
    page.wait_for_timeout(100)
    expect(page.locator('#main')).not_to_contain_text('ALIMENTO DE LA VISTA ANTERIOR')
    expect(page.locator('#main')).not_to_contain_text('No hemos podido cargar')
    expect(page.locator('#toast')).not_to_contain_text('Cannot read')


def test_session_expiry_closes_editor_and_ignores_its_pending_form(browser_page,live_app):
    page=browser_page
    page.goto(live_app+'/#nutrition')
    expect(page.locator('#main h1')).to_have_text('Nutrición')
    pending=[]
    page.route('**/api/foods?**',lambda route:pending.append(route))
    page.locator('#new-record').click()
    expect(page.locator('#editor')).to_be_visible()
    page.wait_for_function('document.querySelector("#editor").open')
    page.evaluate("window.dispatchEvent(new Event('session-expired'))")
    expect(page.locator('#auth-email')).to_be_visible()
    expect(page.locator('#editor')).not_to_be_visible()
    for route in pending:
        route.fulfill(json={'items':[]})
    expect(page.locator('#shell')).not_to_be_visible()
    expect(page.locator('#editor-fields')).to_be_empty()


def test_a_previous_save_cannot_close_a_new_editor(browser_page,live_app):
    page=browser_page
    page.goto(live_app+'/#nutrition')
    page.locator('[data-edit]').first.click()
    expect(page.locator('#editor-fields [name="name"]').first).to_be_visible()
    pending=[]
    page.route('**/api/nutrition/*',lambda route:pending.append(route) if route.request.method=='PUT' else route.continue_())
    page.locator('#editor-form [type="submit"]').click()
    page.wait_for_function('document.querySelector("#editor-form [type=submit]").disabled')
    page.locator('#editor-cancel').click()
    page.goto(live_app+'/#tasks')
    page.locator('#new-record').click()
    page.locator('#editor-fields [name="title"]').fill('Mi tarea actual')
    assert pending
    pending[0].fulfill(json={})
    page.wait_for_timeout(100)
    expect(page.locator('#editor')).to_be_visible()
    expect(page.locator('#editor-fields [name="title"]')).to_have_value('Mi tarea actual')
