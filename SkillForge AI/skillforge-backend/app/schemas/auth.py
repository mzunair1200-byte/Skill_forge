"""Account schemas (FR-02). Passwords and token hashes are never returned."""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import OrmModel, UtcDatetime


class RegisterIn(BaseModel):
    """Field checks with friendly messages happen in auth_service, so these are plain strings."""

    model_config = ConfigDict(extra="ignore")

    name: str = Field(default="", max_length=500)
    email: str = Field(default="", max_length=500)
    password: str = Field(default="", max_length=500)
    remember_me: bool = True


class LoginIn(BaseModel):
    model_config = ConfigDict(extra="ignore")

    email: str = Field(default="", max_length=500)
    password: str = Field(default="", max_length=500)
    remember_me: bool = True


class GuestIn(BaseModel):
    model_config = ConfigDict(extra="ignore")

    remember_me: bool = True


class AccountOut(OrmModel):
    account_id: str
    name: str
    email: str | None = None
    is_guest: bool = False
    is_admin: bool = False  # Phase F6: shows the Admin link
    created_at: UtcDatetime


class AuthResult(BaseModel):
    """Returned by sign-up and login. The token is shown once; the server keeps only its hash."""

    token: str
    expires_at: UtcDatetime
    account: AccountOut
    profile_id: str


class MeOut(BaseModel):
    account: AccountOut
    profile_id: str
