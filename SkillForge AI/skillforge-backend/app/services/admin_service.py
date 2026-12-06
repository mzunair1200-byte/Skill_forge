"""Admin dashboard numbers and data checks (plan Phase F6).

Read-only: counts from the database, grouped for one screen. Only admins (`user_account.is_admin`) can see it;
`scripts/make_admin.py` is the only way to make someone an admin.
"""

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig
from app.ids import utcnow
from app.models import (
    AtsResult, AuthSession, CareerRole, DataSource, JobPosting, LearningPath, LearningResource, Profile, ProfileSkill,
    RecommendationRun, ResourceSkill, Resume, RoleMarketStat, RoleSkill, Skill, SkillGapItem, SkillGapReport,
    SkillPrerequisite, UserAccount,
)

DAYS_SHOWN = 30
OLD_GUEST_DAYS = 30  # a guest with no activity for this long is a clean-up candidate
TOP_N = 8


@dataclass
class Check:
    key: str
    label: str
    ok: bool
    detail: str


@dataclass
class Overview:
    accounts: dict
    resumes: dict
    activity: dict
    daily: list[dict]
    top_careers: list[dict]
    top_missing_skills: list[dict]
    data: dict
    checks: list[Check] = field(default_factory=list)


def _naive(ts: datetime | None) -> datetime | None:
    """SQLite gives back times without a timezone; compare everything as plain UTC."""
    return ts.replace(tzinfo=None) if ts is not None and ts.tzinfo else ts


def _count(db: Session, stmt) -> int:
    return int(db.scalar(stmt) or 0)


def _last_active(db: Session) -> dict[str, datetime]:
    """Most recent session start per account (guests never 'log in', so sessions are the activity signal)."""
    return {aid: _naive(ts) for aid, ts in db.execute(
        select(AuthSession.account_id, func.max(AuthSession.created_at)).group_by(AuthSession.account_id))}


def overview(db: Session, config: ScoringConfig = SCORING, now: datetime | None = None) -> Overview:
    now = _naive(now or utcnow())
    week, month = now - timedelta(days=7), now - timedelta(days=DAYS_SHOWN)

    accounts = list(db.scalars(select(UserAccount)))
    created = {a.account_id: _naive(a.created_at) for a in accounts}
    last_active = _last_active(db)
    acc = {
        "total": len(accounts),
        "members": sum(not a.is_guest for a in accounts),
        "guests": sum(a.is_guest for a in accounts),
        "admins": sum(bool(a.is_admin) for a in accounts),
        "new_last_7_days": sum(created[a.account_id] >= week for a in accounts),
        "new_last_30_days": sum(created[a.account_id] >= month for a in accounts),
        "active_last_7_days": sum(1 for ts in last_active.values() if ts >= week),
    }

    scores = [s for (s,) in db.execute(select(AtsResult.total_score))]
    res = {
        "analysed": len(scores),
        "profiles_with_resume": _count(db, select(func.count(func.distinct(Resume.profile_id)))
                                       .where(Resume.processing_status == "completed")),
        "failed": _count(db, select(func.count()).select_from(Resume).where(Resume.processing_status == "failed")),
        "average_score": round(sum(scores) / len(scores), 1) if scores else None,
        "score_bands": {"strong": sum(s >= 80 for s in scores), "good": sum(65 <= s < 80 for s in scores),
                        "needs_work": sum(s < 65 for s in scores)},
    }

    by_source = dict(db.execute(select(SkillGapReport.source, func.count()).group_by(SkillGapReport.source)).all())
    activity = {
        "skill_gap_reports": {"career": by_source.get("role", 0), "job_board": by_source.get("job_post", 0),
                              "pasted": by_source.get("job_description", 0)},
        "career_match_runs": _count(db, select(func.count()).select_from(RecommendationRun)),
        "learning_plans": _count(db, select(func.count()).select_from(LearningPath)),
        "skills_confirmed": _count(db, select(func.count()).select_from(ProfileSkill)
                                   .where(ProfileSkill.confirmed_by_user.is_(True), ProfileSkill.removed_by_user.is_(False))),
    }

    # sign-ups and resume analyses per day for the last DAYS_SHOWN days (oldest first, every day present)
    signups = Counter(created[a.account_id].date() for a in accounts if created[a.account_id] >= month)
    analyses = Counter(_naive(ts).date() for (ts,) in db.execute(select(AtsResult.created_at).where(AtsResult.created_at >= month)))
    start = (now - timedelta(days=DAYS_SHOWN - 1)).date()
    daily = [{"day": (start + timedelta(days=n)).isoformat(),
              "signups": signups[start + timedelta(days=n)], "resumes": analyses[start + timedelta(days=n)]}
             for n in range(DAYS_SHOWN)]

    titles = {rid: t for rid, t in db.execute(select(CareerRole.role_id, CareerRole.title))}
    goals = Counter(g.strip() for (g,) in db.execute(select(Profile.career_goal)) if g and g.strip())
    top_careers = [{"title": t, "count": n} for t, n in goals.most_common(TOP_N)]

    missing = Counter(name for (name,) in db.execute(
        select(SkillGapItem.skill_name).join(SkillGapReport, SkillGapReport.report_id == SkillGapItem.report_id)
        .where(SkillGapItem.status == "missing")))
    top_missing = [{"skill": s, "count": n} for s, n in missing.most_common(TOP_N)]

    posts = _count(db, select(func.count()).select_from(JobPosting))
    unmapped = _count(db, select(func.count()).select_from(JobPosting).where(JobPosting.role_id.is_(None)))
    sources = list(db.scalars(select(DataSource)))
    role_posts = dict(db.execute(select(RoleMarketStat.role_id, RoleMarketStat.post_count)).all())
    data = {
        "skills": _count(db, select(func.count()).select_from(Skill)),
        "careers": len(titles),
        "learning_resources": _count(db, select(func.count()).select_from(LearningResource)),
        "job_posts": posts,
        "job_posts_unmapped": unmapped,
        "job_sources": [{"name": s.name, "type": s.type, "posts": s.record_count} for s in sources],
        "sample_job_data": bool(sources) and all(s.type == "synthetic" for s in sources),
    }

    out = Overview(acc, res, activity, daily, top_careers, top_missing, data)
    out.checks = _checks(db, config, now, titles, role_posts, posts, unmapped, data["sample_job_data"],
                         accounts, last_active, res["failed"])
    return out


def _checks(db, config, now, titles, role_posts, posts, unmapped, sample, accounts, last_active, failed) -> list[Check]:
    checks: list[Check] = []

    thin = sorted(titles[r] for r in titles if role_posts.get(r, 0) < config.MIN_ROLE_POSTS)
    checks.append(Check("careers_job_posts", "Every career has enough job posts", not thin,
                        f"Fewer than {config.MIN_ROLE_POSTS} posts: {', '.join(thin)}." if thin
                        else f"All {len(titles)} careers have at least {config.MIN_ROLE_POSTS} posts."))

    share = unmapped / posts if posts else 0
    checks.append(Check("unmapped_posts", "Job posts are matched to a career", share <= 0.05,
                        f"{unmapped} of {posts} posts ({share:.0%}) match no career title rule."))

    checks.append(Check("sample_data", "Job data is real", not sample,
                        "All job posts are sample (made-up) data. Replace them with a real dataset before the final "
                        "evaluation." if sample else "Job data comes from a real source."))

    checks.append(Check("failed_resumes", "Resume uploads are read", failed == 0,
                        f"{failed} uploaded resumes could not be read (scanned or damaged files)." if failed
                        else "No failed resume analyses."))

    cutoff = now - timedelta(days=OLD_GUEST_DAYS)
    old_guests = sum(1 for a in accounts if a.is_guest and _naive(a.created_at) < cutoff
                     and last_active.get(a.account_id, _naive(a.created_at)) < cutoff)
    checks.append(Check("old_guests", "No old guest accounts", old_guests == 0,
                        f"{old_guests} guest accounts have had no activity for {OLD_GUEST_DAYS} days (clean-up candidates)."
                        if old_guests else f"No guest account is older than {OLD_GUEST_DAYS} days without activity."))

    needed = {sid for (sid,) in db.execute(select(RoleSkill.skill_id))}
    requires: dict[str, list[str]] = {}
    for sid, req in db.execute(select(SkillPrerequisite.skill_id, SkillPrerequisite.prerequisite_skill_id)):
        requires.setdefault(sid, []).append(req)
    stack = list(needed)
    while stack:
        for req in requires.get(stack.pop(), []):
            if req not in needed:
                needed.add(req)
                stack.append(req)
    per_skill = Counter(sid for (sid,) in db.execute(select(ResourceSkill.skill_id)))
    names = dict(db.execute(select(Skill.skill_id, Skill.name)).all())
    short = sorted(names.get(s, s) for s in needed if per_skill[s] < 2)
    checks.append(Check("resources", "Every career skill has learning resources", not short,
                        f"Fewer than 2 resources: {', '.join(short[:10])}{'…' if len(short) > 10 else ''}." if short
                        else f"All {len(needed)} skills careers need have 2 or more resources."))
    return checks


def accounts_page(db: Session, q: str = "", page: int = 1, page_size: int = 25) -> tuple[list[dict], int]:
    """Accounts newest first, with what each one has done. Search matches name or email."""
    stmt = select(UserAccount).order_by(UserAccount.created_at.desc())
    rows = list(db.scalars(stmt))
    words = q.lower().split()
    if words:
        rows = [a for a in rows if all(w in f"{a.name} {a.email or ''}".lower() for w in words)]
    total = len(rows)
    rows = rows[(page - 1) * page_size: page * page_size]
    last_active = _last_active(db)
    out = []
    for a in rows:
        prof = a.profile
        latest = None
        if prof is not None:
            latest = db.scalar(select(AtsResult.total_score).join(Resume, Resume.resume_id == AtsResult.resume_id)
                               .where(Resume.profile_id == prof.profile_id).order_by(AtsResult.created_at.desc()).limit(1))
        out.append({
            "account_id": a.account_id,
            "name": a.name or ("Guest" if a.is_guest else ""),
            "email": a.email,
            "is_guest": a.is_guest,
            "is_admin": bool(a.is_admin),
            "created_at": a.created_at,
            "last_active": last_active.get(a.account_id),
            "career_goal": (prof.career_goal if prof else "") or "",
            "skills": sum(1 for s in prof.skills if not s.removed_by_user) if prof else 0,
            "latest_score": latest,
        })
    return out, total

