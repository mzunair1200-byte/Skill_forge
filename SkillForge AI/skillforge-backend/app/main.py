"""FastAPI application: CORS, error handlers, routers.

Run: uvicorn app.main:app --reload --port 8000
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import profiles, roles
from app.config import get_settings
from app.db import SessionLocal, init_db
from app.errors import register_error_handlers
from app.nlp.skill_dictionary import SkillDictionary

settings = get_settings()
logger = logging.getLogger("skillforge")


def load_models(app: FastAPI) -> None:
    """Build the in-memory skill dictionary and pre-compute skill embeddings (slow: ~40 s+)."""
    from app.nlp.embedding_service import EmbeddingService

    with SessionLocal() as db:
        dictionary = SkillDictionary.from_db(db)
    if len(dictionary) == 0:
        logger.warning("Skill dictionary is empty. Run scripts/seed_db.py first.")
    service = EmbeddingService(settings.embedding_model)
    dictionary.attach_embeddings(service)
    app.state.embedding_service = service
    app.state.skill_dictionary = dictionary
    app.state.models_loaded = True
    logger.info("Skill dictionary ready: %d skills", len(dictionary))


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_db()
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    app.state.models_loaded = False
    app.state.embedding_service = None
    app.state.skill_dictionary = None
    if settings.load_models:
        load_models(app)
    yield


app = FastAPI(title="SkillForge AI API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["X-Session-Token", "Authorization", "Content-Type"],
)

register_error_handlers(app)

app.include_router(profiles.router, prefix="/api")
app.include_router(roles.router, prefix="/api")


@app.get("/api/health", tags=["health"])
def health() -> dict:
    return {"status": "ok", "models_loaded": bool(getattr(app.state, "models_loaded", False))}
