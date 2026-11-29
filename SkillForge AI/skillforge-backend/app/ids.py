"""Prefixed string ids like the frontend mocks: prof_, ps_, res_, ats_, rep_, item_, path_, step_ ..."""

from datetime import UTC, datetime
from uuid import uuid4


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


def utcnow() -> datetime:
    return datetime.now(UTC)
