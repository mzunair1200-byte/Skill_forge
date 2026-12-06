"""Load, validate and upsert the seed data in data/seed/ (skills, roles, prerequisites, resources).

Used by scripts/seed_db.py and the tests. Running it twice gives the same database (idempotent).
Entries removed from the seed files are NOT deleted from the database (profiles and reports may point at them);
they are reported as "stale" instead.
"""

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import CareerRole, LearningResource, ResourceSkill, RoleSkill, Skill, SkillAlias, SkillPrerequisite
from app.nlp.skill_normalizer import normalize_text
from app.schemas.skill import SKILL_CATEGORIES

IMPORTANCE_LEVELS = {"required", "preferred", "bonus", "high", "medium", "low"}
RESOURCE_TYPES = {"course", "tutorial", "documentation", "book", "project"}
FRONTEND_ROLE_IDS = {
    "role_fullstack_ai", "role_ml_engineer", "role_cloud_devops", "role_data_scientist", "role_frontend_architect",
    # Phase E4: 10 roles so career recommendations have a real choice (also used by data/jobs/role_title_rules.json)
    "role_backend_engineer", "role_mobile_developer", "role_data_analyst", "role_cybersecurity_analyst",
    "role_data_engineer",
    # Phase F3b: 19 more first-job careers (29 in all)
    "role_fullstack_developer", "role_ai_engineer", "role_mlops_engineer", "role_bi_analyst", "role_cloud_engineer",
    "role_devsecops_engineer", "role_network_engineer", "role_it_support", "role_database_administrator",
    "role_qa_engineer", "role_android_developer", "role_ios_developer", "role_game_developer", "role_ui_ux_designer",
    "role_product_manager", "role_technical_writer", "role_blockchain_developer", "role_wordpress_developer",
    "role_embedded_engineer",
}


@dataclass
class SeedData:
    skills: list[dict]
    roles: list[dict]
    prerequisites: list[dict]
    resources: list[dict]


@dataclass
class SeedCounts:
    skills: int = 0
    aliases: int = 0
    prerequisites: int = 0
    roles: int = 0
    role_skills: int = 0
    resources: int = 0
    resource_skills: int = 0
    stale: dict[str, list[str]] = field(default_factory=dict)


class SeedError(ValueError):
    pass


def load_seed_files(seed_dir: str | Path) -> SeedData:
    base = Path(seed_dir)

    def read(name: str) -> list[dict]:
        return json.loads((base / f"{name}.json").read_text(encoding="utf-8"))

    return SeedData(read("skills"), read("roles"), read("prerequisites"), read("resources"))


# ---------- validation ----------

def find_cycle(requires: dict[str, list[str]]) -> list[str] | None:
    """Return one prerequisite cycle as a list of skill ids (first == last), or None."""
    WHITE, GREY, BLACK = 0, 1, 2
    colour: dict[str, int] = {}
    path: list[str] = []

    def visit(node: str) -> list[str] | None:
        colour[node] = GREY
        path.append(node)
        for nxt in requires.get(node, []):
            state = colour.get(nxt, WHITE)
            if state == GREY:
                return path[path.index(nxt):] + [nxt]
            if state == WHITE:
                found = visit(nxt)
                if found:
                    return found
        path.pop()
        colour[node] = BLACK
        return None

    for start in sorted(requires):
        if colour.get(start, WHITE) == WHITE:
            found = visit(start)
            if found:
                return found
    return None


def validate(data: SeedData) -> list[str]:
    """All problems found in the seed data (empty list = valid)."""
    errors: list[str] = []
    skill_ids: set[str] = set()
    names: dict[str, str] = {}
    alias_owner: dict[str, str] = {}

    for s in data.skills:
        sid = s.get("skill_id", "")
        if not sid.startswith("sk_"):
            errors.append(f"skill id must start with sk_: {sid!r}")
        if sid in skill_ids:
            errors.append(f"duplicate skill id {sid}")
        skill_ids.add(sid)
        if s.get("category") not in SKILL_CATEGORIES:
            errors.append(f"{sid}: unknown category {s.get('category')!r}")
        if not s.get("name") or not s.get("description"):
            errors.append(f"{sid}: name and description are required")
        norm_name = normalize_text(s.get("name", ""))
        if norm_name in names:
            errors.append(f"{sid}: name {s['name']!r} duplicates {names[norm_name]}")
        names[norm_name] = sid

    for s in data.skills:
        for alias in s.get("aliases", []):
            norm = normalize_text(alias)
            if norm != alias:
                errors.append(f"{s['skill_id']}: alias {alias!r} must be lower-case with single spaces")
            if norm in names and names[norm] != s["skill_id"]:
                errors.append(f"{s['skill_id']}: alias {alias!r} is the name of {names[norm]}")
            if norm in alias_owner and alias_owner[norm] != s["skill_id"]:
                errors.append(f"alias {alias!r} used by both {alias_owner[norm]} and {s['skill_id']}")
            alias_owner[norm] = s["skill_id"]

    role_ids: set[str] = set()
    for r in data.roles:
        rid = r.get("role_id", "")
        if rid in role_ids:
            errors.append(f"duplicate role id {rid}")
        role_ids.add(rid)
        seen: set[str] = set()
        for rs in r.get("skills", []):
            if rs["skill_id"] not in skill_ids:
                errors.append(f"{rid}: unknown skill {rs['skill_id']}")
            if rs["skill_id"] in seen:
                errors.append(f"{rid}: skill {rs['skill_id']} listed twice")
            seen.add(rs["skill_id"])
            if rs.get("importance_level") not in IMPORTANCE_LEVELS:
                errors.append(f"{rid}: bad importance_level for {rs['skill_id']}")
    if role_ids != FRONTEND_ROLE_IDS:
        errors.append(f"roles must be exactly the frontend's role ids; got {sorted(role_ids)}")
    for r in data.roles:  # Phase F3b career facts
        rid = r.get("role_id", "")
        if not r.get("first_job_titles"):
            errors.append(f"{rid}: needs first_job_titles")
        months = r.get("months_to_job_ready")
        if not (isinstance(months, list) and len(months) == 2 and 0 < months[0] <= months[1] <= 36):
            errors.append(f"{rid}: months_to_job_ready must be [min, max] months")
        for other in r.get("related_roles", []):
            if other not in role_ids or other == rid:
                errors.append(f"{rid}: related role {other} is not another known role")
        if not r.get("leads_to"):
            errors.append(f"{rid}: needs leads_to")

    requires: dict[str, list[str]] = {}
    for p in data.prerequisites:
        sid = p["skill_id"]
        for x in [sid, *p["requires"]]:
            if x not in skill_ids:
                errors.append(f"prerequisites: unknown skill {x}")
        if sid in p["requires"]:
            errors.append(f"prerequisites: {sid} requires itself")
        requires.setdefault(sid, []).extend(p["requires"])
    cycle = find_cycle(requires)
    if cycle:
        errors.append("prerequisite cycle: " + " -> ".join(cycle))

    resource_ids: set[str] = set()
    for res in data.resources:
        rid = res.get("resource_id", "")
        if rid in resource_ids:
            errors.append(f"duplicate resource id {rid}")
        resource_ids.add(rid)
        if not res.get("title") or not str(res.get("url", "")).startswith("https://"):
            errors.append(f"{rid}: needs a title and an https:// url")
        if res.get("resource_type") not in RESOURCE_TYPES:
            errors.append(f"{rid}: bad resource_type {res.get('resource_type')!r}")
        if not res.get("skills"):
            errors.append(f"{rid}: must list at least one skill")
        for sid in res.get("skills", []):
            if sid not in skill_ids:
                errors.append(f"{rid}: unknown skill {sid}")
    return errors


# ---------- upsert ----------

def _alias_id(alias: str) -> str:
    return "al_" + hashlib.sha1(alias.encode("utf-8")).hexdigest()[:12]


def upsert(db: Session, data: SeedData) -> SeedCounts:
    errors = validate(data)
    if errors:
        raise SeedError("Seed data is invalid:\n  " + "\n  ".join(errors))
    counts = SeedCounts()

    # Skills
    for s in data.skills:
        skill = db.get(Skill, s["skill_id"]) or Skill(skill_id=s["skill_id"])
        skill.name = s["name"]
        skill.category = s["category"]
        skill.description = s["description"]
        skill.topics = list(s.get("topics", []))
        skill.case_sensitive = bool(s.get("case_sensitive", False))
        db.add(skill)
    db.flush()
    counts.skills = len(data.skills)

    # Aliases: replace the whole table so aliases can move between skills.
    db.execute(delete(SkillAlias))
    db.flush()
    for s in data.skills:
        for alias in sorted(set(s.get("aliases", []))):
            db.add(SkillAlias(alias_id=_alias_id(alias), skill_id=s["skill_id"], alias_text=alias))
            counts.aliases += 1

    # Prerequisites: replace.
    db.execute(delete(SkillPrerequisite))
    for p in data.prerequisites:
        for req in sorted(set(p["requires"])):
            db.add(SkillPrerequisite(skill_id=p["skill_id"], prerequisite_skill_id=req))
            counts.prerequisites += 1

    # Roles and their skills (posting_frequency is kept: it comes from the Job Market module later).
    for r in data.roles:
        role = db.get(CareerRole, r["role_id"]) or CareerRole(role_id=r["role_id"])
        role.title = r["title"]
        role.category = r["category"]
        role.description = r["description"]
        role.first_job_titles = list(r.get("first_job_titles", []))
        role.months_min, role.months_max = (r.get("months_to_job_ready") or [None, None])[:2]
        role.related_roles = list(r.get("related_roles", []))
        role.leads_to = list(r.get("leads_to", []))
        db.add(role)
        db.flush()
        old = {rs.skill_id: rs for rs in db.scalars(select(RoleSkill).where(RoleSkill.role_id == r["role_id"]))}
        wanted = {rs["skill_id"]: rs["importance_level"] for rs in r["skills"]}
        for sid, row in old.items():
            if sid not in wanted:
                db.delete(row)
        for sid, level in wanted.items():
            row = old.get(sid) or RoleSkill(role_id=r["role_id"], skill_id=sid)
            row.importance_level = level
            db.add(row)
        counts.role_skills += len(wanted)
    counts.roles = len(data.roles)

    # Learning resources and their skills.
    for res in data.resources:
        row = db.get(LearningResource, res["resource_id"]) or LearningResource(resource_id=res["resource_id"])
        row.title = res["title"]
        row.description = res.get("description", "")
        row.url = res["url"]
        row.resource_type = res["resource_type"]
        row.source = res.get("source", "")
        row.topics = list(res.get("topics", []))
        row.estimated_hours = res.get("estimated_hours")
        db.add(row)
        db.flush()
        db.execute(delete(ResourceSkill).where(ResourceSkill.resource_id == res["resource_id"]))
        for sid in sorted(set(res["skills"])):
            db.add(ResourceSkill(resource_id=res["resource_id"], skill_id=sid))
            counts.resource_skills += 1
    counts.resources = len(data.resources)

    db.commit()

    seed_ids = {
        "skills": ({s["skill_id"] for s in data.skills}, select(Skill.skill_id)),
        "roles": ({r["role_id"] for r in data.roles}, select(CareerRole.role_id)),
        "resources": ({r["resource_id"] for r in data.resources}, select(LearningResource.resource_id)),
    }
    for kind, (ids, query) in seed_ids.items():
        stale = sorted(set(db.scalars(query)) - ids)
        if stale:
            counts.stale[kind] = stale
    return counts
