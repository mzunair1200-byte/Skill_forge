"""SQLAlchemy ORM models (SRDS 5.3.2, Tables 5.5-5.9). Importing this package registers every table."""

from app.models.account import AuthSession, UserAccount
from app.models.profile import Profile, ProfileEducation, ProfileExperience, ProfileProject
from app.models.resume import AtsResult, Resume
from app.models.skill import ProfileSkill, Skill, SkillAlias, SkillPrerequisite
from app.models.role import CareerRole, RoleSkill
from app.models.skill_gap import SkillGapItem, SkillGapReport
from app.models.learning import LearningPath, LearningResource, LearningStep, ResourceSkill, StepResource
from app.models.market import DataSource, JobPosting, RoleMarketStat, SkillMarketStat
from app.models.recommendation import CareerRecommendation, RecommendationRun

__all__ = [
    "UserAccount",
    "AuthSession",
    "Profile",
    "ProfileEducation",
    "ProfileExperience",
    "ProfileProject",
    "Resume",
    "AtsResult",
    "Skill",
    "SkillAlias",
    "SkillPrerequisite",
    "ProfileSkill",
    "CareerRole",
    "RoleSkill",
    "SkillGapReport",
    "SkillGapItem",
    "LearningResource",
    "ResourceSkill",
    "LearningPath",
    "LearningStep",
    "StepResource",
    "DataSource",
    "JobPosting",
    "RoleMarketStat",
    "SkillMarketStat",
    "RecommendationRun",
    "CareerRecommendation",
]
