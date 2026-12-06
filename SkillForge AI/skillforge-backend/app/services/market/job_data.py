"""Job-post data: load a source file, map titles to roles, find skills, build per-role statistics.

Plan Phase E2 (SRDS 5.6.2 extraction, FR-59..61 sources, FR-71 minimum sample size, ER-10 data quality).

File format (source-neutral; a real public dataset is converted to this, no code change needed):
    {"source": {"source_id", "name", "type": synthetic|dataset|api|manual, "licence_note", "collected_at"},
     "posts":  [{"external_id", "title", "company", "location", "posted_at": "YYYY-MM-DD", "description"}]}

Skills are found with the SAME SkillExtractor + normalizer as resumes. Lines under headings such as
"Requirements:" / "Nice to have:" are treated as the skills section (so leftover terms are normalised and
case-sensitive names like Go or R count); the rest only gives exact dictionary hits. Only confirmed matches
(similarity >= T_SKILL_MATCH) are kept: there is no user to review a flagged term.
"""

import json
import logging
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig
from app.ids import new_id, utcnow
from app.models import CareerRole, DataSource, JobPosting, RoleMarketStat, RoleSkill, SkillMarketStat
from app.models.market import SOURCE_TYPES
from app.nlp.embedding_service import EmbeddingService
from app.nlp.skill_dictionary import SkillDictionary
from app.nlp.skill_extractor import SkillExtractor
from app.nlp.skill_normalizer import normalize_candidates

logger = logging.getLogger("skillforge")

_SKILL_HEADING = re.compile(r"require|qualif|nice to have|prefer|bonus|skill|must have|you have|you bring", re.I)
_POST_FIELDS = ("external_id", "title", "posted_at", "description")


class JobDataError(Exception):
    """The file can't be loaded. `problems` lists every reason (plain sentences)."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems[:5]))
        self.problems = problems


@dataclass
class TitleRule:
    role_id: str
    pattern: re.Pattern
    planned: bool = False


@dataclass
class LoadSummary:
    source_id: str
    source_type: str
    records_read: int = 0
    duplicates_removed: int = 0
    stored: int = 0
    mapped: Counter = field(default_factory=Counter)  # role_id -> posts
    unmapped_no_rule: int = 0
    unmapped_role_missing: Counter = field(default_factory=Counter)  # planned role_id -> posts waiting for it
    posts_without_skills: int = 0
    skills_per_post: float = 0.0
    roles_with_enough_posts: list[str] = field(default_factory=list)
    roles_below_minimum: list[str] = field(default_factory=list)

    def lines(self) -> list[str]:
        out = [
            f"Source {self.source_id} ({self.source_type})",
            f"  records read:            {self.records_read}",
            f"  duplicates removed:      {self.duplicates_removed}",
            f"  stored:                  {self.stored}",
            f"  mapped to a role:        {sum(self.mapped.values())}",
        ]
        out += [f"    {role:<28} {n}" for role, n in sorted(self.mapped.items())]
        out.append(f"  unmapped (no rule):      {self.unmapped_no_rule}")
        if self.unmapped_role_missing:
            out.append(f"  waiting for a role:      {sum(self.unmapped_role_missing.values())} (role not in the database yet)")
            out += [f"    {role:<28} {n}" for role, n in sorted(self.unmapped_role_missing.items())]
        out += [
            f"  posts with no skills:    {self.posts_without_skills}",
            f"  skills per post:         {self.skills_per_post:.1f}",
            f"  roles with enough posts: {', '.join(self.roles_with_enough_posts) or 'none'}",
        ]
        if self.roles_below_minimum:
            out.append(f"  roles below the minimum: {', '.join(self.roles_below_minimum)} (frequencies not used)")
        return out


# ---------- reading and checking ----------

def read_job_file(path: Path) -> tuple[dict, list[dict]]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise JobDataError([f"Can't read {path}: {exc}"]) from exc
    problems: list[str] = []
    source = data.get("source") or {}
    posts = data.get("posts")
    for key in ("source_id", "name", "type"):
        if not str(source.get(key, "")).strip():
            problems.append(f"source.{key} is missing")
    if source.get("type") and source["type"] not in SOURCE_TYPES:
        problems.append(f"source.type must be one of {', '.join(SOURCE_TYPES)}")
    if source.get("collected_at"):
        try:
            date.fromisoformat(source["collected_at"])
        except ValueError:
            problems.append("source.collected_at must be a date like 2026-12-02")
    if not isinstance(posts, list) or not posts:
        problems.append("posts must be a non-empty list")
        raise JobDataError(problems)
    seen: set[str] = set()
    for n, post in enumerate(posts, start=1):
        missing = [k for k in _POST_FIELDS if not str(post.get(k, "")).strip()]
        if missing:
            problems.append(f"post {n}: missing {', '.join(missing)}")
            continue
        if post["external_id"] in seen:
            problems.append(f"post {n}: external_id {post['external_id']} is used twice")
        seen.add(post["external_id"])
        try:
            date.fromisoformat(post["posted_at"])
        except ValueError:
            problems.append(f"post {n}: posted_at must be a date like 2026-03-14")
        if len(post["description"]) < 50:
            problems.append(f"post {n}: description is too short to read skills from")
        for key in ("salary_min", "salary_max"):
            if post.get(key) is not None and (not isinstance(post[key], int) or post[key] < 0):
                problems.append(f"post {n}: {key} must be a whole number of rupees a month")
        if post.get("salary_min") and post.get("salary_max") and post["salary_max"] < post["salary_min"]:
            problems.append(f"post {n}: salary_max is below salary_min")
        if post.get("work_setup") not in (None, "On-site", "Hybrid", "Remote"):
            problems.append(f"post {n}: work_setup must be On-site, Hybrid or Remote")
        if "experience" in post and (not isinstance(post["experience"], str) or len(post["experience"]) > 60):
            problems.append(f"post {n}: experience must be short text such as \"1 to 3 years\"")
    if problems:
        raise JobDataError(problems)
    return source, posts


def load_title_rules(path: Path) -> list[TitleRule]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [TitleRule(r["role_id"], re.compile(r["pattern"], re.I), bool(r.get("planned"))) for r in data["rules"]]


def map_title(title: str, rules: list[TitleRule], known_roles: set[str]) -> tuple[str | None, str | None]:
    """-> (role_id to store, role the title points to). Stored role is None when no rule matches or the role
    is not in the database yet (then the second value says which role it is waiting for)."""
    for rule in rules:
        if rule.pattern.search(title):
            return (rule.role_id if rule.role_id in known_roles else None), rule.role_id
    return None, None


def dedupe_key(post: dict) -> tuple[str, str, str]:
    """A re-posted advert: same company, title and text (dates and ids may differ)."""
    return (
        str(post.get("company", "")).strip().lower(),
        post["title"].strip().lower(),
        " ".join(post["description"].lower().split()),
    )


# ---------- skills ----------

def split_post_sections(description: str) -> dict[str, str]:
    """Lines under a skills-like heading ("Requirements:", "Nice to have:") -> "skills"; the rest -> "other"."""
    parts: dict[str, list[str]] = {"skills": [], "other": []}
    current = "other"
    for line in description.splitlines():
        stripped = line.strip()
        if stripped.endswith(":") and len(stripped) <= 40:
            current = "skills" if _SKILL_HEADING.search(stripped) else "other"
            continue
        if not stripped:
            continue
        parts[current].append(stripped)
    return {name: "\n".join(lines) for name, lines in parts.items() if lines}


class MemoEmbeddings:
    """Remembers the vector of every text it has embedded (Phase F3 follow-up).

    Job posts repeat the same leftover phrases thousands of times: the 2,410 sample posts give 16,020 phrases to
    compare with the dictionary but only 45 different ones. Embedding each again made loading take about 30 minutes;
    with this it takes a few minutes. Anything else is passed to the wrapped service.
    """

    def __init__(self, embeddings: EmbeddingService) -> None:
        self._inner = embeddings
        self._cache: dict[str, np.ndarray] = {}

    def encode(self, texts: list[str]) -> np.ndarray:
        new = list(dict.fromkeys(t for t in texts if t not in self._cache))
        if new:
            for text, vector in zip(new, self._inner.encode(new)):
                self._cache[text] = vector
        if not texts:
            return self._inner.encode([])
        return np.stack([self._cache[t] for t in texts])

    def __getattr__(self, name):
        return getattr(self._inner, name)


def post_skill_ids(
    description: str,
    extractor: SkillExtractor,
    dictionary: SkillDictionary,
    embeddings: EmbeddingService,
    config: ScoringConfig = SCORING,
) -> list[str]:
    candidates = extractor.extract(split_post_sections(description))
    found = normalize_candidates(candidates, dictionary, embeddings, config)
    ids: list[str] = []
    for item in found:
        if item.confirmed and dictionary.get(item.skill_id) is not None and item.skill_id not in ids:
            ids.append(item.skill_id)
    return ids


# ---------- loading ----------

def load_job_posts(
    db: Session,
    file_path: Path,
    rules_path: Path,
    extractor: SkillExtractor,
    dictionary: SkillDictionary,
    embeddings: EmbeddingService,
    config: ScoringConfig = SCORING,
) -> LoadSummary:
    """Replace everything from this file's source with the file's posts, then rebuild the statistics."""
    source, posts = read_job_file(file_path)
    rules = load_title_rules(rules_path)
    known_roles = set(db.scalars(select(CareerRole.role_id)))
    summary = LoadSummary(source_id=source["source_id"], source_type=source["type"], records_read=len(posts))

    db.execute(delete(DataSource).where(DataSource.source_id == source["source_id"]))  # cascades to its posts
    db.flush()
    ds = DataSource(
        source_id=source["source_id"],
        name=source["name"],
        type=source["type"],
        licence_note=source.get("licence_note", ""),
        collected_at=date.fromisoformat(source["collected_at"]) if source.get("collected_at") else None,
    )
    db.add(ds)

    seen: set[tuple[str, str, str]] = set()
    skill_total = 0
    memo = MemoEmbeddings(embeddings)  # the same phrases repeat across posts: embed each once
    for post in posts:
        key = dedupe_key(post)
        if key in seen:
            summary.duplicates_removed += 1
            continue
        seen.add(key)
        role_id, wanted = map_title(post["title"], rules, known_roles)
        if role_id:
            summary.mapped[role_id] += 1
        elif wanted:
            summary.unmapped_role_missing[wanted] += 1
        else:
            summary.unmapped_no_rule += 1
        skills = post_skill_ids(post["description"], extractor, dictionary, memo, config)
        skill_total += len(skills)
        if not skills:
            summary.posts_without_skills += 1
        db.add(JobPosting(
            posting_id=new_id("job"),
            source_id=ds.source_id,
            external_id=str(post["external_id"])[:120],
            title=post["title"][:200],
            role_id=role_id,
            company=str(post.get("company", ""))[:200],
            location=str(post.get("location", ""))[:120],
            posted_at=date.fromisoformat(post["posted_at"]),
            description=post["description"],
            experience=str(post.get("experience", "")).strip()[:60],
            work_setup=post.get("work_setup"),
            job_type=post.get("job_type"),
            salary_min=post.get("salary_min"),
            salary_max=post.get("salary_max"),
            skill_ids=skills,
        ))
        summary.stored += 1
    ds.record_count = summary.stored
    summary.skills_per_post = skill_total / summary.stored if summary.stored else 0.0
    db.flush()

    counts = rebuild_market_stats(db, config)
    summary.roles_with_enough_posts = sorted(r for r, n in counts.items() if n >= config.MIN_ROLE_POSTS)
    summary.roles_below_minimum = sorted(r for r, n in counts.items() if n < config.MIN_ROLE_POSTS)
    db.commit()
    logger.info("Loaded %d job posts from %s", summary.stored, summary.source_id)
    return summary


def remap_roles(db: Session, rules_path: Path, config: ScoringConfig = SCORING) -> int:
    """Map stored posts again (e.g. after new roles were added in Phase E4) and rebuild the statistics."""
    rules = load_title_rules(rules_path)
    known_roles = set(db.scalars(select(CareerRole.role_id)))
    changed = 0
    for post in db.scalars(select(JobPosting)):
        role_id, _ = map_title(post.title, rules, known_roles)
        if role_id != post.role_id:
            post.role_id = role_id
            changed += 1
    db.flush()
    rebuild_market_stats(db, config)
    db.commit()
    return changed


# ---------- statistics ----------

def rebuild_market_stats(db: Session, config: ScoringConfig = SCORING) -> dict[str, int]:
    """Recompute role_market_stat, skill_market_stat and role_skill.posting_frequency from job_posting.

    Windows: the newest post date is the end; "recent" = the last TREND_WINDOW_DAYS, "previous" = the same
    length before that. posting_frequency is only set for roles with >= MIN_ROLE_POSTS posts (FR-71).
    Returns {role_id: post count}.
    """
    db.execute(delete(SkillMarketStat))
    db.execute(delete(RoleMarketStat))
    rows = db.execute(
        select(JobPosting.role_id, JobPosting.posted_at, JobPosting.skill_ids, DataSource.type)
        .join(DataSource, DataSource.source_id == JobPosting.source_id)
        .where(JobPosting.role_id.is_not(None))
    ).all()
    role_skills: dict[str, dict[str, RoleSkill]] = defaultdict(dict)
    for rs in db.scalars(select(RoleSkill)):
        role_skills[rs.role_id][rs.skill_id] = rs
        rs.posting_frequency = None

    if not rows:
        db.flush()
        return {}
    end = max(r.posted_at for r in rows)
    recent_start = end - timedelta(days=config.TREND_WINDOW_DAYS)
    previous_start = recent_start - timedelta(days=config.TREND_WINDOW_DAYS)

    by_role: dict[str, list] = defaultdict(list)
    for r in rows:
        by_role[r.role_id].append(r)

    counts: dict[str, int] = {}
    now = utcnow()
    for role_id, posts in by_role.items():
        recent = [p for p in posts if p.posted_at > recent_start]
        previous = [p for p in posts if previous_start < p.posted_at <= recent_start]
        counts[role_id] = len(posts)
        db.add(RoleMarketStat(
            role_id=role_id,
            post_count=len(posts),
            recent_count=len(recent),
            previous_count=len(previous),
            period_start=min(p.posted_at for p in posts),
            period_end=max(p.posted_at for p in posts),
            synthetic_only=all(p.type == "synthetic" for p in posts),
            updated_at=now,
        ))
        total = Counter(s for p in posts for s in set(p.skill_ids or []))
        in_recent = Counter(s for p in recent for s in set(p.skill_ids or []))
        in_previous = Counter(s for p in previous for s in set(p.skill_ids or []))
        trend_ok = len(recent) >= config.TREND_MIN_WINDOW_POSTS and len(previous) >= config.TREND_MIN_WINDOW_POSTS
        for skill_id, n in total.items():
            db.add(SkillMarketStat(
                role_id=role_id,
                skill_id=skill_id,
                post_count=n,
                frequency=round(n / len(posts), 4),
                recent_frequency=round(in_recent[skill_id] / len(recent), 4) if trend_ok else None,
                previous_frequency=round(in_previous[skill_id] / len(previous), 4) if trend_ok else None,
                in_role_profile=skill_id in role_skills[role_id],
            ))
        if len(posts) >= config.MIN_ROLE_POSTS:
            for skill_id, rs in role_skills[role_id].items():
                rs.posting_frequency = round(total[skill_id] / len(posts), 4)
    db.flush()
    return counts
