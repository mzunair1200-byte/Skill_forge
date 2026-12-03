"""Career recommendation schemas (types.ts: CareerRecommendation)."""

from pydantic import BaseModel

FACTOR_KEYS = ("skill_match", "semantic", "market_demand", "interest")
SCORE_FIELD = {
    "skill_match": "skill_match_score",
    "semantic": "semantic_score",
    "market_demand": "demand_score",
    "interest": "interest_score",
}


class CareerRecommendationOut(BaseModel):
    recommendation_id: str
    run_id: str
    role_id: str
    role_title: str
    category: str
    rank: int
    final_score: float  # 0-100
    skill_match_score: float
    semantic_score: float
    demand_score: float | None  # null = job demand not used (no job data)
    interest_score: float | None  # null = interest not used (no interests given)
    explanation: str
    top_matching_skills: list[str]
    key_missing_skills: list[str]
    # Phase E5 (shown on the Careers page): points each factor added to final_score (null = not used),
    # the career's required skills, and the job posts behind the demand factor.
    contributions: dict[str, float | None]
    required_skills: list[str]
    post_count: int | None = None
    sample_data: bool = False

    @classmethod
    def from_row(cls, rec, market: dict[str, tuple[int, bool]] | None = None) -> "CareerRecommendationOut":
        weights = rec.run.weights_used or {}
        contributions: dict[str, float | None] = {}
        for f in FACTOR_KEYS:
            score = getattr(rec, SCORE_FIELD[f])
            contributions[f] = None if score is None or f not in (rec.run.factors_used or []) \
                else round(weights.get(f, 0.0) * score, 1)
        required = sorted(
            (rs.skill.name for rs in rec.role.skills if rs.importance_level == "required"), key=str.lower
        )
        posts, sample = (market or {}).get(rec.role_id, (None, False))
        return cls(
            recommendation_id=rec.recommendation_id,
            run_id=rec.run_id,
            role_id=rec.role_id,
            role_title=rec.role.title,
            category=rec.role.category,
            rank=rec.rank,
            final_score=rec.final_score,
            skill_match_score=rec.skill_match_score,
            semantic_score=rec.semantic_score,
            demand_score=rec.demand_score,
            interest_score=rec.interest_score,
            explanation=rec.explanation,
            top_matching_skills=list(rec.top_matching_skills or []),
            key_missing_skills=list(rec.key_missing_skills or []),
            contributions=contributions,
            required_skills=required,
            post_count=posts if rec.demand_score is not None else None,
            sample_data=sample,
        )
