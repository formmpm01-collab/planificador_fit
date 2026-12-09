"""AEMET public XML forecasts. Fixed HTTPS destinations, bounded cache and no credentials."""

from datetime import datetime, UTC, time, timedelta
import logging
import json
import ssl
from collections import OrderedDict
from threading import RLock
from time import monotonic
from urllib.request import Request, build_opener, ProxyHandler, HTTPSHandler, HTTPRedirectHandler
from defusedxml import ElementTree as ET
from defusedxml.common import DefusedXmlException
from zoneinfo import ZoneInfo
from app.domain.errors import DomainError
from app.schemas.weather import Forecast, ForecastDay, ForecastHour
from app.services.municipalities import municipality, timezone_for

ALIASES = {
    "madrid": "28079",
    "barcelona": "08019",
    "valencia": "46250",
    "sevilla": "41091",
    "bilbao": "48020",
    "las-palmas": "35016",
}
log = logging.getLogger("fitlife")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _get_xml(code, hourly=False):
    municipality(code)
    path = f"municipios_h/localidad_h_{code}.xml" if hourly else f"municipios/localidad_{code}.xml"
    request = Request(
        "https://www.aemet.es/xml/" + path, headers={"Accept": "application/xml", "User-Agent": "FitLife/1.3"}
    )
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=ssl.create_default_context()), NoRedirect())
    with opener.open(request, timeout=5) as response:  # nosec B310
        content = response.read(524289)
    if len(content) > 524288:
        raise ValueError("Respuesta excesiva")
    return content


def fetch_weather(code):
    daily = _get_xml(code)
    try:
        hourly = _get_xml(code, True)
    except OSError, ValueError:
        hourly = None
    return daily, hourly


def _xml(content, code):
    if not isinstance(content, bytes) or len(content) > 524288:
        raise ValueError("XML inválido")
    if b"\x00" in content or b"<!DOCTYPE" in content.upper() or b"<!ENTITY" in content.upper():
        raise ValueError("Declaración XML no permitida")
    try:
        root = ET.fromstring(content, forbid_dtd=True, forbid_entities=True, forbid_external=True)
    except (ET.ParseError, DefusedXmlException):
        raise ValueError("XML inválido") from None
    if root.tag != "root" or root.get("id") != code:
        raise ValueError("Municipio XML no coincide")
    return root


def _number(node):
    return float(node.text) if node is not None and node.text and node.text.strip() else None


def _period(nodes):
    populated = [n for n in nodes if n.text and n.text.strip()]
    return next((n for n in populated if n.get("periodo") == "00-24"), populated[0] if populated else None)


def _days(root, today):
    result = []
    for node in root.findall("prediccion/dia"):
        day = datetime.fromisoformat(node.attrib["fecha"]).date()
        if day < today:
            continue
        sky = _period(node.findall("estado_cielo"))
        rain = [_number(r) for r in node.findall("prob_precipitacion") if _number(r) is not None]
        result.append(
            ForecastDay(
                date=day,
                temperature_min_c=_number(node.find("temperatura/minima")),
                temperature_max_c=_number(node.find("temperatura/maxima")),
                rain_probability_percent=max(rain) if rain else None,
                sky_code=sky.text if sky is not None else "",
                sky_description=sky.get("descripcion", "") if sky is not None else "",
            )
        )
    return result[:7]


def _hours(content, code, moment):
    if content is None:
        return [], None
    root = _xml(content, code)
    zone = ZoneInfo(timezone_for(code))
    start = moment.astimezone(zone).replace(minute=0, second=0, microsecond=0)
    result = []
    wind = None
    for day in root.findall("prediccion/dia"):
        date = datetime.fromisoformat(day.attrib["fecha"]).date()
        for temp in day.findall("temperatura"):
            hour = int(temp.get("periodo", "-1"))
            at = datetime.combine(date, time(0), tzinfo=zone) + timedelta(hours=hour)
            if not 0 <= hour <= 23 or at < start or _number(temp) is None:
                continue
            sky = next(
                (n for n in day.findall("estado_cielo") if n.get("periodo") == temp.get("periodo")), None
            )
            result.append(
                ForecastHour(
                    at=at,
                    temperature_c=_number(temp),
                    sky_code=sky.text or "" if sky is not None else "",
                    sky_description=sky.get("descripcion", "") if sky is not None else "",
                )
            )
            if wind is None:
                wind_node = next(
                    (n for n in day.findall("viento") if n.get("periodo") == temp.get("periodo")), None
                )
                wind = _number(wind_node.find("velocidad")) if wind_node is not None else None
    result.sort(key=lambda h: h.at)
    return result[:12], wind


def normalize_aemet(daily, hourly, code, moment):
    place = municipality(code)
    zone = timezone_for(code)
    root = _xml(daily, code)
    issued = root.findtext("elaborado")
    if not issued:
        raise ValueError("Falta fecha de elaboración")
    datetime.fromisoformat(issued)
    days = _days(root, moment.astimezone(ZoneInfo(zone)).date())
    if not days:
        raise ValueError("Previsión sin fechas vigentes")
    try:
        hours, wind = _hours(hourly, code, moment)
    except ValueError, KeyError, TypeError:
        hours, wind = [], None
    current = hours[0] if hours else None
    return Forecast(
        city=place["name"],
        municipality=code,
        timezone=zone,
        issued_at=issued,
        retrieved_at=moment,
        forecast_at=current.at if current else None,
        temperature_c=current.temperature_c if current else days[0].temperature_max_c,
        wind_kmh=wind,
        sky_code=current.sky_code if current else days[0].sky_code,
        sky_description=current.sky_description if current else days[0].sky_description,
        days=days,
        hours=hours,
    )


class WeatherService:
    def __init__(self, fetcher=fetch_weather, clock=monotonic, now=lambda: datetime.now(UTC)):
        self.fetcher, self.clock, self.now = fetcher, clock, now
        self._cache, self._lock = OrderedDict(), RLock()

    def forecast(self, code):
        code = ALIASES.get(code, code)
        try:
            municipality(code)
        except ValueError:
            raise DomainError("Selecciona un municipio válido", 422, "validation") from None
        with self._lock:
            entry = self._cache.get(code)
            if (
                entry
                and self.clock() - entry[0] < 1800
                and entry[1].days[0].date == self.now().astimezone(ZoneInfo(timezone_for(code))).date()
            ):
                self._cache.move_to_end(code)
                return entry[1].model_copy(deep=True, update={"cached": True})
            try:
                daily, hourly = self.fetcher(code)
                result = normalize_aemet(daily, hourly, code, self.now())
            except (OSError, ValueError, KeyError, TypeError) as error:
                log.warning(
                    json.dumps(
                        {
                            "event": "weather_fetch",
                            "outcome": "unavailable",
                            "exception_type": type(error).__name__,
                        }
                    )
                )
                raise DomainError(
                    "AEMET no está disponible ahora. Tu resumen sigue funcionando.",
                    503,
                    "weather_unavailable",
                ) from None
            self._cache[code] = (self.clock(), result)
            if len(self._cache) > 64:
                self._cache.popitem(last=False)
            return result.model_copy(deep=True)


service = WeatherService()
