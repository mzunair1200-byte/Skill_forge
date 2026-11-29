"""Shared schema helpers."""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer


def _iso_utc(value: datetime) -> str:
    # SQLite drops tzinfo; every stored time is UTC, so mark it explicitly for the browser.
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


UtcDatetime = Annotated[datetime, PlainSerializer(_iso_utc, return_type=str)]


class OrmModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
