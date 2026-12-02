"""Career recommendation schemas (types.ts: CareerRecommendation)."""

from pydantic import BaseModel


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

    @classmethod
    def from_row(cls, rec) -> "CareerRecommendationOut":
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
        )
