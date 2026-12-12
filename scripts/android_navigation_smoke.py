"""Check simplified navigation inside a QA emulator's actual debug WebView.

Does not install, uninstall or clear app data. Creates and removes only its own
synthetic account. Refuses emulators whose AVD name is not FitLife_QA_*.
"""
import argparse
import tomllib
import hashlib
import json
from pathlib import Path
import subprocess
import time
from uuid import uuid4

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = 'com.fitlife.offline.experiment'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--serial', required=True)
    args = parser.parse_args()
    version = tomllib.loads((ROOT/'pyproject.toml').read_text())['project']['version']
    if not args.serial.startswith('emulator-'):
        raise SystemExit('Solo admite un emulador aislado de QA.')
    adb = Path.home() / 'Library/Android/sdk/platform-tools/adb'

    def run(*values):
        return subprocess.check_output([str(adb), '-s', args.serial, *values], text=True)

    if not run('emu', 'avd', 'name').splitlines()[0].startswith('FitLife_QA_'):
        raise SystemExit('Solo admite un AVD FitLife_QA_*.')
    run('shell', 'am', 'start', '-n', PACKAGE+'/com.fitlife.offline.MainActivity')
    with sync_playwright() as pw:
        for _ in range(60):
            try:
                pid = run('shell','pidof',PACKAGE).strip()
                if 'webview_devtools_remote_'+pid in run('shell','cat','/proc/net/unix'):
                    run('forward','tcp:9223','localabstract:webview_devtools_remote_'+pid)
                    browser = pw.chromium.connect_over_cdp('http://127.0.0.1:9223')
                    break
            except subprocess.CalledProcessError:
                pass
            time.sleep(.5)
        else:
            raise AssertionError('No se abrió el WebView debug de QA.')
        page = browser.contexts[0].pages[0]
        expect(page.locator('#auth-email')).to_be_visible(timeout=20000)
        email = 'navigation-'+uuid4().hex[:8]+'@example.com'
        page.evaluate("""async email=>{
            const {api,establish}=await import('/static/js/api.js');
            establish(await api('/auth/register',{method:'POST',body:{email,password:'Synthetic-navigation-140!',name:'Alex'}}));
            await api('/shopping',{method:'POST',body:{title:'Yogur natural',supermarket:'Mercado',quantity:4}});
            await api('/tasks',{method:'POST',body:{title:'Preparar la comida de mañana',priority:'high'}});
            await api('/routine',{method:'POST',body:{title:'Rutina de QA',week_start:'2026-12-07',active:true,days:[{day:2,exercises:[{name:'Remo QA',sets:3,reps:10,weight_kg:20,rest_seconds:60}]}]}});
            const now=new Date();
            const items=[{name:'Avena',grams:60,calories:370,protein:13,carbs:60,fat:7}];
            await api('/nutrition',{method:'POST',body:{title:'Desayuno de hoy',occurred_at:now.toISOString(),items}});
            now.setDate(now.getDate()-10);
            await api('/nutrition',{method:'POST',body:{title:'Desayuno anterior',occurred_at:now.toISOString(),items}});
        }""", email)
        origin = page.url.split('/#')[0].rstrip('/')
        page.goto(origin+'/#tasks')
        page.reload()
        expect(page.locator('#shell')).to_be_visible(timeout=15000)
        page.get_by_role('button',name='Lista sencilla',exact=True).click()
        expect(page.locator('.task-board-wrap')).to_have_class('task-board-wrap task-list-view')
        page.get_by_label('Estado de Preparar la comida de mañana',exact=True).select_option('in_progress')
        expect(page.locator('[data-task-column="in_progress"]')).to_contain_text('Preparar la comida de mañana')
        page.get_by_role('button',name='Tablero',exact=True).click()
        page.reload()
        expect(page.get_by_role('button',name='Tablero',exact=True)).to_have_attribute('aria-pressed','true')
        page.goto(origin+'/#calendar')
        expect(page.locator('[data-mobile-nav="planning"]')).to_have_attribute('aria-current','page')
        page.goto(origin+'/#nutrition')
        expect(page.get_by_role('heading',name='Desayuno de hoy',exact=True)).to_be_visible()
        expect(page.get_by_role('heading',name='Desayuno anterior',exact=True)).to_have_count(0)
        page.get_by_role('button',name='Ver historial',exact=True).click()
        expect(page.get_by_role('heading',name='Desayuno anterior',exact=True)).to_be_visible()
        page.locator('.record-card').filter(has=page.get_by_role('heading',name='Desayuno de hoy',exact=True)).get_by_role('button',name='Repetir comida',exact=True).click()
        expect(page.get_by_label('Título',exact=True)).to_have_value('Desayuno de hoy')
        page.get_by_role('button',name='Cancelar',exact=True).click()
        page.goto(origin+'/#summary')
        expect(page.locator('.topbar #weather-menu')).to_be_visible()
        expect(page.locator('#assistant-panel')).not_to_have_attribute('open','')
        expect(page.locator('#shopping-notice')).to_contain_text('1 artículo por comprar')
        expect(page.locator('.shopping-notice-count')).to_have_text('1')
        page.locator('#shopping-notice').screenshot(path=str(ROOT/'artifacts/quality/1.7.4-android-shopping-notice.png'))
        greeting_size=page.locator('.summary-greeting h1').evaluate('(element)=>parseFloat(getComputedStyle(element).fontSize)')
        page.get_by_role('button',name='Cerrar aviso de compra',exact=True).click()
        assert page.locator('.summary-greeting h1').evaluate('(element)=>parseFloat(getComputedStyle(element).fontSize)')>=greeting_size*1.1
        page.get_by_role('button',name='Registrar desayuno',exact=True).click()
        expect(page.get_by_label('Título',exact=True)).to_have_value('Desayuno')
        page.get_by_role('button',name='Cancelar',exact=True).click()
        expect(page.locator('.nutrition-ring')).to_be_visible()
        page.get_by_role('button',name='Abrir asistente',exact=True).click()
        expect(page.locator('#assistant-question')).to_be_visible()
        page.get_by_role('button',name='Cerrar asistente',exact=True).click()
        page.get_by_role('button',name='Ver evolución semanal',exact=True).click()
        expect(page.locator('#weekly-dialog')).to_be_visible()
        page.get_by_role('button',name='Cerrar evolución',exact=True).click()
        page.get_by_label('Rutina para entrenar',exact=True).select_option(label='Rutina de QA · Activa')
        page.get_by_label('Día de la rutina',exact=True).select_option('2')
        page.get_by_role('button',name='Iniciar entrenamiento',exact=True).click()
        expect(page.locator('#next-exercise-name')).to_have_text('Remo QA')
        page.goto(origin+'/#summary')
        expect(page.get_by_role('button',name='Continuar entrenamiento',exact=True)).to_be_visible()
        page.goto(origin+'/#nutrition')
        page.goto(origin+'/#summary')
        expect(page.locator('#shopping-notice')).to_have_count(0)
        expect(page.locator('.summary-top #weekly-progress .goal-grid')).to_be_visible()
        expect(page.locator('#weekly-progress .week-stat')).to_have_count(3)
        expect(page.locator('#weekly-progress .week-track').first).to_have_css('height','4px')
        expect(page.locator('#main > .metric-grid')).to_have_count(0)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=str(ROOT/f'artifacts/quality/{version}-android-navigation.png'))
        page.evaluate("""async()=>{
            const {api,forget}=await import('/static/js/api.js');
            await api('/profile',{method:'DELETE',body:{current_password:'Synthetic-navigation-140!',confirmation:'ELIMINAR'}});
            forget();window.dispatchEvent(new Event('session-expired'));
        }""")
        report = {'version':version,'emulator':args.serial,'physical_device':False,
                  'task_list_and_board':True,'task_state_survives_reload':True,
                  'agenda_in_organization':True,'nutrition_today_history_repeat':True,
                  'routine_picker_and_resume':True,'floating_bot_open_close':True,'header_weather_and_weekly_dialog':True,'week_beside_greeting_or_stacked_on_mobile':True,'breakfast_shortcut_and_nutrition_ring':True,'shopping_notice_dismissal':True,'prominent_purchase_counter':True,'compact_weekly_metrics':True,'expanded_greeting_after_purchase_notice_dismissal':True,'compact_home':True,'no_horizontal_overflow':True,'synthetic_account_removed':True,
                  'apk_sha256':hashlib.sha256((ROOT/'dist/FitLife-autonoma-experimental-debug.apk').read_bytes()).hexdigest()}
        (ROOT/f'artifacts/quality/{version}-android-navigation.json').write_text(json.dumps(report,indent=2))
        print(json.dumps(report))
        browser.close()


if __name__ == '__main__':
    main()
