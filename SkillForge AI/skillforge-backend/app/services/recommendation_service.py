"""Career Recommendation Engine (SRDS 2.3.3, FR-32..42, Algorithm 5.3; plan Phase E4).

For every career role:
  SM  skill match       importance-weighted share of the role's skills the user has (partly there = half),
                        using exactly the same matching as the Skill Gap Analyzer (`classify`)
  SS  semantic          cosine(profile text, role text) put on 0-1 with a fixed line (REC_SIM_LOW..REC_SIM_HIGH);
                        profile text = confirmed skills + career goal + education background
  MD  market demand     role's job posts / the most posts any role has; left out without job data (FR-71)
  IA  interest          similarity of interests + preferred industry + career goal to the role; left out if none given
  Final = sum(w_f * f) / sum(w_f) over the factors used (FR-39), x 100. Rank by final, ties by SM.
The explanation is built only from these real numbers (no LLM in this round): skills the user has, the main
missing skills, the demand, what each factor added, and which factors were left out and why (FR-40, FR-42).
"""

import logging
import time
from dataclasses import dataclass, field

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig, get_settings
from app.ids import new_id
from app.models import CareerRecommendation, CareerRole, Profile, RecommendationRun, RoleMarketStat, RoleSkill
from app.nlp.embedding_service import EmbeddingService
from app.services.skill_gap_service import SkillGapService, classify

logger = logging.getLogger("skillforge")

FACTORS = ("skill_match", "semantic", "market_demand", "interest")
FACTOR_LABEL = {
    "skill_match": "skill match",
    "semantic": "profile similarity",
    "market_demand": "job demand",
    "interest": "interest match",
}
EXPERIENCE_LABEL = {
    "student": "a student",
    "fresh_graduate": "a fresh graduate",
    "1_3_years": "someone with 1 to 3 years of experience",
    "3_plus_years": "someone with more than 3 years of experience",
}


class NoSkillsYet(Exception):
    pass


@dataclass
class RoleScore:
    role: CareerRole
    total_skills: int
    have: list[str]  # matched skill names, most important first
    partly: list[str]
    missing: list[str]  # most important first
    skill_match: float  # 0-1
    semantic: float
    market_demand: float | None
    interest: float | None
    post_count: int | None = None
    final: float = 0.0
    contributions: dict[str, float] = field(default_factory=dict)  # points (0-100 scale) each factor added


def scale_similarity(cos: float, config: ScoringConfig = SCORING) -> float:
    span = config.REC_SIM_HIGH - config.REC_SIM_LOW
    return float(np.clip((cos - config.REC_SIM_LOW) / span, 0.0, 1.0))


def rescaled_weights(used: list[str], config: ScoringConfig = SCORING) -> dict[str, float]:
    """FR-39: the weights of the factors used, rescaled to add up to 1."""
    total = sum(config.REC_WEIGHTS[f] for f in used)
    return {f: config.REC_WEIGHTS[f] / total for f in used}


EVIDENCE_MIN_SKILLS = 2  # a project or job is named only when it shows at least this many of the career's skills
WORK_LABEL = {"job": "Your job", "internship": "Your internship", "freelance": "Your freelance work",
              "research": "Your research"}


@dataclass
class WorkItem:
    """A project or a job from the profile, with the dictionary skills it shows (Phase F5)."""
    label: str  # 'Your project "Sales dashboard"', "Your internship at Brightpath Labs"
    skills: list[str]  # skill names, in the order found


def _join(names: list[str]) -> str:
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


class RecommendationService:
    def __init__(
        self,
        embeddings: EmbeddingService,
        gap_service: SkillGapService,
        config: ScoringConfig = SCORING,
    ) -> None:
        self.embeddings = embeddings
        self.gap_service = gap_service
        self.dictionary = gap_service.dictionary
        self.config = config

    # ---------- texts ----------

    @staticmethod
    def role_text(role: CareerRole, skill_names: list[str]) -> str:
        # Title + skills only (Phase F3b). The prose description and category used to be part of this text, but with
        # 29 close careers they decided rankings by noise: on 14 clear test profiles (no job data) they gave 12/14 right
        # (Network Engineer beat Cybersecurity Analyst for a pen-testing profile, Full Stack beat Frontend for a
        # frontend-only one); title + skills gave 14/14. The description is still shown to people, just not embedded.
        return f"{role.title}. Skills: {', '.join(skill_names)}."

    @staticmethod
    def profile_text(profile: Profile, skill_names: list[str]) -> str:
        parts = [f"Skills: {', '.join(skill_names)}."]
        if profile.career_goal.strip():
            parts.append(f"Career goal: {profile.career_goal.strip()}.")
        if profile.academic_background.strip():
            parts.append(f"Education: {profile.academic_background.strip()}.")
        return " ".join(parts)

    @staticmethod
    def interest_text(profile: Profile) -> str | None:
        parts = [i.strip() for i in (profile.interests or []) if i.strip()]
        if profile.preferred_industry.strip():
            parts.append(f"industry: {profile.preferred_industry.strip()}")
        if profile.career_goal.strip():
            parts.append(profile.career_goal.strip())
        return ", ".join(parts) if parts else None

    # ---------- scoring ----------

    def score_roles(self, db: Session, profile: Profile) -> list[RoleScore]:
        user_skills = self.gap_service.user_skills(profile)
        if not user_skills:
            raise NoSkillsYet()
        roles = list(db.scalars(select(CareerRole).order_by(CareerRole.role_id)))
        role_skills: dict[str, list[RoleSkill]] = {r.role_id: [] for r in roles}
        for rs in db.scalars(select(RoleSkill)):
            role_skills.setdefault(rs.role_id, []).append(rs)

        # MD: only roles with enough posts count; the factor is used when at least one role has data
        stats = {s.role_id: s for s in db.scalars(select(RoleMarketStat))}
        enough = {rid: s.post_count for rid, s in stats.items() if s.post_count >= self.config.MIN_ROLE_POSTS}
        max_posts = max(enough.values(), default=0)

        names_of = lambda rid: [self.dictionary.get(rs.skill_id).name if self.dictionary.get(rs.skill_id) else rs.skill_id  # noqa: E731
                                for rs in role_skills.get(rid, [])]
        role_vecs = self.embeddings.encode_cached([self.role_text(r, names_of(r.role_id)) for r in roles])
        interest_role_vecs = self.embeddings.encode_cached([f"{r.title}. {r.category}. {r.description}" for r in roles])
        profile_vec = self.embeddings.encode([self.profile_text(profile, [u.name for u in user_skills])])[0]
        interest = self.interest_text(profile)
        interest_vec = self.embeddings.encode([interest])[0] if interest else None

        scores: list[RoleScore] = []
        for n, role in enumerate(roles):
            items = classify(role_skills.get(role.role_id, []), user_skills, self.dictionary, self.config)
            weight = {i.skill_id: self.config.IMPORTANCE_SCALE.get(i.importance, 0.6) for i in items}
            credit = {"matched": 1.0, "partial": self.config.PARTIAL_CREDIT, "missing": 0.0}
            total_w = sum(weight.values()) or 1.0
            sm = sum(weight[i.skill_id] * credit[i.status] for i in items) / total_w
            by_importance = sorted(items, key=lambda i: -weight[i.skill_id])
            scores.append(RoleScore(
                role=role,
                total_skills=len(items),
                have=[i.skill_name for i in by_importance if i.status == "matched"],
                partly=[i.skill_name for i in by_importance if i.status == "partial"],
                missing=[i.skill_name for i in items if i.status == "missing"],  # classify order = priority
                skill_match=sm,
                semantic=scale_similarity(float(role_vecs[n] @ profile_vec), self.config),
                market_demand=(enough[role.role_id] / max_posts) if max_posts and role.role_id in enough else (0.0 if max_posts else None),
                interest=scale_similarity(float(interest_role_vecs[n] @ interest_vec), self.config) if interest_vec is not None else None,
                post_count=stats[role.role_id].post_count if role.role_id in stats else None,
            ))

        used = [f for f in FACTORS if all(getattr(s, f) is not None for s in scores)]
        weights = rescaled_weights(used, self.config)
        for s in scores:
            s.contributions = {f: 100 * weights[f] * getattr(s, f) for f in used}
            s.final = sum(s.contributions.values())
        scores.sort(key=lambda s: (-s.final, -s.skill_match, s.role.title))
        return scores

    # ---------- evidence from projects and experience (Phase F5) ----------

    def work_items(self, profile: Profile) -> list[WorkItem]:
        """Projects and jobs with the skills each one shows. Projects: their skill list (from the resume or typed by
        the user) plus skills named in the text; jobs: skills named in the title and description."""
        extractor = getattr(self.gap_service, "extractor", None)

        def named_in(text: str) -> list[str]:
            if extractor is None or not text.strip():
                return []
            out: list[str] = []
            for cand in extractor.find_exact(text, "projects"):
                skill = self.dictionary.get(cand.skill_id or "")
                if skill and skill.name not in out:
                    out.append(skill.name)
            return out

        items: list[WorkItem] = []
        for proj in profile.projects:
            names: list[str] = []
            for raw in list(proj.skills or []) + named_in(f"{proj.title}. {proj.description}"):
                skill = self.dictionary.lookup(raw)
                name = skill.name if skill else raw
                if name not in names:
                    names.append(name)
            items.append(WorkItem(f'Your project "{proj.title}"', names))
        for job in profile.experience:
            where = f" at {job.organization}" if job.organization else f" as {job.title}"
            items.append(WorkItem(f"{WORK_LABEL.get(job.type, 'Your job')}{where}",
                                  named_in(f"{job.title}. {job.description}")))
        return [i for i in items if i.skills]

    @staticmethod
    def best_evidence(have: list[str], items: list[WorkItem]) -> tuple[WorkItem, list[str]] | None:
        """The project or job that shows the most skills the user has for this career (at least EVIDENCE_MIN_SKILLS)."""
        best: tuple[WorkItem, list[str]] | None = None
        for item in items:
            shared = [name for name in have if name in item.skills]  # career order: most important first
            if len(shared) >= EVIDENCE_MIN_SKILLS and (best is None or len(shared) > len(best[1])):
                best = (item, shared)
        return best

    # ---------- explanation ----------

    def explain(self, s: RoleScore, profile: Profile, used: list[str], sample_data: bool,
                work: list[WorkItem] | None = None) -> str:
        title = s.role.title
        sentences: list[str] = []
        if s.have:
            sentences.append(
                f"You already have {len(s.have)} of the {s.total_skills} skills {title} asks for, "
                f"including {_join(s.have[:3])}."
            )
            evidence = self.best_evidence(s.have, work or [])
            if evidence:  # Phase F5: point to the user's own work, not only to a skill list
                item, shared = evidence
                sentences.append(f"{item.label} used {_join(shared[:3])}, which {title} needs.")
        else:
            sentences.append(f"You don't have any of the {s.total_skills} skills {title} asks for yet.")
        if s.partly:
            sentences.append(f"You are partly there with {_join(s.partly[:2])}.")
        if s.missing:
            sentences.append(f"The main skills to learn are {_join(s.missing[:3])}.")
        if s.market_demand is not None and s.post_count:
            sentences.append(f"It appears in {s.post_count} {'sample ' if sample_data else ''}job posts.")
        if profile.experience_level in EXPERIENCE_LABEL and s.missing:
            sentences.append(f"As {EXPERIENCE_LABEL[profile.experience_level]}, start with the first missing skills.")
        parts = [f"{FACTOR_LABEL[f]} {round(s.contributions[f])}" for f in used]
        sentences.append(f"How the {round(s.final)}% adds up: {_join(parts)} points.")
        left_out = [f for f in FACTORS if f not in used]
        if "market_demand" in left_out:
            sentences.append("Job demand isn't used yet because there isn't enough job post data.")
        if "interest" in left_out:
            sentences.append("Add your interests on the Skills page to include them.")
        return " ".join(sentences)

    # ---------- run ----------

    def recommend(self, db: Session, profile: Profile) -> RecommendationRun:
        started = time.perf_counter()
        scores = self.score_roles(db, profile)
        used = [f for f in FACTORS if f in scores[0].contributions] if scores else []
        weights = rescaled_weights(used, self.config) if used else {}
        left_out = [FACTOR_LABEL[f] for f in FACTORS if f not in used]
        sample_data = bool(db.scalars(select(RoleMarketStat.synthetic_only)).first())
        work = self.work_items(profile)

        run = RecommendationRun(
            run_id=new_id("run"),
            profile_id=profile.profile_id,
            weights_used={f: round(weights.get(f, 0.0), 4) for f in FACTORS},
            factors_used=used,
            rebalanced_note=(
                f"Left out: {_join(left_out)}. The other weights were scaled up to add to 100%." if left_out else None
            ),
            config_version=get_settings().config_version,
        )
        run.recommendations = [
            CareerRecommendation(
                recommendation_id=new_id("rec"),
                role_id=s.role.role_id,
                rank=rank,
                final_score=round(s.final, 1),
                skill_match_score=round(100 * s.skill_match, 1),
                semantic_score=round(100 * s.semantic, 1),
                demand_score=round(100 * s.market_demand, 1) if "market_demand" in used else None,
                interest_score=round(100 * s.interest, 1) if "interest" in used else None,
                explanation=self.explain(s, profile, used, sample_data, work),
                top_matching_skills=s.have[:5],
                key_missing_skills=s.missing[:5],
            )
            for rank, s in enumerate(scores, start=1)
        ]
        db.add(run)
        db.commit()
        db.refresh(run)
        logger.info("Recommended %d careers for %s in %.2fs (factors: %s)", len(scores), profile.profile_id,
                    time.perf_counter() - started, ", ".join(used))
        return run
