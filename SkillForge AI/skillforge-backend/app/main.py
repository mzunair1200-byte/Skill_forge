"""FastAPI application: CORS, error handlers, routers.

Run: uvicorn app.main:app --reload --port 8000
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import profiles, roles
from app.config import get_settings
from app.db import init_db
from app.errors import register_error_handlers

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_db()
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    # NLP models (spaCy, sentence-transformers) are loaded here from Phase 2/3 onwards.
    app.state.models_loaded = False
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
