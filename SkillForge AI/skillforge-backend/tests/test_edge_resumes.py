"""Phase E7: the edge-case resumes (tests/fixtures/edge_resumes/, made by scripts/make_edge_resumes.py) against
the expected results in expected.json, which were written before the analyzer was first run on them."""

import json
import time
from pathlib import Path

import pytest

from tests.conftest import auth

FOLDER = Path(__file__).resolve().parent / "fixtures" / "edge_resumes"
CASES = json.loads((FOLDER / "expected.json").read_text(encoding="utf-8"))
TYPES = {".pdf": "application/pdf", ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


@pytest.mark.parametrize("case", CASES, ids=[c["file"] for c in CASES])
def test_edge_resume(case, live_client, profile_id):
    path = FOLDER / case["file"]
    up = live_client.post(f"/api/profiles/{profile_id}/resume", files={"file": (path.name, path.read_bytes(), TYPES[path.suffix])},
                          headers=auth())
    assert up.status_code == 201, up.text
    started = time.perf_counter()
    res = live_client.post(f"/api/profiles/{profile_id}/resume/analysis", headers=auth())
    seconds = time.perf_counter() - started
    assert res.status_code == case["status"], res.text
    if res.status_code != 200:
        assert "Skills page" in res.json()["detail"]  # tells the user how to go on
        return
    names = {s["skill_name"] for s in res.json()["extracted_skills"]}
    assert set(case["must_have"]) <= names, names
    assert not set(case["must_not_have"]) & names, names
    if "found_or_flagged" in case:
        assert names <= set(case["must_have"]) | set(case["found_or_flagged"]), names
    if "max_skills" in case:
        assert len(names) <= case["max_skills"], names
    if "max_seconds" in case:
        assert seconds < case["max_seconds"]
