"""Job board for the Skill gaps page (plan Phase F2): browse the stored job posts and see, per post, which of its
skills the user already has.

Works from the database only (no AI models), so the list is there while the models are still loading.
The gap report for one post is made by `SkillGapService.create_job_report` (same as a pasted post).
"""

import re
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig
from app.models import CareerRole, DataSource, JobPosting, Profile, Skill

MAX_PAGE_SIZE = 50
SORTS = ("match", "newest")

_YEARS = re.compile(r"\b(\d{1,2})\s*(?:\+|plus)?\s*(?:(?:to|-|–)\s*(\d{1,2})\s*)?years?\b", re.I)
_INTERN = re.compile(r"\b(?:intern|internship)\b", re.I)
_ENTRY = re.compile(r"\b(?:junior|associate|graduate|trainee|entry[- ]level|fresh(?:er)?)\b", re.I)
_SETUP = re.compile(r"work setup:\s*(remote|on-site|onsite|hybrid)", re.I)
_SENIOR = re.compile(r"\b(?:senior|sr\.?|lead|principal|staff)\b", re.I)


def experience_needed(title: str, description: str) -> str:
    """Plain words for the experience a post asks for, read from its title and text ("2+ years", "Entry level").

    Used only for posts without an `experience` field (Phase F3c added it to the sample data).
    """
    # the highest number of years asked for anywhere; a range keeps its upper end ("1 to 3 years")
    found = [(int(m.group(1)), int(m.group(2)) if m.group(2) else None) for m in _YEARS.finditer(description)]
    found = [(lo, hi) for lo, hi in found if 0 < lo <= 20 and (hi is None or lo < hi <= 20)]
    years = None
    if found:
        lo, hi = max(found, key=lambda f: (f[0], f[1] or 0))
        years = f"{lo} to {hi} years" if hi else f"{lo}+ years"
    if _INTERN.search(title):
        return "Internship"
    if _ENTRY.search(title):
        return "Entry level"
    if _SENIOR.search(title):
        return f"Senior, {years}" if years else "Senior"
    return years or "Not stated"

def work_setup(location: str, description: str) -> str | None:
    """"On-site", "Hybrid" or "Remote", read from the post (Phase F5 job cards); None when the post doesn't say."""
    m = _SETUP.search(description)
    if m:
        word = m.group(1).lower()
        return "Remote" if word == "remote" else "Hybrid" if word == "hybrid" else "On-site"
    return "Remote" if location.strip().lower() == "remote" else None


def job_type(title: str, experience: str) -> str:
    """"Internship" or "Full-time" (the sample posts are all one or the other)."""
    return "Internship" if _INTERN.search(title) or experience.lower().startswith("internship") else "Full-time"


@dataclass
class BoardSkill:
    skill_id: str
    name: str
    have: bool


@dataclass
class BoardPost:
    posting_id: str
    title: str
    company: str
    location: str
    posted_at: date
    role_id: str | None
    role_title: str | None
    experience: str
    sample_data: bool
    skills: list[BoardSkill] = field(default_factory=list)
    work_setup: str | None = None  # On-site | Hybrid | Remote
    job_type: str = "Full-time"  # Full-time | Internship
    salary_min: int | None = None  # PKR a month (sample data: invented)
    salary_max: int | None = None
    description: str = ""

    @property
    def have_count(self) -> int:
        return sum(s.have for s in self.skills)

    @property
    def skill_count(self) -> int:
        return len(self.skills)


@dataclass
class BoardPage:
    items: list[BoardPost]
    total: int
    page: int
    page_size: int
    cities: list[str]
    sample_data: bool  # every stored post is sample (synthetic) data


def user_skill_ids(profile: Profile) -> set[str]:
    """The skills that count as "you have it": confirmed, not removed, in the dictionary (as in the gap report)."""
    return {s.skill_id for s in profile.skills if s.skill_id and s.confirmed_by_user and not s.removed_by_user}


def _to_post(row: JobPosting, names: dict[str, str], roles: dict[str, str], have: set[str],
              synthetic: set[str], with_text: bool = False) -> BoardPost:
    return BoardPost(
        posting_id=row.posting_id,
        title=row.title,
        company=row.company,
        location=row.location,
        posted_at=row.posted_at,
        role_id=row.role_id,
        role_title=roles.get(row.role_id) if row.role_id else None,
        # the post's own experience field (Phase F3c); older data without one: read it from the text
        experience=row.experience or experience_needed(row.title, row.description),
        sample_data=row.source_id in synthetic,
        skills=[BoardSkill(sid, names[sid], sid in have) for sid in row.skill_ids or [] if sid in names],
        description=row.description if with_text else "",
        # stored fields first (Phase F5 data); older data: read from the post
        work_setup=row.work_setup or work_setup(row.location, row.description),
        job_type=row.job_type or job_type(row.title, row.experience or experience_needed(row.title, row.description)),
        salary_min=row.salary_min,
        salary_max=row.salary_max,
    )


def _lookups(db: Session) -> tuple[dict[str, str], dict[str, str], set[str]]:
    names = dict(db.execute(select(Skill.skill_id, Skill.name)).all())
    roles = dict(db.execute(select(CareerRole.role_id, CareerRole.title)).all())
    synthetic = set(db.scalars(select(DataSource.source_id).where(DataSource.type == "synthetic")))
    return names, roles, synthetic


def list_posts(
    db: Session,
    profile: Profile,
    *,
    q: str = "",
    role_id: str | None = None,
    city: str | None = None,
    sort: str = "match",
    page: int = 1,
    page_size: int = 20,
    config: ScoringConfig = SCORING,
) -> BoardPage:
    """One page of job posts, filtered and sorted. `sort="match"`: the largest share of skills the user has first.
    Only posts with at least MIN_JOB_POST_SKILLS known skills are listed."""
    names, roles, synthetic = _lookups(db)
    have = user_skill_ids(profile)
    rows = list(db.scalars(select(JobPosting)))
    cities = sorted({r.location for r in rows if r.location}, key=lambda c: (c == "Remote", c))

    selected = rows
    if role_id:
        selected = [r for r in selected if r.role_id == role_id]
    if city:
        selected = [r for r in selected if r.location == city]
    posts = [_to_post(r, names, roles, have, synthetic) for r in selected]
    # Posts naming fewer skills than a gap report needs can't be checked, so they stay off the board.
    posts = [p for p in posts if p.skill_count >= config.MIN_JOB_POST_SKILLS]

    words = q.lower().split()
    if words:  # every word must appear in the title, company, city, career or one of the skills
        def text(p: BoardPost) -> str:
            return " ".join([p.title, p.company, p.location, p.role_title or "", *(s.name for s in p.skills)]).lower()
        posts = [p for p in posts if all(w in text(p) for w in words)]

    if sort == "newest":
        posts.sort(key=lambda p: (p.posted_at, p.posting_id), reverse=True)
    else:
        posts.sort(key=lambda p: (-(p.have_count / p.skill_count) if p.skill_count else 1.0,
                                  -p.have_count, -p.posted_at.toordinal(), p.posting_id))

    page_size = max(1, min(page_size, MAX_PAGE_SIZE))
    page = max(1, page)
    start = (page - 1) * page_size
    return BoardPage(
        items=posts[start:start + page_size],
        total=len(posts),
        page=page,
        page_size=page_size,
        cities=cities,
        sample_data=bool(rows) and all(r.source_id in synthetic for r in rows),
    )


def get_post(db: Session, profile: Profile, posting_id: str) -> BoardPost | None:
    """One post with its full text (for the gap report page)."""
    row = db.get(JobPosting, posting_id)
    if row is None:
        return None
    names, roles, synthetic = _lookups(db)
    return _to_post(row, names, roles, user_skill_ids(profile), synthetic, with_text=True)
