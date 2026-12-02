"""Settings (from environment / .env) and scoring configuration.

SRDS 4.3.3: thresholds and weights live in configuration, not scattered through the code.
"""

from dataclasses import dataclass, field
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./skillforge.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    # Development: also accept the frontend on any localhost port (Vite moves to 5174, 5175... when 5173 is busy).
    # Set CORS_ORIGIN_REGEX= (empty) in production to allow only CORS_ORIGINS.
    cors_origin_regex: str = r"http://(localhost|127\.0\.0\.1)(:\d+)?"
    upload_dir: str = "storage/uploads"
    max_upload_mb: int = 5
    embedding_model: str = "all-MiniLM-L6-v2"
    spacy_model: str = "en_core_web_sm"
    config_version: str = "v1"
    # Load the embedding model and skill dictionary at startup. Tests turn this off and load models once per session.
    load_models: bool = True
    # Pre-computed skill/resource vectors are saved here so later starts skip recomputing them.
    cache_dir: str = "storage/cache"
    seed_dir: str = "data/seed"
    # Login sessions (FR-02): "Remember me" keeps a login this many days, otherwise this many hours.
    session_days_remember: int = 30
    session_hours: int = 24
    # Wrong-password limit per email address: this many failures within the window -> 429.
    login_max_failures: int = 5
    login_window_minutes: int = 15

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


@dataclass(frozen=True)
class ScoringConfig:
    """All tunable weights and thresholds (plan.md section 2). Change here, not in services."""

    # Resume Analyzer (Algorithm 5.1, Table 5.15)
    ATS_WEIGHTS: dict[str, float] = field(
        default_factory=lambda: {
            "section_availability": 0.20,
            "contact_information": 0.15,
            "structure_formatting": 0.20,
            "readability": 0.20,
            "skills_experience": 0.25,
        }
    )
    ATS_LOW_SCORE: float = 0.75
    MIN_WORDS: int = 50
    T_SKILL_MATCH: float = 0.80
    T_FLAG_MIN: float = 0.55

    # Skill Gap Analyzer (Algorithm 5.2, Table 5.17)
    # Calibrated 2026-11-29 on "name: description" skill vectors: unrelated pairs scored <= 0.49 (FastAPI/Python),
    # close pairs 0.58-0.80 (Kubernetes/Docker 0.58, PyTorch/TensorFlow 0.62, PostgreSQL/MySQL 0.77). 0.65 missed most.
    T_PARTIAL: float = 0.55
    ALPHA: float = 0.6
    IMPORTANCE_SCALE: dict[str, float] = field(
        default_factory=lambda: {
            "required": 1.0,
            "preferred": 0.6,
            "bonus": 0.3,
            "high": 1.0,
            "medium": 0.6,
            "low": 0.3,
        }
    )
    PRIORITY_HIGH: float = 0.6
    PRIORITY_MEDIUM: float = 0.3
    MIN_JOB_POST_SKILLS: int = 3  # a pasted job post must name at least this many known skills (Phase E3)

    # Career Recommendation Engine (Algorithm 5.3, plan Phase E4). Weights are rescaled over the factors used (FR-39).
    REC_WEIGHTS: dict[str, float] = field(
        default_factory=lambda: {"skill_match": 0.40, "semantic": 0.30, "market_demand": 0.20, "interest": 0.10}
    )
    # Cosine similarity between texts is turned into 0-1 with a fixed line: SIM_LOW -> 0, SIM_HIGH -> 1 (clipped),
    # so scores are comparable between users (not stretched per user). Calibrated on the hand-made profiles in tests.
    REC_SIM_LOW: float = 0.10
    REC_SIM_HIGH: float = 0.70
    PARTIAL_CREDIT: float = 0.5  # a "partly there" skill counts half in the skill match (same as the gap report)

    # Job-post data (plan Phase E2, FR-59..61, FR-71)
    MIN_ROLE_POSTS: int = 30  # fewer posts for a role -> its posting frequencies are not used (left null)
    TREND_WINDOW_DAYS: int = 182  # "last 6 months" vs "the 6 months before", counted back from the newest post
    DEMAND_HIGH: float = 0.60  # share of the role's posts -> "high demand"
    DEMAND_MODERATE: float = 0.30  # -> "moderate"; below -> "low"
    TREND_RISING: float = 0.08  # +8 percentage points or more between the two windows -> "rising"
    TREND_MIN_WINDOW_POSTS: int = 15  # each window needs this many posts before a trend is reported
    MAX_EXTRA_INSIGHTS: int = 5  # FR-28: skills common in the role's posts but not in the role profile
    EXTRA_INSIGHT_MIN_FREQ: float = 0.15

    # Learning Path Generator (Algorithms 5.4-5.5)
    RELEVANCE_WEIGHTS: tuple[float, float, float] = (0.4, 0.3, 0.3)
    RELEVANCE_THRESHOLD: float = 0.65
    MAX_RESOURCES: int = 3
    HOURS_PER_WEEK: int = 8


SCORING = ScoringConfig()
