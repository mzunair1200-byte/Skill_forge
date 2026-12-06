"""FastAPI application: CORS, error handlers, routers.

Run: uvicorn app.main:app --reload --port 8001

The server starts answering within seconds. The AI models load in a background thread (~1 minute, mostly
importing PyTorch); until they are ready the resume, skill-gap and learning-path endpoints answer 503
"still starting up", and /api/health reports models_status "loading".
"""

import logging
import threading
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import admin, auth, entries, job_posts, learning_path, profiles, recommendations, resume, roles, skill_gap
from app.config import get_settings
from app.db import SessionLocal, init_db
from app.errors import register_error_handlers
from app.nlp.skill_dictionary import SkillDictionary

settings = get_settings()
logger = logging.getLogger("skillforge")


def load_spacy(model_name: str):
    """spaCy pipeline used only for tokenising (PhraseMatcher); the heavy components are left out."""
    import spacy

    return spacy.load(model_name, exclude=["tok2vec", "tagger", "parser", "attribute_ruler", "lemmatizer", "ner"])


def load_models(app: FastAPI) -> None:
    """Build the skill dictionary, load spaCy + the embedding model, create the resume analyzer (~45 s)."""
    from app.nlp.embedding_service import EmbeddingService
    from app.nlp.skill_extractor import SkillExtractor
    from app.services.resume_analyzer.service import ResumeAnalyzerService
    from app.services.learning_path.service import LearningPathService, load_resources
    from app.services.skill_gap_service import SkillGapService
    from app.services.recommendation_service import RecommendationService

    with SessionLocal() as db:
        dictionary = SkillDictionary.from_db(db)
    if len(dictionary) == 0:
        logger.warning("Skill dictionary is empty. Run scripts/seed_db.py first.")
    service = EmbeddingService(settings.embedding_model, cache_dir=settings.cache_dir)
    dictionary.attach_embeddings(service)
    extractor = SkillExtractor(dictionary, load_spacy(settings.spacy_model))
    app.state.embedding_service = service
    app.state.skill_dictionary = dictionary
    app.state.resume_analyzer = ResumeAnalyzerService(dictionary, extractor, service)
    app.state.skill_gap_service = SkillGapService(dictionary, extractor=extractor, embeddings=service)
    with SessionLocal() as db:
        resources = load_resources(db)
    app.state.learning_path_service = LearningPathService(dictionary, service, resources, app.state.skill_gap_service)
    app.state.recommendation_service = RecommendationService(service, app.state.skill_gap_service)
    app.state.models_loaded = True
    logger.info("Models ready: %d skills in the dictionary", len(dictionary))


def _load_models_in_background(app: FastAPI) -> None:
    started = time.perf_counter()
    try:
        load_models(app)
        app.state.models_status = "ready"
        logger.info("AI models loaded in %.1fs", time.perf_counter() - started)
    except Exception:  # noqa: BLE001  (keep the server up; AI endpoints keep answering 503)
        app.state.models_status = "failed"
        logger.exception("Loading the AI models failed")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_db()
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    app.state.models_loaded = False
    app.state.models_status = "off"
    app.state.embedding_service = None
    app.state.skill_dictionary = None
    app.state.resume_analyzer = None
    app.state.skill_gap_service = None
    app.state.learning_path_service = None
    app.state.recommendation_service = None
    if settings.load_models:
        app.state.models_status = "loading"
        threading.Thread(target=_load_models_in_background, args=(app,), name="load-models", daemon=True).start()
    yield


app = FastAPI(title="SkillForge AI API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["X-Session-Token", "Authorization", "Content-Type"],
)

register_error_handlers(app)

app.include_router(auth.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(profiles.router, prefix="/api")
app.include_router(entries.router, prefix="/api")
app.include_router(roles.router, prefix="/api")
app.include_router(resume.router, prefix="/api")
app.include_router(skill_gap.router, prefix="/api")
app.include_router(job_posts.router, prefix="/api")
app.include_router(learning_path.router, prefix="/api")
app.include_router(recommendations.router, prefix="/api")


@app.get("/api/health", tags=["health"])
def health() -> dict:
    return {
        "status": "ok",
        "models_loaded": bool(getattr(app.state, "models_loaded", False)),
        "models_status": getattr(app.state, "models_status", "off"),  # off | loading | ready | failed
    }
