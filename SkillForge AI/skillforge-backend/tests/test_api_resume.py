"""Phase 3 API tests: upload + analysis end to end (UC-02, UC-03, FR-09..21, NFR-S04/S09, NFR-P03)."""

import time
from pathlib import Path

from app.config import get_settings
from app.models import ProfileSkill, Resume
from tests.conftest import FIXTURES, TOKEN_B, auth

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _upload(client, pid, name, data=None, token=None):
    data = data if data is not None else (FIXTURES / name).read_bytes()
    ctype = DOCX_TYPE if name.endswith(".docx") else "application/pdf"
    return client.post(f"/api/profiles/{pid}/resume", files={"file": (name, data, ctype)}, headers=auth(token) if token else auth())


def _analyse(client, pid, token=None):
    return client.post(f"/api/profiles/{pid}/resume/analysis", headers=auth(token) if token else auth())


def _upload_dir(pid: str) -> Path:
    return Path(get_settings().upload_dir) / pid


def test_strong_pdf_end_to_end(live_client, db, profile_id):
    client = live_client
    assert client.get(f"/api/profiles/{profile_id}/resume/analysis", headers=auth()).status_code == 404

    res = _upload(client, profile_id, "strong.pdf")
    assert res.status_code == 201, res.text
    assert res.json()["file_name"] == "strong.pdf"
    assert any(_upload_dir(profile_id).iterdir())  # stored until analysed

    started = time.perf_counter()
    res = _analyse(client, profile_id)
    elapsed = time.perf_counter() - started
    assert res.status_code == 200, res.text
    assert elapsed < 30  # NFR-P03
    body = res.json()

    ats = body["ats_result"]
    assert 0 <= ats["total_score"] <= 100 and ats["total_score"] >= 80
    assert set(ats["criteria_scores"]) == {
        "section_availability", "contact_information", "structure_formatting", "readability", "skills_experience"
    }
    assert ats["config_version"] == "v1" and ats["created_at"].endswith("Z")

    skills = body["extracted_skills"]
    names = {s["skill_name"] for s in skills}
    assert len(skills) >= 8
    assert {"Python", "FastAPI", "React", "PostgreSQL", "Docker"} <= names
    deep = next(s for s in skills if s["skill_name"] == "Deep Learning")  # from "Neural nets"
    assert deep["source"] == "resume" and 0.8 <= deep["confidence"] < 1.0
    assert all(s["profile_id"] == profile_id for s in skills)

    # NFR-S04 / NFR-S09: no file and no raw text kept
    assert not any(_upload_dir(profile_id).iterdir())
    resume = db.query(Resume).filter_by(profile_id=profile_id).one()
    assert resume.processing_status == "completed"
    assert resume.stored_path is None and resume.extracted_text is None

    # saved result can be read back
    again = client.get(f"/api/profiles/{profile_id}/resume/analysis", headers=auth()).json()
    assert again["ats_id"] == ats["ats_id"]

    # education / experience / projects are on the profile
    bundle = client.get(f"/api/profiles/{profile_id}", headers=auth()).json()
    assert {e["institution"] for e in bundle["education"]} == {"Northfield University", "Lakeside College"}
    assert [e["title"] for e in bundle["experience"]] == ["Software Engineering Intern", "Teaching Assistant"]
    assert bundle["experience"][0]["type"] == "internship"
    skillmatch = next(p for p in bundle["projects"] if p["title"].startswith("SkillMatch"))
    assert skillmatch["link"] == "github.com/ayesha-example/skillmatch"
    assert "FastAPI" in skillmatch["skills"]


def test_analysis_returns_real_stages(live_client, profile_id):
    """Phase E1: the stages list holds the real steps, and its numbers agree with the result."""
    _upload(live_client, profile_id, "strong.pdf")
    body = _analyse(live_client, profile_id).json()
    stages = body["stages"]
    assert [s["key"] for s in stages] == ["read", "sections", "extract", "match", "score", "save"]
    assert all(s["label"] and s["detail"] and s["ms"] >= 0 for s in stages)
    by_key = {s["key"]: s["detail"] for s in stages}

    assert by_key["read"].startswith("2 pages, ")  # strong.pdf has two pages
    assert by_key["score"] == f"Score {body['ats_result']['total_score']} out of 100"
    skills = body["extracted_skills"]  # a fresh profile: every skill comes from this resume
    confirmed = sum(s["confirmed_by_user"] for s in skills)
    flagged = len(skills) - confirmed
    assert by_key["match"].startswith(f"{confirmed} skills matched")
    assert (f"{flagged} need" in by_key["match"] or f"{flagged} needs" in by_key["match"]) if flagged else "review" not in by_key["match"]
    bundle = live_client.get(f"/api/profiles/{profile_id}", headers=auth()).json()
    assert by_key["save"].startswith(f"{len(bundle['education'])} education entr")
    assert f"{len(bundle['projects'])} project" in by_key["save"]


def _docx(paragraphs: list[str]) -> bytes:
    import io

    from docx import Document

    document = Document()
    for p in paragraphs:
        document.add_paragraph(p)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_negated_skills_are_not_added(live_client, profile_id):
    """Phase E1: skills the resume says are unknown or only planned don't reach the profile."""
    data = _docx([
        "Sara Example", "sara@example.com | +92 300 0000000",
        "Summary",
        "Final-year computer science student who builds web apps with Python and React. "
        "No experience with Java yet, and I am planning to learn Kubernetes after graduation.",
        "Experience",
        "Web Developer Intern, Example Labs, 2024 to 2025. Built a booking site with React and FastAPI, "
        "wrote SQL reports for the sales team and set up automated tests for the main pages.",
        "Skills",
        "Python, React, FastAPI, SQL",
        "Currently learning: Docker, Rust",
    ])
    assert _upload(live_client, profile_id, "negations.docx", data).status_code == 201
    body = _analyse(live_client, profile_id).json()
    names = {s["skill_name"] for s in body["extracted_skills"]}
    assert {"Python", "React", "FastAPI", "SQL"} <= names
    assert not names & {"Java", "Kubernetes", "Docker", "Rust"}
    extract = next(s for s in body["stages"] if s["key"] == "extract")
    assert "left out (not known yet)" in extract["detail"]


def test_docx_resume(live_client, profile_id):
    assert _upload(live_client, profile_id, "strong.docx").status_code == 201
    res = _analyse(live_client, profile_id)
    assert res.status_code == 200, res.text
    names = {s["skill_name"] for s in res.json()["extracted_skills"]}
    assert {"Python", "Tableau", "SQL", "R"} <= names


def test_scanned_pdf_is_rejected_at_analysis(live_client, db, profile_id):
    assert _upload(live_client, profile_id, "scanned.pdf").status_code == 201  # rule 4 is checked at analysis
    res = _analyse(live_client, profile_id)
    assert res.status_code == 422
    assert "Skills page" in res.json()["detail"]
    assert not any(_upload_dir(profile_id).iterdir())
    assert db.query(Resume).filter_by(profile_id=profile_id).one().processing_status == "failed"


def test_upload_rejections(live_client, profile_id):
    assert _upload(live_client, profile_id, "not_really.pdf").status_code == 415
    assert _upload(live_client, profile_id, "notes.txt", b"plain text").status_code == 415
    big = b"%PDF-1.4\n" + b"0" * (get_settings().max_upload_mb * 1024 * 1024)
    res = _upload(live_client, profile_id, "big.pdf", big)
    assert res.status_code == 413
    assert isinstance(res.json()["detail"], str)


def test_analysis_without_upload_is_404(live_client, profile_id):
    res = _analyse(live_client, profile_id)
    assert res.status_code == 404
    assert res.json()["detail"] == "Please upload your resume first."


def test_resume_routes_check_ownership(live_client, profile_id):
    assert _upload(live_client, profile_id, "strong.pdf", token=TOKEN_B).status_code == 404
    assert _analyse(live_client, profile_id, token=TOKEN_B).status_code == 404
    assert live_client.get(f"/api/profiles/{profile_id}/resume/analysis", headers=auth(TOKEN_B)).status_code == 404


def test_merge_respects_user_choices(live_client, db, profile_id):
    """User-added skill becomes 'both'; a removed skill and a renamed resume term are not brought back."""
    client = live_client
    client.put(f"/api/profiles/{profile_id}/skills", json={"skills": [{"skill_name": "Python"}]}, headers=auth())

    _upload(client, profile_id, "strong.pdf")
    skills = _analyse(client, profile_id).json()["extracted_skills"]
    python = next(s for s in skills if s["skill_name"] == "Python")
    assert python["source"] == "both"

    # user removes Docker and renames "Java" to "Kotlin"
    kept = []
    for s in skills:
        if s["skill_name"] == "Docker":
            continue
        if s["skill_name"] == "Java":
            s = {**s, "skill_name": "Kotlin"}
        kept.append(s)
    client.put(f"/api/profiles/{profile_id}/skills", json={"skills": kept}, headers=auth())

    _upload(client, profile_id, "strong.pdf")
    names = [s["skill_name"] for s in _analyse(client, profile_id).json()["extracted_skills"]]
    assert "Docker" not in names
    assert "Java" not in names and "Kotlin" in names
    assert len(names) == len(set(n.lower() for n in names))  # no duplicates
    assert db.query(ProfileSkill).filter_by(profile_id=profile_id, skill_name="Docker").one().removed_by_user


def test_new_resume_replaces_old_resume_skills(live_client, profile_id):
    """Phase E7: skills that came only from the previous resume go; skills the user added stay."""
    client = live_client
    _upload(client, profile_id, "strong.pdf")
    skills = _analyse(client, profile_id).json()["extracted_skills"]
    assert {"Docker", "FastAPI", "Python"} <= {s["skill_name"] for s in skills}
    client.put(f"/api/profiles/{profile_id}/skills", json={"skills": skills + [{"skill_name": "Kotlin"}]}, headers=auth())

    _upload(client, profile_id, "weak.pdf")  # mentions python, html, team player only
    after = {s["skill_name"]: s for s in _analyse(client, profile_id).json()["extracted_skills"]}
    assert "Docker" not in after and "FastAPI" not in after  # only in the old resume
    assert "Kotlin" in after and after["Kotlin"]["source"] == "user"  # the user's own skill stays
    assert "Python" in after and "HTML" in after


def test_new_upload_replaces_unanalysed_one(live_client, db, profile_id):
    _upload(live_client, profile_id, "weak.pdf")
    _upload(live_client, profile_id, "strong.pdf")
    rows = db.query(Resume).filter_by(profile_id=profile_id).all()
    assert len(rows) == 1 and rows[0].file_name == "strong.pdf"
    assert len(list(_upload_dir(profile_id).iterdir())) == 1


def test_analysis_needs_models(client, seeded, profile_id):
    """Without the analyzer loaded (server still starting) the API answers 503 with a plain message."""
    res = client.post(
        f"/api/profiles/{profile_id}/resume",
        files={"file": ("strong.pdf", (FIXTURES / "strong.pdf").read_bytes(), "application/pdf")},
        headers=auth(),
    )
    assert res.status_code == 503
    assert "starting up" in res.json()["detail"]
