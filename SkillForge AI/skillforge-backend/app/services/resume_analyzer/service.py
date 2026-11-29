"""ResumeAnalyzerService: upload and analysis pipeline (UC-02, UC-03, FR-09..21).

upload:   validate (Table 5.16 rules 1-3) -> save under UPLOAD_DIR/<profile_id>/ -> Resume row "pending"
analyse:  extract text -> rule 4 (enough words) -> sections -> skills (extract + normalize) -> ATS score ->
          save AtsResult -> merge skills into the profile -> save education/experience/projects ->
          delete the stored file and the extracted text (NFR-S04, NFR-S09) -> "completed"
"""

import logging
import time
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig, get_settings
from app.ids import new_id
from app.models import (
    AtsResult, Profile, ProfileEducation, ProfileExperience, ProfileProject, ProfileSkill, Resume,
)
from app.nlp.embedding_service import EmbeddingService
from app.nlp.skill_dictionary import SkillDictionary
from app.nlp.skill_extractor import SkillExtractor
from app.nlp.skill_normalizer import NormalizedSkill, normalize_candidates, normalize_text
from app.services.resume_analyzer import entries
from app.services.resume_analyzer.ats_scorer import score_resume
from app.services.resume_analyzer.sections import split_sections
from app.services.resume_analyzer.text_extractor import ExtractionError, extract
from app.services.resume_analyzer.validator import UploadRejected, validate_upload

logger = logging.getLogger("skillforge")


class AnalysisError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@dataclass
class AnalysisOutcome:
    ats_result: AtsResult
    skills: list[ProfileSkill]  # the profile's full active skill list after merging
    seconds: float


class ResumeAnalyzerService:
    def __init__(
        self,
        dictionary: SkillDictionary,
        extractor: SkillExtractor,
        embeddings: EmbeddingService,
        config: ScoringConfig = SCORING,
    ) -> None:
        self.dictionary = dictionary
        self.extractor = extractor
        self.embeddings = embeddings
        self.config = config

    # ---------- upload ----------

    def upload(self, db: Session, profile: Profile, file_name: str, data: bytes) -> Resume:
        settings = get_settings()
        file_type = validate_upload(file_name, data, settings.max_upload_mb * 1024 * 1024)

        # Only one resume waits for analysis at a time: drop earlier unanalysed uploads and their files.
        for old in db.scalars(select(Resume).where(
            Resume.profile_id == profile.profile_id, Resume.processing_status.in_(("pending", "failed"))
        )):
            _delete_file(old.stored_path)
            db.delete(old)

        resume_id = new_id("res")
        folder = Path(settings.upload_dir) / profile.profile_id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{resume_id}.{file_type}"
        path.write_bytes(data)

        resume = Resume(
            resume_id=resume_id,
            profile_id=profile.profile_id,
            file_name=Path(file_name).name[:255],
            file_type=file_type,
            file_size=len(data),
            processing_status="pending",
            stored_path=str(path),
        )
        db.add(resume)
        db.commit()
        return resume

    # ---------- analysis ----------

    def analyse(self, db: Session, profile: Profile) -> AnalysisOutcome:
        started = time.perf_counter()
        resume = db.scalars(
            select(Resume)
            .where(Resume.profile_id == profile.profile_id, Resume.processing_status == "pending")
            .order_by(Resume.upload_date.desc())
        ).first()
        if resume is None:
            raise AnalysisError(404, "Please upload your resume first.")

        resume.processing_status = "processing"
        db.commit()
        try:
            data = Path(resume.stored_path or "").read_bytes()
            doc = extract(resume.file_type, data)
            if doc.word_count < self.config.MIN_WORDS:  # Table 5.16 rule 4
                raise AnalysisError(
                    422,
                    "We could only read a few words from this file, so we can't analyse it. If it is a scanned "
                    "document, upload a text-based PDF or Word file. You can also add your skills by hand on "
                    "the Skills page.",
                )
            resume.extracted_text = doc.text
            sections = split_sections(doc.text)
            candidates = self.extractor.extract(sections.by_name, sections.header)
            normalized = normalize_candidates(candidates, self.dictionary, self.embeddings, self.config)
            recognised = sum(1 for n in normalized if n.confirmed)
            score = score_resume(doc, sections, recognised, self.config)

            ats = AtsResult(
                ats_id=new_id("ats"),
                resume_id=resume.resume_id,
                total_score=score.total,
                criteria_scores=score.criteria,
                suggestions=score.suggestions,
                config_version=get_settings().config_version,
            )
            db.add(ats)
            self._merge_skills(db, profile, normalized)
            self._save_entries(db, profile, sections)
            resume.processing_status = "completed"
        except AnalysisError:
            resume.processing_status = "failed"
            raise
        except ExtractionError as exc:
            resume.processing_status = "failed"
            raise AnalysisError(422, f"{exc} Please export it again, or add your skills by hand on the Skills page.") from exc
        except Exception:
            db.rollback()  # discard half-saved results, then record the failure below
            resume.processing_status = "failed"
            raise
        finally:
            # NFR-S04 / NFR-S09: the uploaded file and the raw text are not kept after analysis.
            _delete_file(resume.stored_path)
            resume.stored_path = None
            resume.extracted_text = None
            db.commit()

        db.refresh(profile)
        db.refresh(ats)
        skills = [s for s in profile.skills if not s.removed_by_user]
        seconds = time.perf_counter() - started
        logger.info("Analysed resume %s in %.2fs (score %d, %d skills)", resume.resume_id, seconds, ats.total_score, len(skills))
        return AnalysisOutcome(ats_result=ats, skills=skills, seconds=seconds)

    @staticmethod
    def latest_result(db: Session, profile: Profile) -> AtsResult | None:
        return db.scalars(
            select(AtsResult)
            .join(Resume, Resume.resume_id == AtsResult.resume_id)
            .where(Resume.profile_id == profile.profile_id)
            .order_by(AtsResult.created_at.desc())
        ).first()

    # ---------- merging ----------

    def _merge_skills(self, db: Session, profile: Profile, found: list[NormalizedSkill]) -> None:
        """Add resume skills to the profile without undoing the user's own decisions.

        - A skill the user removed earlier is not added again.
        - A skill the user renamed earlier is not added again under its old resume wording.
        - A skill the user already has: source becomes "both" (if it was "user"); a flagged one keeps its state.
        - Earlier resume skills that this resume doesn't mention are kept (the user may rely on them).
        """
        rows = list(profile.skills)
        by_skill = {r.skill_id: r for r in rows if r.skill_id and not r.removed_by_user}
        removed_ids = {r.skill_id for r in rows if r.removed_by_user and r.skill_id}
        removed_or_edited_names = {
            normalize_text(r.original_name or r.skill_name)
            for r in rows if (r.removed_by_user or r.user_edited)
        }
        active_names = {normalize_text(r.skill_name) for r in rows if not r.removed_by_user}
        next_order = max((r.sort_order for r in rows), default=-1) + 1

        for item in sorted(found, key=lambda n: (not n.confirmed, -n.confidence)):
            existing = by_skill.get(item.skill_id)
            if existing is not None:
                if existing.source == "user":
                    existing.source = "both"
                existing.confidence = max(existing.confidence, item.confidence) if existing.confirmed_by_user else existing.confidence
                existing.original_name = existing.original_name or item.original_name
                existing.section_found = existing.section_found or item.section_found
                continue
            if item.skill_id in removed_ids or normalize_text(item.original_name) in removed_or_edited_names:
                continue
            if normalize_text(item.skill_name) in active_names:
                continue  # same name already on the profile (e.g. a custom skill)
            row = ProfileSkill(
                profile_skill_id=new_id("ps"),
                profile_id=profile.profile_id,
                skill_id=item.skill_id,
                skill_name=item.skill_name,
                original_name=item.original_name,
                category=item.category,
                source="resume",
                section_found=item.section_found,
                confidence=item.confidence,
                confirmed_by_user=item.confirmed,
                flagged_reason=item.flagged_reason,
                sort_order=next_order,
            )
            next_order += 1
            profile.skills.append(row)
            by_skill[item.skill_id] = row
            active_names.add(normalize_text(item.skill_name))

    def _save_entries(self, db: Session, profile: Profile, sections) -> None:
        """Replace the resume-sourced education, experience and projects with what this resume says."""
        pid = profile.profile_id
        db.execute(delete(ProfileEducation).where(ProfileEducation.profile_id == pid, ProfileEducation.source == "resume"))
        db.execute(delete(ProfileExperience).where(ProfileExperience.profile_id == pid, ProfileExperience.source == "resume"))
        db.execute(delete(ProfileProject).where(ProfileProject.profile_id == pid, ProfileProject.source == "resume"))

        for e in entries.parse_education(sections.get("education")):
            db.add(ProfileEducation(education_id=new_id("edu"), profile_id=pid, source="resume", **vars(e)))
        for e in entries.parse_experience(sections.get("experience")):
            db.add(ProfileExperience(experience_id=new_id("exp"), profile_id=pid, source="resume", **vars(e)))

        def find_skills(text: str) -> list[str]:
            names: list[str] = []
            for cand in self.extractor.find_exact(text, "projects"):
                skill = self.dictionary.get(cand.skill_id or "")
                if skill and skill.name not in names:
                    names.append(skill.name)
            return names

        for e in entries.parse_projects(sections.get("projects"), find_skills):
            db.add(ProfileProject(project_id=new_id("proj"), profile_id=pid, source="resume", **vars(e)))
        # Don't expire `profile` here: new ProfileSkill rows are still pending in profile.skills, and expiring the
        # collection would make SQLAlchemy treat them as orphans and drop them. analyse() refreshes after commit.


def _delete_file(path: str | None) -> None:
    if path:
        try:
            Path(path).unlink(missing_ok=True)
        except OSError:
            logger.warning("Could not delete uploaded file %s", path)


__all__ = ["ResumeAnalyzerService", "AnalysisError", "AnalysisOutcome", "UploadRejected"]
