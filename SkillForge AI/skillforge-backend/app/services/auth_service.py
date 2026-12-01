"""Accounts: guest start, sign up, upgrade a guest, log in, log out, delete (FR-02, UC-13).

Messages are plain language because the frontend shows them as they are.
"""

import re
import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.errors import bad_request
from app.ids import new_id, utcnow
from app.models import AuthSession, Profile, UserAccount
from app.passwords import DUMMY_HASH, hash_password, verify_password
from app.security import hash_token
from app.services import profile_service

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_LETTER = re.compile(r"[A-Za-z]")
_DIGIT = re.compile(r"\d")

NOT_A_GUEST = "This account already has a login."
WRONG_LOGIN = "The email or password is incorrect."
EMAIL_TAKEN = "An account with this email already exists. Try logging in instead."
TOO_MANY = "Too many wrong attempts. Please wait a few minutes and try again."
PASSWORD_RULE = "Your password must be at least 8 characters long and include a letter and a number."


# ---------- validation ----------

def clean_name(name: str) -> str:
    name = " ".join((name or "").split())
    if not name:
        raise bad_request("Please enter your name.")
    if len(name) > 100:
        raise bad_request("Your name is too long (100 characters at most).")
    return name


def clean_email(email: str) -> str:
    email = (email or "").strip().lower()
    if len(email) > 254 or not _EMAIL_RE.match(email):
        raise bad_request("Please enter a valid email address.")
    return email


def check_password(password: str) -> None:
    if len(password or "") < 8 or not _LETTER.search(password) or not _DIGIT.search(password):
        raise bad_request(PASSWORD_RULE)
    if len(password) > 128:
        raise bad_request("Your password is too long (128 characters at most).")


# ---------- wrong-password limit (in memory, per email) ----------

_failures: dict[str, deque[float]] = defaultdict(deque)
_failures_lock = threading.Lock()


def _recent_failures(email: str, now: float) -> deque[float]:
    window = get_settings().login_window_minutes * 60
    attempts = _failures[email]
    while attempts and now - attempts[0] > window:
        attempts.popleft()
    return attempts


def reset_login_limits() -> None:
    with _failures_lock:
        _failures.clear()


# ---------- sessions ----------

def start_session(db: Session, account: UserAccount, remember_me: bool) -> tuple[str, AuthSession]:
    settings = get_settings()
    lifetime = timedelta(days=settings.session_days_remember) if remember_me else timedelta(hours=settings.session_hours)
    token = f"sf_auth_{secrets.token_urlsafe(32)}"
    now = utcnow()
    session = AuthSession(
        session_id=new_id("sess"),
        account_id=account.account_id,
        token_hash=hash_token(token),
        created_at=now,
        expires_at=now + lifetime,
    )
    db.add(session)
    # tidy up this account's old sessions
    db.execute(delete(AuthSession).where(AuthSession.account_id == account.account_id, AuthSession.expires_at <= now))
    return token, session


def ensure_profile(db: Session, account: UserAccount) -> Profile:
    """Every account has exactly one profile; recreate it if the user deleted their data."""
    if account.profile is None:
        profile_service.create_profile(db, account, None)
        db.refresh(account)
    assert account.profile is not None
    return account.profile


# ---------- actions ----------

def register(db: Session, name: str, email: str, password: str, remember_me: bool) -> tuple[str, AuthSession, Profile]:
    name, email = clean_name(name), clean_email(email)
    check_password(password)
    if db.scalar(select(UserAccount.account_id).where(UserAccount.email == email)) is not None:
        raise HTTPException(status_code=409, detail=EMAIL_TAKEN)
    account = UserAccount(
        account_id=new_id("acc"), name=name, email=email, password_hash=hash_password(password), last_login_at=utcnow()
    )
    db.add(account)
    db.flush()
    token, session = start_session(db, account, remember_me)
    profile = ensure_profile(db, account)  # commits
    return token, session, profile


def create_guest(db: Session, remember_me: bool) -> tuple[str, AuthSession, Profile]:
    """Start without signing up: an account with no email or password, plus its profile and a login token."""
    account = UserAccount(account_id=new_id("acc"), name="Guest", email=None, password_hash="!", is_guest=True,
                          last_login_at=utcnow())
    db.add(account)
    db.flush()
    token, session = start_session(db, account, remember_me)
    profile = ensure_profile(db, account)  # commits
    return token, session, profile


def upgrade_guest(db: Session, account: UserAccount, name: str, email: str, password: str,
                  remember_me: bool) -> tuple[str, AuthSession, Profile]:
    """A guest signs up: same account and profile (all results kept), now with a name, email and password.
    The guest's old login tokens end and a new one is issued."""
    if not account.is_guest:
        raise bad_request(NOT_A_GUEST)
    name, email = clean_name(name), clean_email(email)
    check_password(password)
    if db.scalar(select(UserAccount.account_id).where(UserAccount.email == email)) is not None:
        raise HTTPException(status_code=409, detail=EMAIL_TAKEN)
    account.name, account.email = name, email
    account.password_hash = hash_password(password)
    account.is_guest = False
    account.last_login_at = utcnow()
    db.execute(delete(AuthSession).where(AuthSession.account_id == account.account_id))
    token, session = start_session(db, account, remember_me)
    profile = ensure_profile(db, account)
    db.commit()
    return token, session, profile


def login(db: Session, email: str, password: str, remember_me: bool) -> tuple[str, AuthSession, Profile]:
    email = (email or "").strip().lower()
    settings = get_settings()
    now = time.monotonic()
    with _failures_lock:
        if len(_recent_failures(email, now)) >= settings.login_max_failures:
            raise HTTPException(status_code=429, detail=TOO_MANY)

    account = db.scalar(select(UserAccount).where(UserAccount.email == email)) if email else None
    ok = verify_password(password or "", account.password_hash if account else DUMMY_HASH)
    if account is None or not ok:
        with _failures_lock:
            _recent_failures(email, now).append(now)
        raise HTTPException(status_code=401, detail=WRONG_LOGIN)

    with _failures_lock:
        _failures.pop(email, None)
    account.last_login_at = utcnow()
    token, session = start_session(db, account, remember_me)
    profile = ensure_profile(db, account)
    db.commit()
    return token, session, profile


def logout(db: Session, token: str) -> None:
    db.execute(delete(AuthSession).where(AuthSession.token_hash == hash_token(token)))
    db.commit()


def delete_account(db: Session, account: UserAccount) -> None:
    """FR-08 / NFR-S04: the account, its profile, every result and any stored resume files."""
    if account.profile is not None:
        profile_service.delete_profile(db, account.profile)
        db.refresh(account)
    db.delete(account)
    db.commit()
