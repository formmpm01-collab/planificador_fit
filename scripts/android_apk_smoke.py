"""Exercise the actual debug APK in an explicitly selected Android emulator."""

import argparse
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "com.fitlife.offline.experiment"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--serial", required=True)
    parser.add_argument("--reset-test-data", action="store_true")
    args = parser.parse_args()
    if not args.serial.startswith("emulator-"):
        raise SystemExit("Este smoke solo admite un emulador: no modifica un teléfono real.")
    adb = Path.home() / "Library/Android/sdk/platform-tools/adb"

    def run(*values):
        return subprocess.run(
            [str(adb), "-s", args.serial, *values], capture_output=True, check=True
        ).stdout.decode()

    def close_keyboard(page):
        state = run("shell", "dumpsys", "input_method")
        if re.search(r"mInputShown=true", state):
            run("shell", "input", "keyevent", "4")
        else:
            page.evaluate("() => document.activeElement?.blur()")
        page.wait_for_timeout(300)

    def attach(pw):
        for _ in range(60):
            try:
                pid = run("shell", "pidof", PACKAGE).strip()
            except subprocess.CalledProcessError:
                time.sleep(0.5)
                continue
            sockets = run("shell", "cat", "/proc/net/unix")
            socket = f"webview_devtools_remote_{pid}"
            if socket in sockets:
                run("forward", "tcp:9223", "localabstract:" + socket)
                browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9223")
                return browser, browser.contexts[0].pages[0]
            time.sleep(0.5)
        raise AssertionError("El APK no ha abierto el WebView")

    run("install", "-r", str(ROOT / "dist/FitLife-autonoma-experimental-debug.apk"))
    if args.reset_test_data:
        run("shell", "pm", "clear", PACKAGE)
    run("shell", "am", "force-stop", PACKAGE)
    run("shell", "am", "start", "-n", PACKAGE + "/com.fitlife.offline.MainActivity")
    run("shell", "pm", "grant", PACKAGE, "android.permission.POST_NOTIFICATIONS")
    with sync_playwright() as pw:
        browser, page = attach(pw)
        expect(page.locator("#auth-email")).to_be_visible()
        # Synthetic account exists only in this emulator, never in the packaged APK.
        page.get_by_role("button", name="Crear una cuenta").click()
        page.get_by_label("Tu nombre", exact=True).fill("Prueba Android")
        page.locator('#register-location-query').fill('Madrid')
        page.locator('#register-location [data-municipality="28079"]').click()
        page.locator("#auth-email").fill("apk-test@example.com")
        page.get_by_label("Contraseña", exact=True).fill("strong-android-test-password")
        close_keyboard(page)
        page.get_by_role("button", name="Crear mi cuenta").evaluate(
            '(el)=>el.scrollIntoView({block:"center",behavior:"instant"})'
        )
        page.get_by_role("button", name="Crear mi cuenta").click()
        expect(page.locator("#shell")).to_be_visible()
        # Exercise the new feature inside the actual Android WebView, not browser emulation.
        page.locator('#weather-menu > summary').click()
        expect(page.locator('#weather-panel')).to_be_visible()
        with page.expect_response(lambda response: response.url.endswith('/api/weather')) as weather_response:
            page.get_by_role('button', name='Actualizar', exact=True).click()
        assert weather_response.value.status in (200, 503)
        expect(page.locator('#weather-result')).not_to_be_empty()
        assert page.locator('#weather-panel').bounding_box()['height'] <= 190
        page.locator('#weather-panel').screenshot(path=str(ROOT / 'artifacts/android-weather-compact.png'))
        page.locator('#weather-menu > summary').click()
        page.get_by_role('button',name='Abrir asistente',exact=True).click()
        expect(page.locator('#assistant-status')).to_contain_text('5 de 5')
        expect(page.locator('#assistant-status')).to_contain_text('Configura una clave')
        expect(page.get_by_role('button', name='Enviar pregunta', exact=True)).to_be_disabled()
        page.get_by_role('button',name='Cerrar asistente',exact=True).click()
        page.evaluate("""async () => {
            const {api} = await import('/static/js/api.js');
            const routine = await api('/routine',{method:'POST',body:{title:'Rutina Android',week_start:'2026-11-09',days:[{day:1,exercises:[{name:'Sentadilla Android',sets:1,reps:8,weight_kg:20,rest_seconds:1}]}]}});
            const item = await api('/shopping',{method:'POST',body:{title:'Compra Android sin red',supermarket:'Mi supermercado'}});
            const task = await api('/tasks',{method:'POST',body:{title:'Tarea Android'}});
            return {routine:routine.id,item:item.id,task:task.id};
        }""")
        origin = page.url.split("/#")[0].rstrip("/")
        page.goto(origin + "/#routine")
        card = page.locator(".record-card").filter(
            has=page.get_by_role("heading", name="Rutina Android", exact=True)
        )
        card.get_by_role("button", name="Iniciar entrenamiento", exact=False).click()
        page.get_by_role("button", name="Empezar ejercicio", exact=True).click()
        page.get_by_label("Peso (kg)", exact=True).fill("25")
        page.get_by_label("Repeticiones", exact=True).fill("10")
        close_keyboard(page)
        page.get_by_role("button", name="Guardar y revisar entrenamiento", exact=False).evaluate(
            '(el)=>el.scrollIntoView({block:"center",behavior:"instant"})'
        )
        page.get_by_role("button", name="Guardar y revisar entrenamiento", exact=False).click()
        expect(page.locator("#session-review")).to_be_visible()
        page.get_by_role("button", name="Finalizar entrenamiento", exact=True).click()
        expect(page.locator("#guided-session")).to_have_count(0)
        assert (
            page.evaluate(
                """async () => {const {api}=await import('/static/js/api.js');return (await api('/workouts')).items[0].volume_kg;}"""
            )
            == 250
        )
        page.goto(origin + "/#shopping")
        expect(page.get_by_role("heading", name="Compra Android sin red", exact=True)).to_be_visible()
        page.screenshot(path=str(ROOT / "artifacts/android-shopping.png"))
        # The device has no Wi-Fi/mobile data; CDP is an emulator debugging connection only.
        run("shell", "cmd", "connectivity", "airplane-mode", "enable")
        run("shell", "svc", "wifi", "disable")
        run("shell", "svc", "data", "disable")
        assert page.evaluate(
            """async () => {const {api}=await import('/static/js/api.js');return (await api('/shopping')).items.some(x=>x.title==='Compra Android sin red');}"""
        )
        run("shell", "am", "force-stop", PACKAGE)
        run("shell", "am", "start", "-n", PACKAGE + "/com.fitlife.offline.MainActivity")
        browser, page = attach(pw)
        try:
            expect(page.locator("#shell")).to_be_visible(timeout=15000)
        except AssertionError:
            page.locator("#auth-email").fill("apk-test@example.com")
            page.get_by_label("Contraseña", exact=True).fill("strong-android-test-password")
            close_keyboard(page)
            page.get_by_role("button", name="Entrar en FitLife").click()
            expect(page.locator("#shell")).to_be_visible()
        assert page.evaluate(
            """async () => {const {api}=await import('/static/js/api.js');return (await api('/shopping')).items.some(x=>x.title==='Compra Android sin red');}"""
        )
        page.goto(page.url.split('/#')[0].rstrip('/') + '/#workouts')
        expect(page.get_by_label('Sección del plan', exact=True)).to_be_visible()
        expect(page.locator('#download-shopping')).to_have_count(0)
        expect(page.get_by_role('link', name='Elegir mi rutina', exact=True)).to_be_in_viewport()
        page.get_by_label('Sección del plan', exact=True).select_option('nutrition')
        expect(page.locator('#main h1')).to_have_text('Nutrición')
        from android_native_features import exercise

        features = exercise(page, run)
        run('shell', 'am', 'start', '-n', PACKAGE + '/com.fitlife.offline.MainActivity')
        awaitable = page.evaluate("""async () => {
            const {api,establish} = await import('/static/js/api.js');
            if ((await api('/auth/recovery-options')).email_recovery) throw new Error('Native recovery configuration is incorrect');
            const result=await api('/auth/recovery-code',{method:'POST',body:{current_password:'strong-android-test-password'}});
            await api('/auth/recovery-code/confirm',{method:'POST',body:{email:'apk-test@example.com',recovery_code:result.recovery_code,new_password:'recovered-android-qa-password'}});
            establish(await api('/auth/login',{method:'POST',body:{email:'apk-test@example.com',password:'recovered-android-qa-password'}}));
            return true;
        }""")
        assert awaitable
        metadata = json.loads(run('shell','run-as',PACKAGE,'cat','files/personal/settings.json'))
        assert 'secret_key' not in metadata and 'encryption_key' not in metadata
        run('shell','run-as',PACKAGE,'mkdir','-p','files/personal/migration-backups')
        history = 'files/personal/migration-backups/qa-erasure.db'
        run('shell','run-as',PACKAGE,'cp','files/personal/fitlife.db',history)
        before = run('shell','run-as',PACKAGE,'sha256sum',history).split()[0]
        page.evaluate("""async () => {
            const {api,forget} = await import('/static/js/api.js');
            await api('/profile',{method:'DELETE',body:{current_password:'recovered-android-qa-password',confirmation:'ELIMINAR'}});
            forget();window.dispatchEvent(new Event('session-expired'));
        }""")
        expect(page.locator('#auth-screen')).to_be_visible()
        after = run('shell','run-as',PACKAGE,'sha256sum',history).split()[0]
        assert before != after

        report = {
            **features,
            "apk_sha256": hashlib.sha256((ROOT / 'dist/FitLife-autonoma-experimental-debug.apk').read_bytes()).hexdigest(),
            "simplified_plan": True,
            "emulator": args.serial,
            "airplane_mode": True,
            "registration": True,
            "compact_weather_max_height_190": True,
            "workout_sets_and_volume": True,
            "shopping_and_task_creation": True,
            "restart_persistence": True,
            "offline_recovery_code": True,
            "account_erasure": True,
            "managed_history_rewritten": True,
            "key_metadata_verified": True,
        }
        (ROOT / "artifacts/android-smoke.json").write_text(json.dumps(report, indent=2))
        print(json.dumps(report))


if __name__ == "__main__":
    main()
