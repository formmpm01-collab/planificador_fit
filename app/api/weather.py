from fastapi import APIRouter, Query
from app.api.deps import DB, Actor
from app.core.config import get_settings
from app.domain.errors import DomainError
from app.schemas.weather import City, Forecast
from app.services.weather import service

router = APIRouter(prefix='/api', tags=['Servicios externos'])


@router.get('/weather', response_model=Forecast, responses={503: {'description': 'Proveedor no disponible o desactivado'}})
def forecast(db: DB, actor: Actor, city: City = Query()):
    # Authentication only reads identity. End that read transaction before network I/O.
    db.rollback()
    if not get_settings().external_weather_enabled:
        raise DomainError('La consulta externa del tiempo está desactivada.', 503, 'weather_disabled')
    return service.forecast(city)
