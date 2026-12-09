from datetime import datetime, UTC, timedelta
import pytest


@pytest.mark.parametrize("kind", ["workouts", "nutrition"])
def test_history_orders_by_activity_not_insertion_with_stable_pages(client, users, kind):
    headers = users[0]["headers"]
    other = users[1]["headers"]
    now = datetime(2026, 12, 8, 12, tzinfo=UTC)

    def create(title, when):
        data = {"title": title, "occurred_at": when}
        if kind == "nutrition":
            data["items"] = [{"name": "Avena", "grams": 50, "calories": 370}]
        response = client.post("/api/" + kind, headers=headers, json=data)
        assert response.status_code == 201
        return response.json()["id"]

    recent = create("Reciente", now.isoformat())
    older = create("Importado antiguo", (now - timedelta(days=20)).isoformat())
    if kind == "workouts":
        create("Sin fecha", None)
    first = client.get("/api/" + kind + "?limit=1", headers=headers).json()["items"]
    assert first[0]["id"] == recent
    second = client.get("/api/" + kind + "?limit=1&offset=1", headers=headers).json()["items"]
    assert second[0]["id"] == older
    assert client.get("/api/" + kind, headers=other).json()["items"] == []
    day = now.date().isoformat()
    assert [
        r["id"]
        for r in client.get("/api/" + kind + "?start=" + day + "&end=" + day, headers=headers).json()["items"]
    ] == [recent]
