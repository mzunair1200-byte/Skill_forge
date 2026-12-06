"""Login tokens and profile ownership (FR-02, NFR-S12).

After sign-up or login the browser holds a random token and sends it as `Authorization: Bearer <token>`
(`X-Session-Token` is also accepted). Only sha256(token) is stored, in `auth_session`.

Every route that touches a profile takes it through `get_owned_profile`, which only returns a profile that
belongs to the logged-in account. A profile that exists but belongs to someone else answers 404, so callers
can't tell whether it exists. **New modules must use `get_owned_profile` too.**
"""

import hashlib
import re
from datetime import UTC, datetime

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import not_found
from app.ids import utcnow
from app.models import AuthSession, Profile, UserAccount

_TOKEN_RE = re.compile(r"^[A-Za-z0-9_\-]{16,128}$")

LOGIN_REQUIRED = "Please log in to continue."
SESSION_ENDED = "Your login has ended. Please log in again."


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def as_utc(value: datetime) -> datetime:
    """SQLite returns naive datetimes; everything we store is UTC."""
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def get_session_token(
    x_session_token: str | None = Header(default=None),
    authorization: str | None = Header(default=None),
) -> str:
    token = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    token = token or x_session_token
    if not token or not _TOKEN_RE.match(token):
        raise HTTPException(status_code=401, detail=LOGIN_REQUIRED)
    return token


def find_session(db: Session, token: str) -> AuthSession | None:
    """The live session for this token, or None. An expired session is deleted."""
    session = db.scalar(select(AuthSession).where(AuthSession.token_hash == hash_token(token)))
    if session is None:
        return None
    if as_utc(session.expires_at) <= utcnow():
        db.delete(session)
        db.commit()
        return None
    return session


def get_current_account(token: str = Depends(get_session_token), db: Session = Depends(get_db)) -> UserAccount:
    session = find_session(db, token)
    if session is None:
        raise HTTPException(status_code=401, detail=SESSION_ENDED)
    return session.account


def get_admin_account(account: UserAccount = Depends(get_current_account)) -> UserAccount:
    """Phase F6: the admin dashboard. Anyone else gets 404, so the routes don't reveal that they exist."""
    if not account.is_admin:
        raise not_found()
    return account


def get_owned_profile(
    profile_id: str,
    account: UserAccount = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> Profile:
    profile = db.get(Profile, profile_id)
    if profile is None or profile.account_id != account.account_id:
        raise not_found()
    return profile
