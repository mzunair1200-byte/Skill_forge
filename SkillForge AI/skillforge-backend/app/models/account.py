"""Accounts and login sessions (FR-02, UC-13, SRDS 5.3.1 `user_account`).

A password is stored only as a salted scrypt hash (app/passwords.py). A guest account (`is_guest`) has no
email and no usable password; it is created when someone starts without signing up and can be upgraded later. A login session is a random token
held by the browser; only sha256(token) is stored here, so a leaked database can't be used to log in.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow


class UserAccount(Base):
    __tablename__ = "user_account"

    account_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), default="")
    # Stored lower-case. NULL for guests (SQLite allows many NULLs in a unique column).
    email: Mapped[str | None] = mapped_column(String(254), unique=True, index=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(String(200))  # "!" for guests: never verifies
    is_guest: Mapped[bool] = mapped_column(Boolean, default=False)
    # Phase F6: can open the admin dashboard. Set only with scripts/make_admin.py, never from the app.
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    profile: Mapped["Profile | None"] = relationship(  # noqa: F821
        back_populates="account", uselist=False, cascade="all, delete-orphan", passive_deletes=True
    )
    sessions: Mapped[list["AuthSession"]] = relationship(
        back_populates="account", cascade="all, delete-orphan", passive_deletes=True
    )


class AuthSession(Base):
    __tablename__ = "auth_session"

    session_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("user_account.account_id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime)

    account: Mapped[UserAccount] = relationship(back_populates="sessions")
