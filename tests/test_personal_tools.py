from datetime import timedelta
from zoneinfo import ZoneInfo

from app.domain.time import now


def test_settings_habits_and_personal_progress(client, users):
    h = users[0]["headers"]
    initial = client.get("/api/wellness/settings", headers=h).json()
    assert initial["version"] == 0
    body = {
        "weekly_workouts": 3,
        "target_weight_kg": 75,
        "habits": [{"id": "walk", "title": "Pasear", "days": [1, 2, 3, 4, 5, 6, 7]}],
        "onboarding_complete": True,
    }
    saved = client.put("/api/wellness/settings", headers={**h, "If-Match": "0"}, json=body)
    assert saved.status_code == 200, saved.text
    assert client.put("/api/wellness/settings", headers={**h, "If-Match": "0"}, json=body).status_code == 409
    day = now().astimezone(ZoneInfo("Europe/Madrid")).date().isoformat()
    check = client.put("/api/wellness/habits/walk/" + day, headers=h, json={"done": True})
    assert check.status_code == 200, check.text
    assert client.put("/api/wellness/habits/walk/" + day, headers=h, json={"done": True}).status_code == 200
    summary = client.get("/api/wellness/progress", headers=h).json()
    assert summary["habits_today"][0]["done"] is True
    assert summary["habits_completed"] == 1
    assert len(summary["week"]) == 7
    assert client.get("/api/wellness/progress", headers=users[1]["headers"]).json()["habits_today"] == []
    assert (
        client.put(
            "/api/wellness/habits/walk/" + day, headers=users[1]["headers"], json={"done": True}
        ).status_code
        == 404
    )


def test_initial_setup_is_atomic_and_sets_profile_goals_and_schedule(client, users):
    h = {**users[0]["headers"], "If-Match": "0"}
    body = {
        "settings": {"weekly_workouts": 4, "training_days": [1, 2, 4, 6], "onboarding_complete": True},
        "timezone": "Europe/London",
        "nutrition": {"calories": 2200, "protein": 130, "carbs": 250, "fat": 70},
        "goal_version": 0,
    }
    bad = client.post("/api/wellness/setup", headers=h, json={**body, "timezone": "Invalid/Zone"})
    assert bad.status_code == 422
    assert client.get("/api/wellness/settings", headers=h).json()["version"] == 0
    setup = client.post("/api/wellness/setup", headers=h, json=body)
    assert setup.status_code == 200, setup.text
    assert client.get("/api/profile", headers=h).json()["timezone"] == "Europe/London"
    assert client.get("/api/nutrition/goals", headers=h).json()["items"][0]["calories"] == 2200
    assert client.get("/api/wellness/settings", headers=h).json()["training_days"] == [1, 2, 4, 6]
    assert client.post("/api/wellness/setup", headers=h, json=body).status_code == 409


def test_favorites_validate_and_remain_private(client, users):
    h = users[0]["headers"]
    meal = {
        "title": "Mi desayuno",
        "occurred_at": now().isoformat(),
        "items": [{"name": "Avena", "grams": 50, "calories": 380, "protein": 10, "carbs": 60, "fat": 7}],
    }
    favorite = client.post(
        "/api/favorites", headers=h, json={"title": "Desayuno favorito", "kind": "nutrition", "data": meal}
    )
    assert favorite.status_code == 201, favorite.text
    ident = favorite.json()["id"]
    assert client.get("/api/favorites", headers=users[1]["headers"]).json()["items"] == []
    assert client.get("/api/favorites/" + ident, headers=users[1]["headers"]).status_code == 403
    assert (
        client.post(
            "/api/favorites",
            headers=h,
            json={"title": "Bad", "kind": "nutrition", "data": {**meal, "owner_id": "other"}},
        ).status_code
        == 422
    )


def test_shopping_list_template_applies_atomically_without_retry_duplicates(client, users):
    h = users[0]["headers"]
    favorite = client.post(
        "/api/favorites",
        headers=h,
        json={
            "title": "Compra semanal",
            "kind": "shopping_list",
            "data": {"items": [{"title": "Tomates", "quantity": 4}, {"title": "Yogur", "quantity": 6}]},
        },
    )
    assert favorite.status_code == 201, favorite.text
    ident = favorite.json()["id"]
    path = "/api/favorites/" + ident + "/apply"
    headers = {**h, "Idempotency-Key": "weekly-shopping-list"}
    assert client.post(path, headers=headers).json()["created"] == 2
    assert client.post(path, headers=headers).json()["created"] == 2
    assert len(client.get("/api/shopping", headers=h).json()["items"]) == 2
    assert (
        client.post(
            path, headers={**users[1]["headers"], "Idempotency-Key": "private-list-apply"}
        ).status_code
        == 403
    )


def test_copy_week_idempotent_private_and_pending(client, users):
    h = users[0]["headers"]
    day = now().date()
    monday = day - timedelta(days=day.weekday())
    task = client.post(
        "/api/tasks",
        headers=h,
        json={"title": "Preparar semana", "due_date": monday.isoformat(), "status": "done"},
    )
    assert task.status_code == 201
    body = {
        "source_start": monday.isoformat(),
        "target_start": (monday + timedelta(days=7)).isoformat(),
        "kinds": ["tasks"],
    }
    headers = {**h, "Idempotency-Key": "copy-my-week-1"}
    response = client.post("/api/planning/copy-week", headers=headers, json=body)
    assert response.status_code == 200, response.text
    assert response.json()["created"] == 1
    assert client.post("/api/planning/copy-week", headers=headers, json=body).json() == response.json()
    tasks = client.get("/api/tasks", headers=h).json()["items"]
    assert len(tasks) == 2
    assert tasks[0]["status"] == "pending"
    assert (
        client.post(
            "/api/planning/copy-week",
            headers={**users[1]["headers"], "Idempotency-Key": "copy-my-week-1"},
            json=body,
        ).json()["created"]
        == 0
    )
    assert (
        client.post(
            "/api/planning/copy-week",
            headers=headers,
            json={**body, "target_start": (monday + timedelta(days=14)).isoformat()},
        ).status_code
        == 409
    )


def test_search_filters_apply_before_pagination_and_are_private(client, users):
    h = users[0]["headers"]
    for title, priority in [("Manzanas", "low"), ("Comprar verduras", "high"), ("Comprar pan", "medium")]:
        client.post("/api/tasks", headers=h, json={"title": title, "priority": priority})
    result = client.get("/api/tasks?q=verduras&priority=high&status=pending&limit=1", headers=h)
    assert [r["title"] for r in result.json()["items"]] == ["Comprar verduras"]
    assert client.get("/api/tasks?q=Comprar", headers=users[1]["headers"]).json()["items"] == []


def test_long_shopping_lists_keep_exact_summary_counts_and_paginate(client, db, users):
    from app.database.models import ShoppingItem, ShoppingPurchase

    owner = users[0]["user"]["id"]
    db.add_all([ShoppingItem(owner_id=owner, title=f"Artículo {i}") for i in range(55)])
    db.add_all(
        [
            ShoppingPurchase(
                owner_id=owner,
                shopping_item_id="past-item",
                title=f"Compra {i}",
                quantity=1,
                unit="ud",
                category="Otros",
            )
            for i in range(55)
        ]
    )
    db.commit()
    h = users[0]["headers"]
    assert len(client.get("/api/shopping?status=pending&offset=50&limit=50", headers=h).json()["items"]) == 5
    assert len(client.get("/api/shopping/history?offset=50&limit=50", headers=h).json()["items"]) == 5
    summary = client.get("/api/summary/today", headers=h).json()
    assert summary["shopping"]["pending_count"] == 55
    assert len(summary["shopping"]["pending"]) == 20


def test_encrypted_backup_restore_is_atomic_private_and_repeatable(client, users):
    h = users[0]["headers"]
    client.post("/api/tasks", headers=h, json={"title": "Dato privado"})
    exported = client.post(
        "/api/backups/export", headers=h, json={"passphrase": "very-long-backup-passphrase"}
    )
    assert exported.status_code == 200, exported.text
    assert b"Dato privado" not in exported.content
    assert b"password_hash" not in exported.content
    upload = {"file": ("fitlife.fitlife", exported.content, "application/octet-stream")}
    restored = client.post(
        "/api/backups/restore",
        headers=users[1]["headers"],
        files=upload,
        data={"passphrase": "very-long-backup-passphrase"},
    )
    assert restored.status_code == 200, restored.text
    assert restored.json()["created"] == 1
    assert (
        client.post(
            "/api/backups/restore",
            headers=users[1]["headers"],
            files=upload,
            data={"passphrase": "very-long-backup-passphrase"},
        ).json()["created"]
        == 0
    )
    bad = client.post(
        "/api/backups/restore",
        headers=users[2]["headers"],
        files=upload,
        data={"passphrase": "wrong-password"},
    )
    assert bad.status_code == 422
    assert client.get("/api/tasks", headers=users[2]["headers"]).json()["items"] == []
    corrupt = {"file": ("bad.fitlife", exported.content[:-5] + b"XXXXX", "application/octet-stream")}
    assert (
        client.post(
            "/api/backups/restore",
            headers=users[2]["headers"],
            files=corrupt,
            data={"passphrase": "very-long-backup-passphrase"},
        ).status_code
        == 422
    )


def test_reminders_are_persistent_and_private(client, users):
    body = {"title": "Salir a caminar", "remind_at": now().isoformat(), "repeat": "daily"}
    result = client.post("/api/reminders", headers=users[0]["headers"], json=body)
    assert result.status_code == 201, result.text
    assert (
        client.get("/api/reminders", headers=users[0]["headers"]).json()["items"][0]["title"] == body["title"]
    )
    assert client.get("/api/reminders", headers=users[1]["headers"]).json()["items"] == []
    assert (
        client.post(
            "/api/reminders", headers=users[0]["headers"], json={**body, "repeat": "secondly"}
        ).status_code
        == 422
    )


def test_copy_week_respects_dst_and_skips_recurrent_events(client, users):
    h = users[0]["headers"]
    event = {
        "title": "Paseo",
        "start_at": "2026-03-22T10:00:00+01:00",
        "end_at": "2026-03-22T11:00:00+01:00",
        "timezone": "Europe/Madrid",
    }
    client.post("/api/calendar", headers=h, json=event)
    client.post(
        "/api/calendar", headers=h, json={**event, "title": "Diario", "recurrence": ["RRULE:FREQ=DAILY"]}
    )
    body = {"source_start": "2026-03-16", "target_start": "2026-03-23", "kinds": ["calendar"]}
    result = client.post(
        "/api/planning/copy-week", headers={**h, "Idempotency-Key": "dst-march-copy"}, json=body
    )
    assert result.status_code == 200, result.text
    assert result.json() == {"created": 1, "recurring_skipped": 1}
    events = client.get("/api/calendar", headers=h).json()["items"]
    from datetime import datetime

    copied = next(e for e in events if e["title"] == "Paseo" and e["start_at"].startswith("2026-03-29"))
    assert datetime.fromisoformat(copied["start_at"]).astimezone(ZoneInfo("Europe/Madrid")).hour == 10
    client.post(
        "/api/calendar",
        headers=h,
        json={
            **event,
            "title": "Hora inexistente",
            "start_at": "2026-03-22T02:30:00+01:00",
            "end_at": "2026-03-22T04:30:00+01:00",
        },
    )
    assert (
        client.post(
            "/api/planning/copy-week", headers={**h, "Idempotency-Key": "dst-invalid-copy"}, json=body
        ).status_code
        == 422
    )


def test_backup_preserves_purchase_history_and_workout_relationships(client, users):
    h = users[0]["headers"]
    routine = client.post(
        "/api/routine",
        headers=h,
        json={
            "title": "Rutina",
            "week_start": "2026-11-02",
            "days": [{"day": 1, "exercises": [{"name": "Remo", "sets": 3, "reps": 10}]}],
        },
    ).json()
    client.post(
        "/api/workouts",
        headers=h,
        json={
            "title": "Sesión",
            "duration_minutes": 45,
            "occurred_at": now().isoformat(),
            "routine_id": routine["id"],
        },
    )
    item = client.post("/api/shopping", headers=h, json={"title": "Avena"}).json()
    client.post("/api/shopping/" + item["id"] + "/purchase", headers={**h, "If-Match": "1"})
    raw = client.post(
        "/api/backups/export", headers=h, json={"passphrase": "very-long-backup-passphrase"}
    ).content
    target = users[1]["headers"]
    result = client.post(
        "/api/backups/restore",
        headers=target,
        files={"file": ("copy.fitlife", raw)},
        data={"passphrase": "very-long-backup-passphrase"},
    )
    assert result.status_code == 200, result.text
    workout = client.get("/api/workouts", headers=target).json()["items"][0]
    restored = client.get("/api/routine", headers=target).json()["items"][0]
    assert workout["routine_id"] == restored["id"] != routine["id"]
    assert client.get("/api/shopping/history", headers=target).json()["items"][0]["title"] == "Avena"
    assert client.get("/api/shopping", headers=target).json()["items"][0]["status"] == "purchased"


def test_weekly_stats_exclude_future_sessions_and_nutrition_uses_grams(client, users, monkeypatch):
    h = users[0]["headers"]
    moment = now().replace(hour=10, minute=0, second=0, microsecond=0)
    monkeypatch.setattr("app.services.personal.now", lambda: moment)
    monkeypatch.setattr("app.services.summary.now", lambda: moment)
    client.post(
        "/api/workouts",
        headers=h,
        json={
            "title": "Futuro",
            "occurred_at": (moment + timedelta(hours=1)).isoformat(),
            "duration_minutes": 30,
        },
    )
    assert client.get("/api/progress/stats", headers=h).json()["sessions"] == 0
    assert client.get("/api/wellness/progress", headers=h).json()["weekly_sessions"] == 0
    assert client.get("/api/summary/today", headers=h).json()["workouts"] == []
    client.post(
        "/api/nutrition",
        headers=h,
        json={
            "title": "Comida",
            "occurred_at": moment.isoformat(),
            "items": [{"name": "Arroz", "grams": 50, "calories": 350}],
        },
    )
    stats = client.get("/api/wellness/progress", headers=h).json()
    assert sum(d["calories"] for d in stats["week"]) == 175
