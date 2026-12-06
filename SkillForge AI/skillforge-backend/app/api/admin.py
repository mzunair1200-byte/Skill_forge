"""/admin: the admin dashboard (Phase F6). Admins only (`get_admin_account`); everyone else gets 404."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import UserAccount
from app.schemas.admin import AdminAccountOut, AdminAccountsOut, AdminCheckOut, AdminOverviewOut
from app.security import get_admin_account
from app.services import admin_service

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/overview", response_model=AdminOverviewOut)
def overview(_: UserAccount = Depends(get_admin_account), db: Session = Depends(get_db)) -> AdminOverviewOut:
    o = admin_service.overview(db)
    return AdminOverviewOut(
        accounts=o.accounts, resumes=o.resumes, activity=o.activity, daily=o.daily, top_careers=o.top_careers,
        top_missing_skills=o.top_missing_skills, data=o.data, checks=[AdminCheckOut(**vars(c)) for c in o.checks],
    )


@router.get("/accounts", response_model=AdminAccountsOut)
def accounts(
    q: str = Query(default="", max_length=100),
    page: int = Query(default=1, ge=1, le=10000),
    page_size: int = Query(default=25, ge=1, le=100),
    _: UserAccount = Depends(get_admin_account),
    db: Session = Depends(get_db),
) -> AdminAccountsOut:
    items, total = admin_service.accounts_page(db, q.strip(), page, page_size)
    return AdminAccountsOut(items=[AdminAccountOut(**i) for i in items], total=total, page=page, page_size=page_size)
