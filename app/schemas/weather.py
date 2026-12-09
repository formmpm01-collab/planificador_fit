from datetime import date
from typing import Literal
from pydantic import Field, AwareDatetime, model_validator
from app.schemas.resources import Input


class ForecastDay(Input):
    date: date
    temperature_max_c: float | None = Field(ge=-100, le=100, allow_inf_nan=False)
    temperature_min_c: float | None = Field(ge=-100, le=100, allow_inf_nan=False)
    rain_probability_percent: float | None = Field(ge=0, le=100, allow_inf_nan=False)
    sky_code: str = Field(default="", max_length=8)
    sky_description: str = Field(default="", max_length=150)

    @model_validator(mode="after")
    def interval(self):
        if self.temperature_min_c is not None and self.temperature_max_c is not None:
            if self.temperature_min_c > self.temperature_max_c:
                raise ValueError("Intervalo meteorológico inválido")
        return self


class ForecastHour(Input):
    at: AwareDatetime
    temperature_c: float = Field(ge=-100, le=100, allow_inf_nan=False)
    sky_code: str = Field(default="", max_length=8)
    sky_description: str = Field(default="", max_length=150)


class Forecast(Input):
    city: str
    municipality: str = Field(pattern=r"^\d{5}$")
    timezone: str
    issued_at: str = Field(max_length=40)
    retrieved_at: AwareDatetime
    forecast_at: AwareDatetime | None = None
    temperature_c: float | None = Field(ge=-100, le=100, allow_inf_nan=False)
    wind_kmh: float | None = Field(ge=0, le=1000, allow_inf_nan=False)
    sky_code: str = Field(default="", max_length=8)
    sky_description: str = Field(default="", max_length=150)
    days: list[ForecastDay] = Field(min_length=3, max_length=7)
    hours: list[ForecastHour] = Field(default_factory=list, max_length=12)
    cached: bool = False
    source: Literal["AEMET"] = "AEMET"

    @model_validator(mode="after")
    def unique_days(self):
        dates = [d.date for d in self.days]
        if dates != sorted(set(dates)):
            raise ValueError("Fechas meteorológicas inválidas")
        return self
