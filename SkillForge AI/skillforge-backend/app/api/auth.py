"""/auth routes: start as guest, sign up, upgrade a guest, log in, log out, who am I, delete account
(FR-02, UC-13, SRDS Table 3.27)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import UserAccount
from app.schemas.auth import AccountOut, AuthResult, GuestIn, LoginIn, MeOut, RegisterIn
from app.schemas.profile import DeleteResult
from app.security import get_current_account, get_session_token
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


def _result(token, session, profile) -> AuthResult:
    return AuthResult(
        token=token,
        expires_at=session.expires_at,
        account=AccountOut.model_validate(session.account),
        profile_id=profile.profile_id,
    )


@router.post("/register", response_model=AuthResult, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, db: Session = Depends(get_db)) -> AuthResult:
    return _result(*auth_service.register(db, body.name, body.email, body.password, body.remember_me))


@router.post("/guest", response_model=AuthResult, status_code=status.HTTP_201_CREATED)
def guest(body: GuestIn | None = None, db: Session = Depends(get_db)) -> AuthResult:
    return _result(*auth_service.create_guest(db, body.remember_me if body else True))


@router.post("/upgrade", response_model=AuthResult)
def upgrade(
    body: RegisterIn,
    account: UserAccount = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> AuthResult:
    return _result(*auth_service.upgrade_guest(db, account, body.name, body.email, body.password, body.remember_me))


@router.post("/login", response_model=AuthResult)
def login(body: LoginIn, db: Session = Depends(get_db)) -> AuthResult:
    return _result(*auth_service.login(db, body.email, body.password, body.remember_me))


@router.post("/logout", response_model=DeleteResult)
def logout(token: str = Depends(get_session_token), db: Session = Depends(get_db)) -> DeleteResult:
    auth_service.logout(db, token)
    return DeleteResult(success=True, message="You have been logged out.")


@router.get("/me", response_model=MeOut)
def me(account: UserAccount = Depends(get_current_account), db: Session = Depends(get_db)) -> MeOut:
    profile = auth_service.ensure_profile(db, account)
    return MeOut(account=AccountOut.model_validate(account), profile_id=profile.profile_id)


@router.delete("/account", response_model=DeleteResult)
def delete_account(account: UserAccount = Depends(get_current_account), db: Session = Depends(get_db)) -> DeleteResult:
    auth_service.delete_account(db, account)
    return DeleteResult(success=True, message="Your account and all of its data have been deleted.")
