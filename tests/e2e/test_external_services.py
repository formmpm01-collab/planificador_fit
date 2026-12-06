import json
import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize('width,theme', [(320,'light'), (390,'dark'), (1280,'light'), (1280,'dark')])
def test_external_services_are_opt_in_resilient_and_render_answers_as_text(browser_page, live_app, width, theme):
    page = browser_page
    page.set_viewport_size({'width':width,'height':844})
    page.evaluate('(theme)=>localStorage.setItem("fitlife-theme",theme)', theme)
    calls = []
    def weather(route):
        calls.append('weather')
        data = {'city':'Madrid','timezone':'Europe/Madrid','observed_at':'2026-12-06T10:00:00+01:00',
                'retrieved_at':'2026-12-06T09:05:00Z','temperature_c':12.5,'wind_kmh':8,'weather_code':2,
                'cached':False,'source':'Open-Meteo','days':[
                    {'date':'2026-12-06','temperature_max_c':16,'temperature_min_c':5,'rain_probability_percent':10},
                    {'date':'2026-12-07','temperature_max_c':17,'temperature_min_c':6,'rain_probability_percent':20},
                    {'date':'2026-12-08','temperature_max_c':15,'temperature_min_c':4,'rain_probability_percent':40}]}
        route.fulfill(status=200,content_type='application/json',body=json.dumps(data))
    page.route('**/api/weather?*', weather)
    state = {'remaining':5,'answers':[]}
    page.route('**/api/assistant/status',lambda route:route.fulfill(content_type='application/json',body=json.dumps({
        **state,'configured':True,'limit':5,'provider':'Groq','model':'test'})))
    answer = '<img src=x onerror="window.aiInjected=1"> Respuesta literal'
    def question(route):
        body = route.request.post_data_json
        assert body == {'question':'Cómo organizo mi semana','consent':True}
        assert len(route.request.headers['idempotency-key']) == 36
        state.update(remaining=4,answers=[{'status':'completed','answer':answer}])
        route.fulfill(content_type='application/json',body=json.dumps({'answer':answer,'remaining':4,'limit':5,'provider':'Groq'}))
    page.route('**/api/assistant/questions', question)
    page.goto(live_app+'/#summary')
    expect(page.locator('#weather-panel')).to_be_visible()
    assert calls == []
    page.locator('#weather-panel > summary').click()
    page.get_by_role('button',name='Consultar previsión',exact=True).click()
    expect(page.locator('#weather-result')).to_contain_text('12.5 °C')
    assert calls == ['weather']
    page.locator('#assistant-panel > summary').click()
    expect(page.locator('#assistant-status')).to_contain_text('5 de 5')
    page.get_by_label('Tu pregunta general',exact=True).fill('Cómo organizo mi semana')
    page.locator('#assistant-consent').check()
    page.get_by_role('button',name='Enviar pregunta',exact=True).click()
    expect(page.locator('#assistant-answers')).to_contain_text(answer)
    expect(page.locator('#assistant-answers img')).to_have_count(0)
    assert page.evaluate('window.aiInjected===undefined')
    expect(page.locator('#assistant-status')).to_contain_text('4 de 5')
    page.unroute('**/api/weather?*',weather)
    page.route('**/api/weather?*',lambda route:route.fulfill(status=503,content_type='application/json',
              body=json.dumps({'error':{'message':'Proveedor de tiempo no disponible'}})))
    page.get_by_role('button',name='Consultar previsión',exact=True).click()
    expect(page.locator('#weather-result')).to_contain_text('Proveedor de tiempo no disponible')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
