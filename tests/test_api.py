from datetime import date
from io import BytesIO
from openpyxl import Workbook
import pytest
from pydantic import ValidationError
from app.core.config import Settings
from app.domain.time import day_bounds
from app.services.excel import template, preview
from app.services.excel import diet_template, diet_preview


def test_pwa_install_assets_are_available(client):
    """Android browsers need a root-scoped manifest and service worker to install FitLife."""
    page = client.get("/")
    assert page.status_code == 200
    assert 'rel="manifest" href="/manifest.webmanifest"' in page.text

    manifest = client.get("/manifest.webmanifest")
    assert manifest.status_code == 200
    assert manifest.headers["content-type"].startswith("application/manifest+json")
    assert manifest.json()["start_url"] == "/"
    assert manifest.json()["display"] == "standalone"

    worker = client.get("/service-worker.js")
    assert worker.status_code == 200
    assert "self.addEventListener(\"fetch" in worker.text


def test_auth_refresh_csrf_and_revocation(client, users):
    h = users[2]["headers"]
    assert client.get("/api/profile", headers=h).status_code == 200
    assert client.post("/api/auth/refresh").status_code == 403
    csrf = client.cookies.get("fitlife_csrf")
    response = client.post("/api/auth/refresh", headers={"X-CSRF-Token": csrf})
    assert response.status_code == 200
    h = {"Authorization": "Bearer " + response.json()["access_token"]}
    response = client.post("/api/auth/logout", headers={"X-CSRF-Token": client.cookies.get("fitlife_csrf")})
    assert response.status_code == 204
    assert client.get("/api/profile", headers=h).status_code == 401


def test_password_reset_is_one_time_and_revokes_existing_sessions(client, users):
    old_headers = users[1]["headers"]
    request = client.post("/api/auth/password-reset/request", json={"email": "user1@example.com"})
    assert request.status_code == 202, request.text
    assert request.json()["message"] == "Si existe una cuenta, recibirás instrucciones para recuperar el acceso"
    token = request.json()["reset_token"]
    assert client.post(
        "/api/auth/password-reset/confirm",
        json={"token": token, "password": "new-strong-test-password"},
    ).status_code == 204
    assert client.get("/api/profile", headers=old_headers).status_code == 401
    assert client.post(
        "/api/auth/login", json={"email": "user1@example.com", "password": "strong-test-password"}
    ).status_code == 401
    login = client.post(
        "/api/auth/login", json={"email": "user1@example.com", "password": "new-strong-test-password"}
    )
    assert login.status_code == 200
    assert client.post(
        "/api/auth/password-reset/confirm",
        json={"token": token, "password": "another-strong-password"},
    ).status_code == 401
    missing = client.post("/api/auth/password-reset/request", json={"email": "missing@example.com"})
    assert missing.status_code == 202
    assert "reset_token" not in missing.json()


def test_isolation_versions_and_validation(client, users):
    h = users[0]["headers"]
    r = client.post("/api/tasks", headers=h, json={"title": "Comprar fruta", "priority": "high"})
    assert r.status_code == 201, r.text
    row = r.json()
    assert client.get("/api/tasks/" + row["id"], headers=users[1]["headers"]).status_code == 403
    assert client.get("/api/tasks", headers=users[1]["headers"]).json()["items"] == []
    path = "/api/tasks/" + row["id"]
    assert (
        client.put(path, headers={**h, "If-Match": "1"}, json={"title": "Fruta y verdura"}).status_code == 200
    )
    assert client.put(path, headers={**h, "If-Match": "1"}, json={"title": "Sobrescrito"}).status_code == 409
    assert client.delete(path, headers={**h, "If-Match": "1"}).status_code == 409
    assert client.get(path + "/history", headers=h).json()["items"][0]["version"] == 2
    assert (
        client.post(
            "/api/tasks", headers=h, json={"title": "Bad", "owner_id": users[1]["user"]["id"]}
        ).status_code
        == 422
    )
    assert client.delete(path, headers={**h, "If-Match": "2"}).status_code == 204


def test_personal_mode_has_no_collaboration_or_cross_account_access(client, users):
    first, second, _ = users
    assert client.get("/api/links", headers=first["headers"]).status_code == 404
    assert client.post("/api/invitations", headers=first["headers"], json={"scopes": ["training"]}).status_code == 404
    assert client.get("/api/workouts?owner_id=" + second["user"]["id"], headers=first["headers"]).status_code == 422
    assert client.post(
        "/api/auth/register",
        json={"email": "personal@example.com", "password": "strong-test-password", "name": "Personal", "professional": True},
    ).status_code == 422


def test_nutrition_quantity_timezone_and_goals(client, users):
    h = users[0]["headers"]
    meal = {
        "title": "Cena",
        "occurred_at": "2026-09-21T23:30:00Z",
        "items": [{"name": "Arroz", "grams": 150, "calories": 130, "protein": 3, "carbs": 28, "fat": 1}],
    }
    r = client.post("/api/nutrition", headers=h, json=meal)
    assert r.status_code == 201, r.text
    assert r.json()["totals"]["calories"] == 195
    assert (
        client.post(
            "/api/nutrition/goals", headers=h, json={"date": "2026-09-21", "calories": 2000}
        ).status_code
        == 201
    )
    today = client.get("/api/nutrition/summary?date=2026-09-21", headers=h).json()
    tomorrow = client.get("/api/nutrition/summary?date=2026-09-22", headers=h).json()
    assert today["totals"]["calories"] == 0
    assert tomorrow["totals"]["calories"] == 195
    assert tomorrow["goals"]["calories"] == 2000
    meal["items"][0]["grams"] = -1
    assert client.post("/api/nutrition", headers=h, json=meal).status_code == 422


def test_daylight_savings_boundaries():
    spring = day_bounds(date(2026, 3, 29), "Europe/Madrid")
    autumn = day_bounds(date(2026, 10, 25), "Europe/Madrid")
    assert (spring[1] - spring[0]).total_seconds() == 23 * 3600
    assert (autumn[1] - autumn[0]).total_seconds() == 25 * 3600


def test_calendar_recurrence_dst_all_day_delete(client, users):
    h = users[0]["headers"]
    body = {
        "title": "Entrenar",
        "start_at": "2026-03-28T09:00:00+01:00",
        "end_at": "2026-03-28T10:00:00+01:00",
        "recurrence": ["RRULE:FREQ=DAILY;COUNT=3"],
    }
    row = client.post("/api/calendar", headers=h, json=body)
    assert row.status_code == 201, row.text
    events = client.get("/api/calendar/agenda?start=2026-03-28&end=2026-03-30", headers=h).json()["items"]
    assert len(events) == 3
    assert "09:00:00+02:00" in events[1]["start_at"]
    r = client.post(
        "/api/calendar",
        headers=h,
        json={"title": "Descanso", "start_date": "2026-03-29", "end_date": "2026-03-30"},
    )
    assert r.status_code == 201, r.text
    assert client.delete("/api/calendar/" + r.json()["id"], headers={**h, "If-Match": "1"}).status_code == 204
    assert (
        len(client.get("/api/calendar/agenda?start=2026-03-28&end=2026-03-30", headers=h).json()["items"])
        == 3
    )


def test_excel_preview_and_atomic_import(client, users):
    assert preview(template())["valid"]
    book = Workbook()
    sheet = book.active
    sheet.append(["dia", "ejercicio", "series", "repeticiones", "carga_kg", "descanso_segundos", "notas"])
    sheet.append([1, "Press", "=2+1", 10, 20, 60, ""])
    out = BytesIO()
    book.save(out)
    assert not preview(out.getvalue())["valid"]
    h = users[0]["headers"]
    response = client.post(
        "/api/imports/routine/confirm",
        headers=h,
        data={"title": "Importada", "week_start": "2026-09-21"},
        files={"file": ("rutina.xlsx", out.getvalue())},
    )
    assert response.status_code == 422
    assert client.get("/api/routine", headers=h).json()["items"] == []
    response = client.post(
        "/api/imports/routine/confirm",
        headers=h,
        data={"title": "Importada", "week_start": "2026-09-21"},
        files={"file": ("rutina.xlsx", template())},
    )
    assert response.status_code == 201, response.text


def test_diet_excel_preview_and_atomic_import(client, users):
    parsed = diet_preview(diet_template())
    assert parsed["valid"]
    assert parsed["days"][0]["meals"][0]["items"][0]["grams"] == 150
    headers = [
        "dia", "comida", "alimento", "cantidad_g", "calorias_100g",
        "proteinas_100g", "carbohidratos_100g", "grasas_100g", "estimado",
    ]
    book = Workbook()
    sheet = book.active
    sheet.append(headers)
    sheet.append([1, "Desayuno", "Avena", 150, 100, 4, 18, 2, "no"])
    sheet.append([1, "Desayuno", "Yogur", 100, "=1+2", 5, 4, 2, "no"])
    out = BytesIO()
    book.save(out)
    headers_auth = users[0]["headers"]
    response = client.post(
        "/api/imports/diet/preview",
        headers=headers_auth,
        files={"file": ("dieta.xlsx", out.getvalue())},
    )
    assert response.status_code == 200
    assert response.json()["errors"][0]["row"] == 3
    response = client.post(
        "/api/imports/diet/confirm",
        headers=headers_auth,
        data={"title": "Mi dieta", "week_start": "2026-09-21"},
        files={"file": ("dieta.xlsx", out.getvalue())},
    )
    assert response.status_code == 422
    assert client.get("/api/diet", headers=headers_auth).json()["items"] == []
    response = client.post(
        "/api/imports/diet/confirm",
        headers=headers_auth,
        data={"title": "Mi dieta", "week_start": "2026-09-21"},
        files={"file": ("dieta.xlsx", diet_template())},
    )
    assert response.status_code == 201, response.text
    assert response.json()["daily_totals"][0]["calories"] == 660
    assert client.post(
        "/api/imports/diet/confirm",
        headers=users[1]["headers"],
        data={"title": "Plan ajeno", "week_start": "2026-09-21", "owner_id": users[0]["user"]["id"]},
        files={"file": ("dieta.xlsx", diet_template())},
    ).status_code == 422


def test_admin_page_access_and_account_suspension(client, db, users):
    from sqlalchemy import func, select

    from app.database.models import Audit, AuthSession, User

    admin = db.get(User, users[0]["user"]["id"])
    admin.email = "form.mpm.01@gmail.com"
    admin.is_admin = True
    db.commit()
    assert client.post(
        "/api/auth/register",
        json={"email": "fake-admin@example.com", "password": "strong-test-password", "name": "Fake", "is_admin": True},
    ).status_code == 422
    assert client.put(
        "/api/profile",
        headers=users[1]["headers"],
        json={"name": "Persona 1", "timezone": "Europe/Madrid", "is_admin": True},
    ).status_code == 422
    ordinary = users[1]["headers"]
    headers = users[0]["headers"]
    assert client.get("/api/admin/overview", headers=ordinary).status_code == 403
    assert client.get("/api/admin/users", headers=ordinary).status_code == 403
    assert client.get("/api/tasks?owner_id=" + users[2]["user"]["id"], headers=users[0]["headers"]).status_code == 422
    overview = client.get("/api/admin/overview", headers=headers)
    assert overview.status_code == 200, overview.text
    assert overview.json()["users"] == 3
    directory = client.get("/api/admin/users", headers=headers).json()["items"]
    assert len(directory) == 3
    assert all("password_hash" not in row for row in directory)
    target = users[2]["user"]["id"]
    assert client.post(f"/api/admin/users/{target}/impersonate", headers=ordinary).status_code == 403
    support = client.post(f"/api/admin/users/{target}/impersonate", headers=headers)
    assert support.status_code == 201, support.text
    assert "password" not in support.text.casefold()
    support_headers = {"Authorization": "Bearer " + support.json()["access_token"]}
    assert client.get("/api/profile", headers=support_headers).json()["id"] == target
    created = client.post("/api/tasks", headers=support_headers, json={"title": "Comprobación de soporte"})
    assert created.status_code == 201, created.text
    support_write = db.scalar(select(Audit).where(Audit.resource == "tasks").order_by(Audit.created_at.desc()))
    assert support_write.actor_id == admin.id
    assert support_write.owner_id == target
    support_session = db.get(AuthSession, support.json()["session_id"])
    assert support_session.impersonator_id == admin.id
    assert db.scalar(select(func.count()).select_from(Audit).where(Audit.action == "support_start")) == 1
    assert client.patch(f"/api/admin/users/{target}", headers=ordinary, json={"active": False}).status_code == 403
    result = client.patch(f"/api/admin/users/{target}", headers=headers, json={"active": False})
    assert result.status_code == 200, result.text
    assert not result.json()["active"]
    assert client.get("/api/profile", headers=users[2]["headers"]).status_code == 401
    assert client.post("/api/auth/login", json={"email": "user2@example.com", "password": "strong-test-password"}).status_code == 403
    assert client.patch(f"/api/admin/users/{admin.id}", headers=headers, json={"active": False}).status_code == 409
    assert client.patch(f"/api/admin/users/{target}", headers=headers, json={"active": True}).status_code == 200
    assert client.get("/api/profile", headers=users[2]["headers"]).status_code == 401


def test_only_designated_account_can_administer(client, db, users):
    from app.database.models import User

    impostor = db.get(User, users[1]["user"]["id"])
    impostor.is_admin = True
    db.commit()
    assert client.get("/api/profile", headers=users[1]["headers"]).json()["is_admin"] is False
    assert client.get("/api/admin/overview", headers=users[1]["headers"]).status_code == 403
    assert client.get("/api/admin/users", headers=users[1]["headers"]).status_code == 403
    owner = db.get(User, users[0]["user"]["id"])
    owner.email = "form.mpm.01@gmail.com"
    owner.is_admin = True
    db.commit()
    assert client.get("/api/admin/overview", headers=users[0]["headers"]).json()["admins"] == 1


def test_diet_totals_and_openapi(client, users):
    response = client.post(
        "/api/diet",
        headers=users[0]["headers"],
        json={
            "title": "Semana",
            "week_start": "2026-09-21",
            "days": [
                {
                    "day": 1,
                    "meals": [
                        {"title": "Desayuno", "items": [{"name": "Yogur", "grams": 200, "calories": 60}]}
                    ],
                }
            ],
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["daily_totals"][0]["calories"] == 120
    schema = client.get("/openapi.json").json()
    assert "/api/nutrition/goals" in schema["paths"]
    assert schema["paths"]["/api/workouts"]["post"]["requestBody"]
    home = client.get("/")
    admin_page = client.get("/admin")
    assert home.status_code == 200
    assert "#admin" not in home.text
    assert "Administración" not in home.text
    assert admin_page.status_code == 200
    assert "ÁREA RESTRINGIDA" in admin_page.text
    assert client.get("/static/vendor/bootstrap.min.css").status_code == 200


def test_external_ai_and_google_routes_are_not_exposed(client, users):
    headers = users[0]["headers"]
    assert client.get("/api/chat/status", headers=headers).status_code == 404
    assert client.post("/api/chat", headers=headers, json={"message": "Hola"}).status_code == 404
    assert client.get("/api/google/status", headers=headers).status_code == 404
    paths = client.get("/openapi.json").json()["paths"]
    assert not any(path.startswith("/api/chat") or path.startswith("/api/google") for path in paths)


def test_calendar_is_private_and_rejects_sharing(client, users):
    first, second, _ = users
    event = client.post(
        "/api/calendar",
        headers=first["headers"],
        json={"title": "Cita privada", "start_date": "2026-09-21", "end_date": "2026-09-22"},
    ).json()
    assert client.get("/api/calendar/" + event["id"], headers=second["headers"]).status_code == 403
    assert client.post(
        "/api/calendar",
        headers=first["headers"],
        json={"title": "No compartir", "start_date": "2026-09-21", "end_date": "2026-09-22", "shared_with": second["user"]["id"]},
    ).status_code == 422


def test_origin_csrf_rejected(client, users):
    csrf = client.cookies.get("fitlife_csrf")
    response = client.post(
        "/api/auth/refresh", headers={"X-CSRF-Token": csrf, "Origin": "https://attacker.example"}
    )
    assert response.status_code == 403


def test_loopback_alias_is_allowed_in_development(client, users):
    response = client.post(
        "/api/auth/register",
        headers={"Origin": "http://127.0.0.1:8000"},
        json={
            "email": "loopback@example.com",
            "password": "strong-test-password",
            "name": "Usuario local",
        },
    )
    assert response.status_code == 201, response.text


def test_all_day_recurrence_until_inclusive(client, users):
    headers = users[0]["headers"]
    result = client.post(
        "/api/calendar",
        headers=headers,
        json={
            "title": "Descanso",
            "start_date": "2026-09-21",
            "end_date": "2026-09-22",
            "recurrence": ["RRULE:FREQ=DAILY;UNTIL=20260923"],
        },
    )
    assert result.status_code == 201, result.text
    result = client.get("/api/calendar/agenda?start=2026-09-21&end=2026-09-24", headers=headers)
    assert result.status_code == 200, result.text
    assert len(result.json()["items"]) == 3


def test_shopping_list_purchase_history_summary_and_isolation(client, users):
    headers = users[0]["headers"]
    created = client.post(
        "/api/shopping",
        headers=headers,
        json={"title": "Avena", "quantity": 500, "unit": "g", "category": "Despensa"},
    )
    assert created.status_code == 201, created.text
    item = created.json()
    assert item["status"] == "pending"
    assert client.get("/api/shopping", headers=users[1]["headers"]).json()["items"] == []

    summary = client.get("/api/summary/today", headers=headers).json()
    assert summary["shopping"]["pending_count"] == 1
    assert summary["shopping"]["pending"][0]["title"] == "Avena"

    purchased = client.post(
        f"/api/shopping/{item['id']}/purchase",
        headers={**headers, "If-Match": str(item["version"])},
    )
    assert purchased.status_code == 200, purchased.text
    assert purchased.json()["status"] == "purchased"
    assert (
        client.post(
            f"/api/shopping/{item['id']}/purchase",
            headers={**headers, "If-Match": str(item["version"])},
        ).status_code
        == 409
    )

    history = client.get("/api/shopping/history", headers=headers).json()["items"]
    assert len(history) == 1
    assert history[0]["title"] == "Avena"
    assert history[0]["quantity"] == 500
    assert client.get("/api/summary/today", headers=headers).json()["shopping"]["pending_count"] == 0

    restored = client.post(
        f"/api/shopping/{item['id']}/restore",
        headers={**headers, "If-Match": str(purchased.json()["version"])},
    )
    assert restored.status_code == 200, restored.text
    assert restored.json()["status"] == "pending"
    assert len(client.get("/api/shopping/history", headers=headers).json()["items"]) == 1


def test_shopping_rejects_unknown_fields_and_invalid_purchases(client, users):
    headers = users[0]["headers"]
    assert (
        client.post(
            "/api/shopping",
            headers=headers,
            json={"title": "Leche", "quantity": 1, "unit": "l", "admin": True},
        ).status_code
        == 422
    )
    item = client.post(
        "/api/shopping", headers=headers, json={"title": "Leche", "quantity": 1, "unit": "l"}
    ).json()
    assert (
        client.post(
            f"/api/shopping/{item['id']}/purchase",
            headers=users[1]["headers"],
        ).status_code
        == 403
    )
    assert client.post(f"/api/shopping/{item['id']}/purchase", headers=headers).status_code == 422


def test_security_headers_and_no_cache_on_api(client, users):
    response = client.get("/api/profile", headers=users[0]["headers"])
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]


def test_production_configuration_rejects_insecure_defaults():
    with pytest.raises(ValidationError):
        Settings(
            app_env="production",
            database_url="sqlite:///fitlife.db",
            public_url="http://fitlife.example",
            cookie_secure=False,
            secret_key="short",
            encryption_key="",
        )
