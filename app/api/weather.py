from fastapi import APIRouter, Query, Header
from pydantic import Field, field_validator
from sqlalchemy import update
from app.api.deps import DB, Actor
from app.core.config import get_settings
from app.domain.errors import DomainError
from app.database.models import User, Audit
from app.schemas.resources import Input
from app.schemas.weather import Forecast
from app.services import weather, municipalities

router = APIRouter(prefix="/api", tags=["Tiempo AEMET"])


class LocationIn(Input):
    municipality: str | None = Field(default=None, pattern=r"^\d{5}$")

    @field_validator("municipality")
    @classmethod
    def known(cls, value):
        if value is not None:
            municipalities.municipality(value)
        return value


class Coordinates(Input):
    latitude: float = Field(ge=-90, le=90, allow_inf_nan=False)
    longitude: float = Field(ge=-180, le=180, allow_inf_nan=False)


@router.get("/weather/municipalities")
def search(q: str = Query("", max_length=80)):
    return {"items": municipalities.search(q)}


@router.post("/weather/locate")
def locate(body: Coordinates):
    return municipalities.locate(body.latitude, body.longitude)


@router.get("/weather/location")
def location(actor: Actor):
    return {
        "municipality": municipalities.municipality(actor.weather_municipality)
        if actor.weather_municipality
        else None,
        "version": actor.weather_version,
    }


@router.put("/weather/location")
def save_location(body: LocationIn, db: DB, actor: Actor, if_match: str = Header()):
    try:
        version = int(if_match.strip('"'))
    except ValueError:
        raise DomainError("Versión inválida", 422, "validation") from None
    owner = actor.id
    result = db.execute(
        update(User)
        .where(User.id == owner, User.weather_version == version)
        .values(weather_municipality=body.municipality, weather_version=User.weather_version + 1)
    )
    if result.rowcount != 1:
        db.rollback()
        raise DomainError("La ubicación ha cambiado. Recarga antes de guardar.", 409, "version_conflict")
    db.add(
        Audit(
            actor_id=owner,
            owner_id=owner,
            resource="weather_location",
            resource_id=owner,
            action="updated",
            snapshot=None,
        )
    )
    db.commit()
    db.refresh(actor)
    return location(actor)


@router.get("/weather", response_model=Forecast)
def forecast(db: DB, actor: Actor, city: str | None = Query(None, max_length=30)):
    code = weather.ALIASES.get(city, city) if city else actor.weather_municipality
    db.rollback()
    if not get_settings().external_weather_enabled:
        raise DomainError("El tiempo está desactivado en esta instalación.", 503, "weather_disabled")
    if code is None:
        raise DomainError("Elige tu municipio para ver el tiempo.", 409, "location_required")
    return weather.service.forecast(code)
