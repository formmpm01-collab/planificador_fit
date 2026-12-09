from datetime import datetime, UTC
from pathlib import Path
import pytest
from app.services import weather, municipalities
from app.domain.errors import DomainError

FIXTURE = Path(__file__).parent / "fixtures/aemet"


def data():
    return (FIXTURE / "daily.xml").read_bytes(), (FIXTURE / "hourly.xml").read_bytes()


def test_aemet_cache_expires_without_extending_source_date():
    calls = []
    clock = [0]
    service = weather.WeatherService(
        fetcher=lambda code: calls.append(code) or data(),
        clock=lambda: clock[0],
        now=lambda: datetime(2026, 12, 6, 19, 30, tzinfo=UTC),
    )
    first = service.forecast("28079")
    again = service.forecast("28079")
    assert first.source == "AEMET" and not first.cached and again.cached
    assert first.issued_at == again.issued_at and first.retrieved_at == again.retrieved_at
    assert len(calls) == 1
    clock[0] = 1801
    assert not service.forecast("28079").cached and len(calls) == 2
    with pytest.raises(DomainError):
        service.forecast("../../etc/passwd")


def test_weather_failure_not_cached_and_does_not_log_provider_payload(caplog):
    calls = []

    def fail(code):
        calls.append(code)
        raise TimeoutError("secret coordinates must not appear")

    service = weather.WeatherService(fetcher=fail)
    for _ in range(2):
        with pytest.raises(DomainError):
            service.forecast("28079")
    assert len(calls) == 2 and "secret coordinates" not in caplog.text


def test_aemet_transport_has_fixed_origin_limit_timeout_and_no_credentials(monkeypatch):
    seen = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self, size):
            seen["limit"] = size
            return data()[0]

    class Opener:
        def open(self, request, timeout):
            seen.update(url=request.full_url, timeout=timeout, headers=dict(request.header_items()))
            return Response()

    monkeypatch.setattr(weather, "build_opener", lambda *args: Opener())
    assert weather._get_xml("28079") == data()[0]
    assert seen["url"] == "https://www.aemet.es/xml/municipios/localidad_28079.xml"
    assert seen["limit"] == 524289 and seen["timeout"] == 5
    assert not any(k.lower() in ("authorization", "cookie") for k in seen["headers"])
    assert weather.NoRedirect().redirect_request(None, None, 302, "", {}, "http://localhost") is None


def test_geocoder_uses_approximate_coordinates_and_returns_only_municipality(monkeypatch):
    seen = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self, size):
            return b'{"muniCode":"28079","address":"private address discarded"}'

    class Opener:
        def open(self, request, timeout):
            seen["url"] = request.full_url
            return Response()

    monkeypatch.setattr(municipalities, "build_opener", lambda *args: Opener())
    result = municipalities.locate(40.4168, -3.7038)
    assert result == {"id": "28079", "name": "Madrid", "province": "Madrid"}
    assert "lat=40.42" in seen["url"] and "lon=-3.7" in seen["url"]
    assert "40.4168" not in seen["url"]


def test_weather_requires_auth_and_enabled_setting_and_does_not_break_summary(client, users, monkeypatch):
    from app.core.config import get_settings

    h = users[0]["headers"]
    assert client.get("/api/weather").status_code == 401
    monkeypatch.setattr(get_settings(), "external_weather_enabled", False)
    assert client.get("/api/weather?city=madrid", headers=h).status_code == 503
    assert client.get("/api/summary/today", headers=h).status_code == 200


@pytest.mark.parametrize(
    "bad",
    [
        {"latitude": 91, "longitude": 0},
        {"latitude": 40, "longitude": 181},
        {"latitude": 40, "longitude": -3, "owner_id": "x"},
    ],
)
def test_geocoder_rejects_invalid_coordinates_and_extra_fields(client, bad):
    assert client.post("/api/weather/locate", json=bad).status_code == 422


def test_aemet_cache_never_labels_yesterday_as_today_across_midnight():
    moment = [datetime(2026, 12, 6, 22, 59, tzinfo=UTC)]
    calls = []
    service = weather.WeatherService(
        fetcher=lambda code: calls.append(code) or data(), clock=lambda: 1, now=lambda: moment[0]
    )
    assert service.forecast("28079").days[0].date.isoformat() == "2026-12-06"
    moment[0] = datetime(2026, 12, 6, 23, 1, tzinfo=UTC)
    assert service.forecast("28079").days[0].date.isoformat() == "2026-12-07"
    assert len(calls) == 2


def test_aemet_xml_rejects_utf16_entity_declarations():
    xml = '<!DOCTYPE root [<!ENTITY x "entity">]><root id="28079">&x;</root>'.encode("utf-16")
    with pytest.raises(ValueError):
        weather._xml(xml, "28079")
