"""Anonymous session tokens and profile ownership (FR-01, NFR-S12).

The browser keeps a random token and sends it as `X-Session-Token` (and `Authorization: Bearer`).
Only sha256(token) is stored. A profile that exists but belongs to another token answers 404,
so callers can't tell whether it exists.
"""

import hashlib
import hmac
import re

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import not_found
from app.models import Profile

_TOKEN_RE = re.compile(r"^[A-Za-z0-9_\-]{16,128}$")


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_session_token(
    x_session_token: str | None = Header(default=None),
    authorization: str | None = Header(default=None),
) -> str:
    token = x_session_token
    if not token and authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    if not token or not _TOKEN_RE.match(token):
        raise HTTPException(
            status_code=401,
            detail="Your session is missing or invalid. Please reload the page to start a new one.",
        )
    return token


def get_owned_profile(
    profile_id: str,
    token: str = Depends(get_session_token),
    db: Session = Depends(get_db),
) -> Profile:
    profile = db.get(Profile, profile_id)
    if profile is None or not hmac.compare_digest(profile.session_token_hash, hash_token(token)):
        raise not_found()
    return profile
