"""/profiles/{id}/resume routes: upload and analyse a resume, read the latest analysis (UC-02, UC-03)."""

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import Profile
from app.schemas.resume import AnalysisResult, AnalysisStage, AtsResultOut, UploadResult
from app.security import get_owned_profile
from app.services import profile_service
from app.services.resume_analyzer.service import AnalysisError, ResumeAnalyzerService
from app.services.resume_analyzer.validator import UploadRejected

router = APIRouter(prefix="/profiles/{profile_id}/resume", tags=["resume"])


def get_analyzer(request: Request) -> ResumeAnalyzerService:
    analyzer = getattr(request.app.state, "resume_analyzer", None)
    if analyzer is None:
        raise HTTPException(
            status_code=503, detail="The resume analyzer is still starting up. Please try again in a minute."
        )
    return analyzer


@router.post("", response_model=UploadResult, status_code=201)
def upload_resume(
    file: UploadFile = File(...),
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
    analyzer: ResumeAnalyzerService = Depends(get_analyzer),
) -> UploadResult:
    limit = get_settings().max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)  # one byte over the limit is enough to reject it
    try:
        resume = analyzer.upload(db, profile, file.filename or "", data)
    except UploadRejected as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return UploadResult(
        resume_id=resume.resume_id,
        message="Resume uploaded. We're ready to analyse it.",
        file_name=resume.file_name,
    )


@router.post("/analysis", response_model=AnalysisResult)
def analyse_resume(
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
    analyzer: ResumeAnalyzerService = Depends(get_analyzer),
) -> AnalysisResult:
    try:
        outcome = analyzer.analyse(db, profile)
    except AnalysisError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    return AnalysisResult(
        ats_result=AtsResultOut.model_validate(outcome.ats_result),
        extracted_skills=[profile_service.skill_out(s) for s in outcome.skills],
        stages=[AnalysisStage(**vars(s)) for s in outcome.stages],
    )


@router.get("/analysis", response_model=AtsResultOut)
def get_analysis(
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
) -> AtsResultOut:
    # Reading a saved result doesn't need the NLP models, so this works while they are still loading.
    result = ResumeAnalyzerService.latest_result(db, profile)
    if result is None:
        raise HTTPException(status_code=404, detail="No resume analysis yet. Upload your resume to get one.")
    return AtsResultOut.model_validate(result)
