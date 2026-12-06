"""Admin dashboard schemas (Phase F6; types.ts: AdminOverview, AdminAccount)."""

from pydantic import BaseModel

from app.schemas.common import UtcDatetime


class AdminCheckOut(BaseModel):
    key: str
    label: str
    ok: bool
    detail: str


class AdminOverviewOut(BaseModel):
    accounts: dict  # total, members, guests, admins, new_last_7_days, new_last_30_days, active_last_7_days
    resumes: dict  # analysed, profiles_with_resume, failed, average_score, score_bands
    activity: dict  # skill_gap_reports {career, job_board, pasted}, career_match_runs, learning_plans, skills_confirmed
    daily: list[dict]  # [{day, signups, resumes}] last 30 days, oldest first
    top_careers: list[dict]  # [{title, count}] career goals
    top_missing_skills: list[dict]  # [{skill, count}] in skill-gap reports
    data: dict  # skills, careers, learning_resources, job_posts, job_posts_unmapped, job_sources, sample_job_data
    checks: list[AdminCheckOut]


class AdminAccountOut(BaseModel):
    account_id: str
    name: str
    email: str | None = None
    is_guest: bool
    is_admin: bool
    created_at: UtcDatetime
    last_active: UtcDatetime | None = None
    career_goal: str
    skills: int
    latest_score: int | None = None


class AdminAccountsOut(BaseModel):
    items: list[AdminAccountOut]
    total: int
    page: int
    page_size: int
