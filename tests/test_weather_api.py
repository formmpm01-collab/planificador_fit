from copy import deepcopy
import json

import pytest

from app.domain.errors import DomainError
from app.services import weather


def payload():
    return {'current': {'time': '2026-12-06T10:00', 'temperature_2m': 12.5,
                        'wind_speed_10m': 8.0, 'weather_code': 2},
            'current_units': {'temperature_2m': '°C', 'wind_speed_10m': 'km/h'},
            'daily_units': {'temperature_2m_max': '°C', 'temperature_2m_min': '°C',
                            'precipitation_probability_max': '%'},
            'daily': {'time': ['2026-12-06', '2026-12-07', '2026-12-08'],
                      'temperature_2m_max': [16, 17, 15], 'temperature_2m_min': [5, 6, 4],
                      'precipitation_probability_max': [10, 20, 40]}}


def test_weather_cache_is_bounded_and_expires_without_extending_observation_time():
    calls = []
    clock = [0]
    service = weather.WeatherService(fetcher=lambda city: calls.append(city) or payload(),
                                     clock=lambda: clock[0])
    first = service.forecast('madrid')
    again = service.forecast('madrid')
    assert not first.cached and again.cached
    assert first.retrieved_at == again.retrieved_at
    assert first.observed_at.utcoffset().total_seconds() == 3600
    assert len(calls) == 1
    clock[0] = 601
    assert not service.forecast('madrid').cached
    assert len(calls) == 2
    assert first.days[0].temperature_max_c == 16
    assert first.days[0].rain_probability_percent == 10


@pytest.mark.parametrize('bad', ['units', 'missing', 'inverted', 'probability', 'nan', 'dates'])
def test_weather_rejects_malformed_provider_data(bad):
    data = deepcopy(payload())
    if bad == 'units':
        data['current_units']['temperature_2m'] = '°F'
    elif bad == 'missing':
        data['daily']['time'].pop()
    elif bad == 'inverted':
        data['daily']['temperature_2m_min'][0] = 40
    elif bad == 'probability':
        data['daily']['precipitation_probability_max'][0] = 101
    elif bad == 'nan':
        data['current']['temperature_2m'] = float('nan')
    else:
        data['daily']['time'][1] = '2026-12-06'
    with pytest.raises(DomainError) as error:
        weather.WeatherService(fetcher=lambda city: data).forecast('madrid')
    assert error.value.status == 503


def test_weather_failure_is_not_cached_and_does_not_leak_provider_exception(caplog):
    calls = []
    def broken(city):
        calls.append(city)
        raise TimeoutError('secret medical data must not appear')
    service = weather.WeatherService(fetcher=broken)
    for _ in range(2):
        with pytest.raises(DomainError) as error:
            service.forecast('madrid')
        assert 'secret' not in str(error.value)
    assert len(calls) == 2
    assert 'secret medical' not in caplog.text


def test_weather_transport_uses_fixed_https_origin_no_credentials_and_bounded_body(monkeypatch):
    seen = {}
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def read(self, size):
            seen['size'] = size
            return json.dumps(payload()).encode()
    class Opener:
        def open(self, request, timeout):
            seen.update(url=request.full_url, headers=dict(request.header_items()), timeout=timeout)
            return Response()
    monkeypatch.setattr(weather, 'build_opener', lambda *args: Opener())
    assert weather.fetch_weather('madrid')['current']['temperature_2m'] == 12.5
    assert seen['url'].startswith('https://api.open-meteo.com/v1/forecast?')
    assert 'latitude=40.4168' in seen['url']
    assert not any(key.lower() in ('authorization', 'cookie') for key in seen['headers'])
    assert seen['timeout'] == 5
    assert seen['size'] == 65537
    assert weather.NoRedirect().redirect_request(None, None, 302, '', {}, 'http://localhost') is None


def test_weather_rejects_oversized_external_response(monkeypatch):
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def read(self, size): return b'x' * size
    class Opener:
        def open(self, *args, **kwargs): return Response()
    monkeypatch.setattr(weather, 'build_opener', lambda *args: Opener())
    with pytest.raises(ValueError):
        weather.fetch_weather('madrid')


def test_weather_api_requires_auth_validates_city_and_releases_read_transaction(client, users, monkeypatch, db):
    calls = []
    def external(city):
        assert not db.in_transaction(), 'Do not hold the identity read transaction during network I/O'
        calls.append(city)
        return weather.WeatherService(fetcher=lambda city: payload()).forecast(city)
    monkeypatch.setattr(weather.service, 'forecast', external)
    assert client.get('/api/weather?city=madrid').status_code == 401
    headers = users[0]['headers']
    assert client.get('/api/weather?city=http://localhost', headers=headers).status_code == 422
    response = client.get('/api/weather?city=madrid', headers=headers)
    assert response.status_code == 200
    assert response.json()['city'] == 'Madrid'
    assert response.headers['cache-control'] == 'no-store'
    assert calls == ['madrid']


def test_weather_can_be_disabled_without_network_call(client, users, monkeypatch):
    from app.core.config import get_settings
    monkeypatch.setattr(get_settings(), 'external_weather_enabled', False)
    monkeypatch.setattr(weather.service, 'forecast', lambda city: pytest.fail('External call while disabled'))
    response = client.get('/api/weather?city=madrid', headers=users[0]['headers'])
    assert response.status_code == 503
    assert response.json()['error']['code'] == 'weather_disabled'


def test_weather_outage_does_not_break_local_summary(client, users, monkeypatch):
    def fail(city):
        raise DomainError('Previsión no disponible', 503, 'weather_unavailable')
    monkeypatch.setattr(weather.service, 'forecast', fail)
    assert client.get('/api/weather?city=madrid', headers=users[0]['headers']).status_code == 503
    assert client.get('/api/summary/today', headers=users[0]['headers']).status_code == 200
