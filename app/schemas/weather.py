from datetime import date
from typing import Literal
from pydantic import AwareDatetime, Field, model_validator
from app.schemas.resources import Input

City = Literal['madrid', 'barcelona', 'valencia', 'sevilla', 'bilbao', 'las-palmas']


class ForecastDay(Input):
    date: date
    temperature_max_c: float | None = Field(ge=-100, le=100, allow_inf_nan=False)
    temperature_min_c: float | None = Field(ge=-100, le=100, allow_inf_nan=False)
    rain_probability_percent: float | None = Field(ge=0, le=100, allow_inf_nan=False)

    @model_validator(mode='after')
    def interval(self):
        if self.temperature_min_c is not None and self.temperature_max_c is not None:
            if self.temperature_min_c > self.temperature_max_c:
                raise ValueError('Intervalo meteorológico inválido')
        return self


class Forecast(Input):
    city: str
    timezone: str
    observed_at: AwareDatetime
    retrieved_at: AwareDatetime
    temperature_c: float | None = Field(ge=-100, le=100, allow_inf_nan=False)
    wind_kmh: float | None = Field(ge=0, le=1000, allow_inf_nan=False)
    weather_code: int = Field(ge=0, le=99)
    days: list[ForecastDay] = Field(min_length=3, max_length=3)
    cached: bool = False
    source: str = 'Open-Meteo'

    @model_validator(mode='after')
    def unique_days(self):
        dates = [d.date for d in self.days]
        if dates != sorted(set(dates)):
            raise ValueError('Fechas meteorológicas inválidas')
        return self
