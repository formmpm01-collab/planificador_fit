"""Optional public weather data. No identity, records, credentials or arbitrary URLs leave FitLife."""
from datetime import datetime, UTC
import json
import logging
import ssl
from threading import RLock
from time import monotonic
from urllib.parse import urlencode
from urllib.request import build_opener, ProxyHandler, HTTPSHandler, HTTPRedirectHandler, Request
from zoneinfo import ZoneInfo

from app.domain.errors import DomainError
from app.schemas.weather import Forecast, ForecastDay

CITIES = {
    'madrid': ('Madrid', 40.4168, -3.7038, 'Europe/Madrid'),
    'barcelona': ('Barcelona', 41.3874, 2.1686, 'Europe/Madrid'),
    'valencia': ('Valencia', 39.4699, -0.3763, 'Europe/Madrid'),
    'sevilla': ('Sevilla', 37.3891, -5.9845, 'Europe/Madrid'),
    'bilbao': ('Bilbao', 43.2630, -2.9350, 'Europe/Madrid'),
    'las-palmas': ('Las Palmas de Gran Canaria', 28.1235, -15.4363, 'Atlantic/Canary'),
}
log = logging.getLogger('fitlife')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_weather(city):
    _, latitude, longitude, zone = CITIES[city]
    params = urlencode({'latitude': latitude, 'longitude': longitude, 'timezone': zone,
                        'current': 'temperature_2m,wind_speed_10m,weather_code',
                        'daily': 'temperature_2m_max,temperature_2m_min,precipitation_probability_max',
                        'forecast_days': 3, 'temperature_unit': 'celsius', 'wind_speed_unit': 'kmh'})
    request = Request('https://api.open-meteo.com/v1/forecast?' + params,
                      headers={'Accept': 'application/json', 'User-Agent': 'FitLife/1.2'})
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=ssl.create_default_context()), NoRedirect())
    # Fixed HTTPS host and coordinates from a closed city allow-list. No user-supplied URL.
    with opener.open(request, timeout=5) as response:  # nosec B310
        data = response.read(65537)
    if len(data) > 65536:
        raise ValueError('Respuesta meteorológica demasiado grande')
    return json.loads(data)


def normalize(raw, city):
    name, _, _, zone = CITIES[city]
    if raw['current_units']['temperature_2m'] != '°C' or raw['current_units']['wind_speed_10m'] != 'km/h':
        raise ValueError('Unidades no compatibles')
    units = raw['daily_units']
    if (units['temperature_2m_max'], units['temperature_2m_min'], units['precipitation_probability_max']) != ('°C', '°C', '%'):
        raise ValueError('Unidades no compatibles')
    daily = raw['daily']
    rows = zip(daily['time'], daily['temperature_2m_max'], daily['temperature_2m_min'],
               daily['precipitation_probability_max'], strict=True)
    current = raw['current']
    observed = datetime.fromisoformat(current['time'])
    if observed.tzinfo is None:
        observed = observed.replace(tzinfo=ZoneInfo(zone))
    return Forecast(city=name, timezone=zone, observed_at=observed, retrieved_at=datetime.now(UTC),
                    temperature_c=current['temperature_2m'], wind_kmh=current['wind_speed_10m'],
                    weather_code=current['weather_code'],
                    days=[ForecastDay(date=d, temperature_max_c=hi, temperature_min_c=lo,
                                      rain_probability_percent=rain) for d, hi, lo, rain in rows])


class WeatherService:
    def __init__(self, fetcher=fetch_weather, clock=monotonic):
        self.fetcher, self.clock = fetcher, clock
        self._cache, self._lock = {}, RLock()

    def forecast(self, city):
        if city not in CITIES:
            raise DomainError('Ciudad no admitida', 422, 'validation')
        with self._lock:
            entry = self._cache.get(city)
            if entry and self.clock() - entry[0] < 600:
                return entry[1].model_copy(deep=True, update={'cached': True})
            try:
                result = normalize(self.fetcher(city), city)
            except (OSError, ValueError, TypeError, KeyError) as error:
                log.warning(json.dumps({'event': 'weather_fetch', 'outcome': 'unavailable',
                                        'exception_type': type(error).__name__}))
                raise DomainError('No se pudo consultar el tiempo. Puedes seguir usando FitLife y reintentar.',
                                  503, 'weather_unavailable') from None
            self._cache[city] = (self.clock(), result)
            log.info('{"event":"weather_fetch","outcome":"completed"}')
            return result.model_copy(deep=True)


service = WeatherService()
