"""Public AEMET municipality catalogue; never stores coordinates or street addresses."""

from functools import lru_cache
import json
from pathlib import Path
import unicodedata
from urllib.parse import urlencode
from urllib.request import Request, build_opener, ProxyHandler, HTTPSHandler
import ssl
import certifi
from app.domain.errors import DomainError


def folded(value):
    return "".join(c for c in unicodedata.normalize("NFD", value.casefold()) if not unicodedata.combining(c))


@lru_cache(maxsize=1)
def catalogue():
    return {
        row["id"]: row
        for row in json.loads(
            (Path(__file__).resolve().parents[1] / "static/data/aemet-municipalities.json").read_text()
        )
    }


def municipality(code):
    row = catalogue().get(code)
    if row is None:
        raise ValueError("Selecciona un municipio válido de España")
    return dict(row)


def search(query):
    q = folded(query.strip())
    if len(q) < 2:
        return []
    matches = [row for row in catalogue().values() if q in folded(row["name"] + " " + row["province"])]
    matches.sort(
        key=lambda row: (q not in folded(row["name"]), not folded(row["name"]).startswith(q), row["name"])
    )
    return [dict(row) for row in matches[:20]]


def timezone_for(code):
    return "Atlantic/Canary" if code[:2] in ("35", "38") else "Europe/Madrid"


def locate(latitude, longitude):
    from app.services.weather import NoRedirect

    params = urlencode({"lat": round(latitude, 2), "lon": round(longitude, 2)})
    request = Request(
        "https://www.cartociudad.es/geocoder/api/geocoder/reverseGeocode?" + params,
        headers={"Accept": "application/json", "User-Agent": "FitLife/1.3"},
    )
    opener = build_opener(
        ProxyHandler({}),
        HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())),
        NoRedirect(),
    )
    try:
        with opener.open(request, timeout=5) as response:  # nosec B310
            content = response.read(65537)
        if len(content) > 65536:
            raise ValueError("Response too large")
        data = json.loads(content)
        return municipality(str(data["muniCode"]).zfill(5))
    except OSError, ValueError, TypeError, KeyError:
        raise DomainError(
            "No pudimos identificar tu municipio. Puedes buscarlo por su nombre.", 503, "location_unavailable"
        ) from None
