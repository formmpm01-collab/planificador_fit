from datetime import datetime, UTC
from pathlib import Path
import pytest
from app.services import weather

FIXTURES = Path(__file__).parent / "fixtures/aemet"


def test_aemet_xml_is_forecast_not_observation_and_keeps_source_dates():
    result = weather.normalize_aemet(
        (FIXTURES / "daily.xml").read_bytes(),
        (FIXTURES / "hourly.xml").read_bytes(),
        "28079",
        datetime(2026, 12, 6, 19, 30, tzinfo=UTC),
    )
    assert result.source == "AEMET"
    assert result.city == "Madrid" and result.temperature_c == 9
    assert result.sky_code == "16n"
    assert result.issued_at == "2026-12-06T19:03:09"
    assert result.forecast_at.isoformat() == "2026-12-06T20:00:00+01:00"
    assert result.days[0].temperature_min_c == 4
    assert len(result.days) >= 3 and result.hours


@pytest.mark.parametrize("bad", [b'<!DOCTYPE x [<!ENTITY x "bad">]><root/>', b"<root/>", b"not xml"])
def test_aemet_rejects_entities_missing_fields_and_invalid_xml(bad):
    with pytest.raises((ValueError, TypeError)):
        weather.normalize_aemet(bad, None, "28079", datetime(2026, 12, 6, tzinfo=UTC))


def test_registration_saves_only_chosen_municipality_and_isolates_location(client, users):
    result = client.post(
        "/api/auth/register",
        json={
            "email": "weather@example.com",
            "name": "Elena",
            "password": "Synthetic-location-2026!",
            "municipality": "35016",
        },
    )
    assert result.status_code == 201, result.text
    h = {"Authorization": "Bearer " + result.json()["access_token"]}
    loc = client.get("/api/weather/location", headers=h).json()
    assert loc["municipality"]["id"] == "35016"
    assert not {"latitude", "longitude"} & set(loc)
    assert client.get("/api/weather/location", headers=users[0]["headers"]).json()["municipality"] is None
    wrong = client.put(
        "/api/weather/location", headers={**h, "If-Match": "0"}, json={"municipality": "28079"}
    )
    assert wrong.status_code == 409
    saved = client.put(
        "/api/weather/location",
        headers={**h, "If-Match": str(loc["version"])},
        json={"municipality": "28079"},
    )
    assert saved.status_code == 200
    assert (
        client.put(
            "/api/weather/location",
            headers={**h, "If-Match": str(saved.json()["version"])},
            json={"municipality": None},
        ).status_code
        == 200
    )
    assert client.get("/api/weather/location", headers=h).json()["municipality"] is None


@pytest.mark.parametrize("value", ["99999", "../../etc/passwd", "Madrid"])
def test_registration_rejects_unknown_municipality(client, value):
    result = client.post(
        "/api/auth/register",
        json={
            "email": "invalid@example.com",
            "name": "QA",
            "password": "Synthetic-location-2026!",
            "municipality": value,
        },
    )
    assert result.status_code == 422


def test_public_municipality_search_and_private_automatic_forecast(client, users, monkeypatch):
    found = client.get("/api/weather/municipalities?q=coruna").json()["items"]
    assert any(x["id"] == "15030" for x in found)
    h = users[0]["headers"]
    assert client.get("/api/weather", headers=h).status_code == 409
    client.put("/api/weather/location", headers={**h, "If-Match": "0"}, json={"municipality": "28079"})
    monkeypatch.setattr(
        weather.service,
        "forecast",
        lambda code: weather.normalize_aemet(
            (FIXTURES / "daily.xml").read_bytes(), None, code, datetime(2026, 12, 6, tzinfo=UTC)
        ),
    )
    assert client.get("/api/weather", headers=h).json()["source"] == "AEMET"
    assert client.get("/api/weather").status_code == 401
