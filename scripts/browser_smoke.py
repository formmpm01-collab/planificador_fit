"""Exercise the real SPA against an isolated SQLite database, no external services."""

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.services.excel import diet_template  # noqa: E402
BASE = "http://127.0.0.1:8766"
ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)


def main():
    with tempfile.TemporaryDirectory(prefix="fitlife-browser-") as temporary:
        env = {
            **os.environ,
            "DATABASE_URL": f"sqlite:///{temporary}/browser.db",
            "PUBLIC_URL": BASE,
            "APP_ENV": "development",
            "COOKIE_SECURE": "false",
        }
        subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env, check=True)
        with (ARTIFACTS / "browser-server.log").open("w") as output:
            server = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "8766",
                    "--no-access-log",
                ],
                cwd=ROOT,
                env=env,
                stdout=output,
                stderr=subprocess.STDOUT,
            )
            try:
                for _ in range(80):
                    try:
                        if httpx.get(BASE + "/health/ready").status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    time.sleep(0.1)
                else:
                    raise RuntimeError("Test server did not start")
                with sync_playwright() as pw:
                    browser = pw.chromium.launch()
                    page = browser.new_page(viewport={"width": 1440, "height": 1100}, color_scheme="light")
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(BASE)
                    page.get_by_role("button", name="Crear una cuenta").click()
                    page.get_by_label("Tu nombre", exact=True).fill("Alex Martín")
                    page.locator("#auth-email").fill("form.mpm.01@gmail.com")
                    page.get_by_label("Contraseña", exact=True).fill("strong-browser-password")
                    page.get_by_role("button", name="Crear mi cuenta").click()
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    page.locator('a[href="#settings"]').click()
                    page.get_by_label("Contraseña actual").fill("strong-browser-password")
                    page.locator('[name="new-password"]').fill("changed-browser-password")
                    page.locator('[name="confirm-password"]').fill("changed-browser-password")
                    page.get_by_role("button", name="Cambiar contraseña").click()
                    expect(page.get_by_role("heading", name="Qué bien verte de nuevo")).to_be_visible()
                    page.locator("#auth-email").fill("form.mpm.01@gmail.com")
                    page.get_by_label("Contraseña", exact=True).fill("changed-browser-password")
                    page.get_by_role("button", name="Entrar en FitLife").click()
                    page.goto(BASE + "#summary")
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    page.locator('a[data-nav="planning"]').click()
                    page.get_by_role("button", name="＋ Añadir", exact=True).click()
                    page.get_by_label("Título", exact=True).fill("Preparar las comidas de la semana")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Preparar las comidas de la semana")
                    ).to_be_visible()
                    page.get_by_role("button", name="Editar", exact=True).click()
                    page.get_by_label("Título", exact=True).fill("Preparar comidas saludables")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Preparar comidas saludables")
                    ).to_be_visible()
                    page.get_by_role("button", name="Compra", exact=True).click()
                    page.get_by_role("button", name="＋ Añadir artículo").click()
                    page.get_by_label("Título", exact=True).fill("Tomates")
                    page.get_by_label("Cantidad", exact=True).fill("6")
                    page.get_by_label("Unidad", exact=True).fill("ud")
                    page.get_by_label("Categoría", exact=True).fill("Verdura")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(page.locator("#main").get_by_role("heading", name="Tomates")).to_be_visible()
                    page.get_by_role("button", name="✓ Comprado", exact=True).click()
                    expect(page.locator("#main").get_by_text("Comprado", exact=True)).to_be_visible()
                    page.locator('a[data-nav="summary"]').click()
                    expect(page.locator("#main").get_by_text("Lista de la compra", exact=True)).to_be_visible()
                    page.locator('a[data-nav="nutrition"]').click()
                    page.get_by_role("button", name="＋ Añadir", exact=True).click()
                    page.get_by_label("Título", exact=True).fill("Desayuno con energía")
                    page.get_by_label("Alimento", exact=True).fill("Avena con yogur")
                    page.get_by_label("Cantidad (g)", exact=True).fill("250")
                    page.get_by_label("Calorías (kcal)", exact=True).fill("160")
                    page.get_by_label("Proteínas (g)", exact=True).fill("9")
                    page.get_by_label("Carbohidratos (g)", exact=True).fill("22")
                    page.get_by_label("Grasas (g)", exact=True).fill("4")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Desayuno con energía")
                    ).to_be_visible()
                    page.get_by_role("button", name="Objetivos", exact=True).click()
                    page.get_by_role("button", name="＋ Añadir", exact=True).click()
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(page.get_by_role("dialog")).not_to_be_visible()
                    page.locator('a[data-nav="training"]').click()
                    page.get_by_role("button", name="＋ Añadir", exact=True).click()
                    page.get_by_label("Título", exact=True).fill("Fuerza · Tren superior")
                    page.get_by_label("Nombre", exact=True).fill("Remo con mancuernas")
                    page.get_by_label("Carga (kg)", exact=True).fill("12")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Fuerza · Tren superior")
                    ).to_be_visible()
                    page.locator('a[data-nav="planning"]').click()
                    page.get_by_role("button", name="Calendario", exact=True).click()
                    page.get_by_role("button", name="＋ Crear evento").click()
                    page.get_by_label("Título", exact=True).fill("Paseo al aire libre")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(page.get_by_role("dialog")).not_to_be_visible()
                    page.locator('a[data-nav="training"]').click()
                    page.get_by_role("button", name="Rutinas", exact=True).click()
                    page.get_by_role("button", name="＋ Añadir", exact=True).click()
                    page.get_by_label("Título", exact=True).fill("Rutina personal")
                    page.get_by_label("Nombre", exact=True).fill("Sentadilla")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Rutina personal")
                    ).to_be_visible()
                    page.locator('a[data-nav="nutrition"]').click()
                    page.get_by_role("button", name="Plan semanal", exact=True).click()
                    page.get_by_role("button", name="＋ Añadir", exact=True).click()
                    page.get_by_label("Título", exact=True).fill("Mi semana equilibrada")
                    page.get_by_label("Alimento", exact=True).fill("Yogur")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(
                        page.locator("#main").get_by_role("heading", name="Mi semana equilibrada")
                    ).to_be_visible()
                    page.get_by_role("button", name="Importar Excel").click()
                    page.locator("#excel-file").set_input_files({
                        "name": "dieta-fitlife.xlsx",
                        "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        "buffer": diet_template(),
                    })
                    page.get_by_role("button", name="Revisar archivo").click()
                    expect(page.locator("#excel-preview")).to_contain_text("filas válidas")
                    page.get_by_role("button", name="Guardar cambios", exact=True).click()
                    expect(page.get_by_role("dialog")).not_to_be_visible()
                    expect(page.locator("#main").get_by_role("heading", name="Mi plan semanal")).to_be_visible()
                    for route in [
                        "training", "workouts", "routine", "progress", "limitations",
                        "nutrition", "nutrition/goals", "diet", "foods", "food-preferences",
                        "planning", "tasks", "shopping", "calendar", "settings", "summary",
                    ]:
                        page.goto(BASE + "/#" + route)
                        expect(page.locator("#main h1")).to_be_visible()
                        expect(page.locator(".loading-state")).not_to_be_visible()
                    page.reload()
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    expect(
                        page.locator("#main").get_by_text("Desayuno con energía", exact=True)
                    ).to_be_visible()
                    page.screenshot(
                        path=str(ARTIFACTS / "dashboard-desktop.png"), full_page=True, animations="disabled"
                    )
                    page.locator("#theme-toggle").click()
                    expect(page.locator("html")).to_have_attribute("data-bs-theme", "dark")
                    page.screenshot(
                        path=str(ARTIFACTS / "dashboard-dark.png"), full_page=True, animations="disabled"
                    )
                    page.set_viewport_size({"width": 390, "height": 844})
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (
                        "Horizontal overflow on mobile"
                    )
                    page.screenshot(
                        path=str(ARTIFACTS / "dashboard-mobile.png"), full_page=True, animations="disabled"
                    )
                    page.locator("#menu-toggle").click()
                    page.locator('a[data-nav="planning"]').click()
                    expect(page.locator("#main h1")).to_have_text("Organización")
                    page.get_by_role("button", name="✓ Completar", exact=True).click()
                    expect(page.locator("#main").get_by_text("Completada", exact=True)).to_be_visible()
                    page.keyboard.press("Tab")
                    assert page.evaluate("document.activeElement !== document.body"), "Keyboard focus missing"
                    page.locator("#menu-toggle").click()
                    page.locator("#logout").click()
                    expect(page.get_by_role("heading", name="Qué bien verte de nuevo")).to_be_visible()
                    page.get_by_role("button", name="He olvidado mi contraseña").click()
                    page.locator("#reset-email").fill("form.mpm.01@gmail.com")
                    page.get_by_role("button", name="Enviar instrucciones").click()
                    expect(page.get_by_role("heading", name="Crea una nueva contraseña")).to_be_visible()
                    page.get_by_label("Nueva contraseña").fill("new-strong-browser-password")
                    page.get_by_role("button", name="Guardar nueva contraseña").click()
                    expect(page.get_by_role("heading", name="Contraseña actualizada")).to_be_visible()
                    page.locator("#auth-email").fill("form.mpm.01@gmail.com")
                    page.get_by_label("Contraseña", exact=True).fill("new-strong-browser-password")
                    page.get_by_role("button", name="Entrar en FitLife").click()
                    expect(page.get_by_role("heading", name="Hola, Alex")).to_be_visible()
                    page.goto(BASE + "/docs")
                    expect(page.locator(".swagger-ui")).to_be_visible()
                    expect(page.locator(".info .title")).to_contain_text("FitLife")
                    assert not errors, errors
                    browser.close()
                    print(
                        "Browser smoke passed: registration, password changes and recovery, Excel imports, shopping, CRUD, calendar, session restore, light/dark/mobile, keyboard."
                    )
            finally:
                server.terminate()
                server.wait(timeout=10)


if __name__ == "__main__":
    main()
