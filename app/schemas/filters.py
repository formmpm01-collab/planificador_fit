"""Validated, immutable HTTP filters shared by services and repositories."""
from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class HistoryFilters(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=200)
    start: date | None = None
    end: date | None = None
    q: str | None = Field(default=None, max_length=160)
    category: str | None = Field(default=None, max_length=80)


class ResourceFilters(HistoryFilters):
    status: str | None = Field(default=None, max_length=20)
    priority: str | None = Field(default=None, max_length=10)
