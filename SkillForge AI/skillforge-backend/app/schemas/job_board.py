"""Job board schemas (plan Phase F2; types.ts: JobPost, JobPostDetail, JobPostList)."""

from datetime import date

from pydantic import BaseModel


class JobPostSkillOut(BaseModel):
    skill_id: str
    name: str
    have: bool  # the user has this skill (confirmed), same rule as "matched" in the gap report


class JobPostOut(BaseModel):
    posting_id: str
    title: str
    company: str  # made up for sample posts
    location: str
    posted_at: date
    role_id: str | None = None  # the SkillForge career this title maps to, if any
    role_title: str | None = None
    experience: str  # plain words: "Entry level", "2+ years", "Not stated"
    work_setup: str | None = None  # On-site | Hybrid | Remote (Phase F5 job cards)
    job_type: str = "Full-time"  # Full-time | Internship
    salary_min: int | None = None  # PKR a month; sample data: invented
    salary_max: int | None = None
    sample_data: bool  # True = synthetic sample post (always say so in the app)
    skills: list[JobPostSkillOut]
    have_count: int
    skill_count: int

    @classmethod
    def from_post(cls, p) -> "JobPostOut":
        return cls(
            posting_id=p.posting_id, title=p.title, company=p.company, location=p.location, posted_at=p.posted_at,
            role_id=p.role_id, role_title=p.role_title, experience=p.experience, sample_data=p.sample_data,
            work_setup=p.work_setup, job_type=p.job_type, salary_min=p.salary_min, salary_max=p.salary_max,
            skills=[JobPostSkillOut(**vars(s)) for s in p.skills], have_count=p.have_count, skill_count=p.skill_count,
        )


class JobPostDetailOut(JobPostOut):
    description: str

    @classmethod
    def from_post(cls, p) -> "JobPostDetailOut":
        return cls(**JobPostOut.from_post(p).model_dump(), description=p.description)


class JobPostListOut(BaseModel):
    items: list[JobPostOut]
    total: int
    page: int
    page_size: int
    cities: list[str]  # every city in the data, for the filter ("Remote" last)
    sample_data: bool
