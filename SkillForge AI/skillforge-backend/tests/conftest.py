"""Test setup: a throw-away SQLite file and upload folder, fresh tables per test, two logged-in test accounts.

Environment variables are set before `app` is imported so the app's engine points at the test DB.
"""

import os
import shutil
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="skillforge_test_"))
os.environ["DATABASE_URL"] = f"sqlite:///{(_TMP / 'test.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(_TMP / "uploads")
os.environ["LOAD_MODELS"] = "false"  # the slow embedding model is loaded once, only by tests that need it
SEED_DIR = Path(__file__).resolve().parents[1] / "data" / "seed"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402  (also registers every model via app.security -> app.models)

# Login tokens of two test accounts that exist in every test (created by `fresh_db`).
TOKEN_A = "sf_auth_test-aaaaaaaa-1111"
TOKEN_B = "sf_auth_test-bbbbbbbb-2222"


def auth(token: str = TOKEN_A) -> dict[str, str]:
    return {"X-Session-Token": token, "Authorization": f"Bearer {token}"}


def _add_test_account(db, account_id: str, email: str, token: str) -> None:
    from datetime import timedelta

    from app.ids import utcnow
    from app.models import AuthSession, UserAccount
    from app.security import hash_token

    # "!" is not a valid hash, so nobody can log in to these accounts with a password; they use the token.
    db.add(UserAccount(account_id=account_id, name=account_id, email=email, password_hash="!"))
    db.add(AuthSession(session_id=f"sess_{account_id}", account_id=account_id, token_hash=hash_token(token),
                       expires_at=utcnow() + timedelta(days=1)))


@pytest.fixture(autouse=True)
def fresh_db():
    from app.services.auth_service import reset_login_limits

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    reset_login_limits()
    with SessionLocal() as db:
        _add_test_account(db, "acc_test_a", "a@example.com", TOKEN_A)
        _add_test_account(db, "acc_test_b", "b@example.com", TOKEN_B)
        db.commit()
    yield


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="session")
def seed_data():
    from app.seed import load_seed_files

    return load_seed_files(SEED_DIR)


@pytest.fixture
def seeded(db, seed_data):
    """Database loaded with the real seed files."""
    from app.seed import upsert

    return upsert(db, seed_data)


@pytest.fixture(scope="session")
def embedding_service():
    """The real all-MiniLM-L6-v2 model, loaded once per test run (~40 s)."""
    from app.config import get_settings
    from app.nlp.embedding_service import EmbeddingService

    return EmbeddingService(get_settings().embedding_model)


FIXTURES = Path(__file__).resolve().parent / "fixtures" / "resumes"


@pytest.fixture(scope="session")
def skill_dictionary(seed_data, embedding_service):
    from app.nlp.skill_dictionary import SkillDictionary

    dictionary = SkillDictionary.from_seed(seed_data)
    dictionary.attach_embeddings(embedding_service)
    return dictionary


@pytest.fixture(scope="session")
def skill_extractor(skill_dictionary):
    from app.config import get_settings
    from app.main import load_spacy
    from app.nlp.skill_extractor import SkillExtractor

    return SkillExtractor(skill_dictionary, load_spacy(get_settings().spacy_model))


@pytest.fixture(scope="session")
def analyzer(skill_dictionary, skill_extractor, embedding_service):
    from app.services.resume_analyzer.service import ResumeAnalyzerService

    return ResumeAnalyzerService(skill_dictionary, skill_extractor, embedding_service)


@pytest.fixture(scope="session")
def gap_service(skill_dictionary, skill_extractor, embedding_service):
    from app.services.skill_gap_service import SkillGapService

    return SkillGapService(skill_dictionary, extractor=skill_extractor, embeddings=embedding_service)


@pytest.fixture(scope="session")
def seed_resources(seed_data):
    from app.services.learning_path.relevance_scorer import Resource

    return [
        Resource(r["resource_id"], r["title"], r.get("description", ""), r["url"], r["resource_type"],
                 r.get("source", ""), tuple(r.get("topics", [])), tuple(sorted(r["skills"])), r.get("estimated_hours"))
        for r in seed_data.resources
    ]


@pytest.fixture(scope="session")
def learning_service(skill_dictionary, embedding_service, seed_resources, gap_service):
    from app.services.learning_path.service import LearningPathService

    return LearningPathService(skill_dictionary, embedding_service, seed_resources, gap_service)


@pytest.fixture(scope="session")
def rec_service(embedding_service, gap_service):
    from app.services.recommendation_service import RecommendationService

    return RecommendationService(embedding_service, gap_service)


@pytest.fixture
def live_client(client, seeded, analyzer, gap_service, learning_service, rec_service):
    """TestClient with the seeded database and the real model-backed services plugged in."""
    app.state.resume_analyzer = analyzer
    app.state.skill_gap_service = gap_service
    app.state.learning_path_service = learning_service
    app.state.recommendation_service = rec_service
    yield client
    app.state.resume_analyzer = None
    app.state.skill_gap_service = None
    app.state.learning_path_service = None
    app.state.recommendation_service = None


@pytest.fixture
def profile_id(client) -> str:
    res = client.post("/api/profiles", json={}, headers=auth())
    assert res.status_code == 201, res.text
    return res.json()["profile_id"]


def pytest_sessionfinish(session, exitstatus):
    engine.dispose()
    shutil.rmtree(_TMP, ignore_errors=True)
