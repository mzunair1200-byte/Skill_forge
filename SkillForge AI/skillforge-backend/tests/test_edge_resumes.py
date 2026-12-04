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
    skills = res.json()["extracted_skills"]
    names = {s["skill_name"] for s in skills}
    assert set(case["must_have"]) <= names, names
    assert not set(case["must_not_have"]) & names, names
    # 2026-12-04: skills suggested from a phrase ("Wrote clear documentation" -> Technical Writing, for review) are
    # tested in test_resume_limits.py; the typo and count checks judge only skills found by name.
    by_name = {s["skill_name"] for s in skills if not (s.get("flagged_reason") or "").startswith("Your resume mentions")}
    if "found_or_flagged" in case:
        assert by_name <= set(case["must_have"]) | set(case["found_or_flagged"]), by_name
    if "max_skills" in case:
        assert len(by_name) <= case["max_skills"], by_name
    if "max_seconds" in case:
        assert seconds < case["max_seconds"]
