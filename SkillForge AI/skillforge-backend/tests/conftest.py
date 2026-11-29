"""Test setup: a throw-away SQLite file and upload folder, fresh tables per test, fake session tokens.

Environment variables are set before `app` is imported so the app's engine points at the test DB.
"""

import os
import shutil
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="skillforge_test_"))
os.environ["DATABASE_URL"] = f"sqlite:///{(_TMP / 'test.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(_TMP / "uploads")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402  (also registers every model via app.security -> app.models)

TOKEN_A = "sf_sess_test-aaaaaaaa-1111"
TOKEN_B = "sf_sess_test-bbbbbbbb-2222"


def auth(token: str = TOKEN_A) -> dict[str, str]:
    return {"X-Session-Token": token, "Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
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


@pytest.fixture
def profile_id(client) -> str:
    res = client.post("/api/profiles", json={}, headers=auth())
    assert res.status_code == 201, res.text
    return res.json()["profile_id"]


def pytest_sessionfinish(session, exitstatus):
    engine.dispose()
    shutil.rmtree(_TMP, ignore_errors=True)
