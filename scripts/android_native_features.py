"""Additional real WebView/document/notification checks; synthetic emulator data only."""

import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from playwright.sync_api import expect

ROOT = Path(__file__).resolve().parents[1]


def exercise(page, run):
    def nodes():
        run("shell", "uiautomator", "dump", "/sdcard/fitlife-ui.xml")
        return list(ET.fromstring(run("shell", "cat", "/sdcard/fitlife-ui.xml")).iter("node"))

    def tap(text=None, description=None, timeout=12):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for node in nodes():
                attrs = node.attrib
                if (text is not None and attrs.get("text") == text) or (
                    description is not None and attrs.get("content-desc") == description
                ):
                    bounds = list(map(int, re.findall(r"\d+", attrs["bounds"])))
                    run(
                        "shell",
                        "input",
                        "tap",
                        str((bounds[0] + bounds[2]) // 2),
                        str((bounds[1] + bounds[3]) // 2),
                    )
                    return
            time.sleep(0.3)
        raise AssertionError("No se encontró el control nativo de documentos esperado")

    def document_template(kind, filename):
        run("shell", "rm", "-f", "/sdcard/Download/" + filename)
        page.evaluate(
            """async ({kind,filename}) => {
            const {api}=await import('/static/js/api.js');
            const blob=await api('/imports/'+kind+'/template',{blob:true});
            const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=filename;a.click();
        }""",
            {"kind": kind, "filename": filename},
        )
        tap(text="SAVE")
        for _ in range(20):
            try:
                if run("shell", "stat", "-c", "%s", "/sdcard/Download/" + filename).strip() != "0":
                    break
            except Exception:
                pass
            time.sleep(0.3)
        else:
            raise AssertionError("No se guardó la plantilla Excel en Android")
        page.wait_for_timeout(600)

    def upload_template(kind, filename):
        document_template(kind, filename)
        origin = page.url.split("/#")[0].rstrip("/")
        page.goto(origin + "/#" + kind)
        page.locator(".excel-tools > summary").click()
        page.get_by_role("button", name="Subir Excel", exact=True).click()
        page.locator("#excel-file").click()
        tap(description="Show roots")
        tap(text="Downloads")
        tap(text=filename)
        expect(page.locator("#excel-file")).not_to_have_value("")
        page.get_by_role("button", name="Revisar archivo", exact=True).click()
        expect(page.get_by_role("button", name="Guardar importación", exact=True)).to_be_enabled()
        page.get_by_role("button", name="Guardar importación", exact=True).click()
        expect(page.get_by_role("dialog")).not_to_be_visible()

    run("shell", "rm", "-f", "/sdcard/Download/fitlife-android-proof.txt")
    page.evaluate(
        """()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['FitLife Android privado'],{type:'text/plain'}));a.download='fitlife-android-proof.txt';a.click();}"""
    )
    tap(text="SAVE")
    for _ in range(20):
        try:
            saved = run("shell", "cat", "/sdcard/Download/fitlife-android-proof.txt")
            if saved == "FitLife Android privado":
                break
        except Exception:
            pass
        time.sleep(0.3)
    else:
        raise AssertionError("La descarga nativa no conserva los bytes del archivo")
    page.wait_for_timeout(800)
    print("Android: descarga guardada", flush=True)
    upload_template("routine", "FitLife-rutina-demo.xlsx")
    print("Android: rutina importada", flush=True)
    upload_template("diet", "FitLife-dieta-demo.xlsx")
    print("Android: dieta importada", flush=True)
    page.wait_for_function("() => typeof window.fitlifeAfterWrite === 'function'")
    backup = page.evaluate("""async()=>{
        const {api}=await import('/static/js/api.js');
        const blob=await api('/backups/export',{method:'POST',body:{passphrase:'private-android-backup-test'},blob:true});
        const body=new FormData();body.append('file',new File([blob],'test.fitlife'));body.append('passphrase','private-android-backup-test');
        return await api('/backups/restore',{method:'POST',body});
    }""")
    assert backup["created"] == 0
    print("Android: copia cifrada restaurada", flush=True)
    reminder = page.evaluate(
        """async()=>{const {api}=await import('/static/js/api.js');const r=await api('/reminders',{method:'POST',body:{title:'Prueba notificación APK '+Date.now(),remind_at:new Date(Date.now()+10000).toISOString(),repeat:'none',enabled:true}});return {id:r.id,title:r.title};}"""
    )
    ident = reminder["id"]
    for _ in range(20):
        try:
            raw = run(
                "shell", "dumpsys", "activity", "intents"
            )
        except Exception:
            raw = ""
        if ident in raw:
            break
        page.wait_for_timeout(300)
    else:
        raise AssertionError("El aviso no se programó antes de salir de la app")
    run("shell", "input", "keyevent", "3")
    for _ in range(90):
        notification = run("shell", "dumpsys", "notification", "--noredact")
        if reminder["title"] in notification:
            break
        time.sleep(1)
    else:
        raise AssertionError("Android no entregó la notificación con la actividad en segundo plano")
    return {
        "native_download": True,
        "native_excel_routine_import": True,
        "native_excel_diet_import": True,
        "encrypted_backup_roundtrip": True,
        "native_background_notification": True,
    }
