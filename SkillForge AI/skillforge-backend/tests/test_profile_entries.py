"""Phase F4a: the user adds, edits and removes education, experience and projects (FR-03/04), and a new resume
neither deletes nor duplicates them; the resume fills an empty education background."""

import pytest

from tests.conftest import FIXTURES, TOKEN_B, auth


def _analyse(client, pid, name="strong.pdf"):
    data = (FIXTURES / name).read_bytes()
    assert client.post(f"/api/profiles/{pid}/resume", files={"file": (name, data, "application/pdf")},
                       headers=auth()).status_code == 201
    res = client.post(f"/api/profiles/{pid}/resume/analysis", headers=auth())
    assert res.status_code == 200, res.text


def _bundle(client, pid):
    return client.get(f"/api/profiles/{pid}", headers=auth()).json()


def test_add_edit_remove_each_kind(client, profile_id):
    base = f"/api/profiles/{profile_id}"
    edu = client.post(f"{base}/education", json={"institution": " COMSATS University ", "degree": "BS",
                                                 "field": "Software Engineering", "start_year": 2022}, headers=auth())
    assert edu.status_code == 201, edu.text
    edu = edu.json()
    assert (edu["institution"], edu["end_year"], edu["source"]) == ("COMSATS University", None, "user")

    exp = client.post(f"{base}/experience", json={"title": "Web Developer Intern", "organization": "Margalla Labs",
                                                  "type": "internship", "start_date": "Jun 2025", "end_date": "",
                                                  "description": "Built pages in React."}, headers=auth()).json()
    assert exp["end_date"] is None and exp["source"] == "user"

    proj = client.post(f"{base}/projects", json={"title": "SkillForge AI", "link": "", "skills": ["React", "FastAPI"]},
                       headers=auth()).json()
    assert proj["link"] is None and proj["skills"] == ["React", "FastAPI"]

    changed = client.put(f"{base}/experience/{exp['experience_id']}", json={**exp, "end_date": "Aug 2025"}, headers=auth())
    assert changed.status_code == 200 and changed.json()["end_date"] == "Aug 2025"

    b = _bundle(client, profile_id)
    assert [len(b["education"]), len(b["experience"]), len(b["projects"])] == [1, 1, 1]

    for kind, key in (("education", "education_id"), ("experience", "experience_id"), ("projects", "project_id")):
        entry = {"education": edu, "experience": exp, "projects": proj}[kind]
        assert client.delete(f"{base}/{kind}/{entry[key]}", headers=auth()).status_code == 200
        assert client.delete(f"{base}/{kind}/{entry[key]}", headers=auth()).status_code == 404
    b = _bundle(client, profile_id)
    assert b["education"] == b["experience"] == b["projects"] == []


@pytest.mark.parametrize("kind, body, message", [
    ("education", {"institution": "  "}, "institution"),
    ("education", {"institution": "X", "start_year": 2024, "end_year": 2020}, "The end year can't be before the start year."),
    ("education", {"institution": "X", "start_year": 1800}, "start_year"),
    ("experience", {"title": ""}, "title"),
    ("experience", {"title": "Intern", "type": "volunteer"}, "type"),
    ("projects", {"title": "P", "skills": ["x"] * 31}, "skills"),
])
def test_entries_are_checked(client, profile_id, kind, body, message):
    res = client.post(f"/api/profiles/{profile_id}/{kind}", json=body, headers=auth())
    assert res.status_code == 400 and message in res.json()["detail"], res.text


def test_entries_belong_to_their_owner(client, profile_id):
    base = f"/api/profiles/{profile_id}"
    edu = client.post(f"{base}/education", json={"institution": "Mine"}, headers=auth()).json()
    assert client.post(f"{base}/education", json={"institution": "X"}, headers=auth(TOKEN_B)).status_code == 404
    assert client.put(f"{base}/education/{edu['education_id']}", json={"institution": "Y"},
                      headers=auth(TOKEN_B)).status_code == 404
    assert client.delete(f"{base}/education/{edu['education_id']}", headers=auth(TOKEN_B)).status_code == 404
    assert client.post(f"{base}/projects", json={"title": "P"}).status_code == 401


def test_new_resume_keeps_user_entries_and_corrections(live_client, profile_id):
    base = f"/api/profiles/{profile_id}"
    _analyse(live_client, profile_id)
    b = _bundle(live_client, profile_id)
    assert {e["source"] for e in b["education"] + b["experience"] + b["projects"]} == {"resume"}

    # the user corrects a resume entry and adds one of their own
    intern = next(e for e in b["experience"] if e["organization"] == "Brightpath Labs")
    fixed = live_client.put(f"{base}/experience/{intern['experience_id']}",
                            json={**intern, "title": "Backend Engineering Intern"}, headers=auth()).json()
    assert fixed["source"] == "user"
    live_client.post(f"{base}/projects", json={"title": "Final Year Project: SkillForge"}, headers=auth())
    # ...and adds a school the resume also lists (same institution + degree)
    live_client.post(f"{base}/education", json={"institution": "Northfield University", "degree": "BS",
                                                 "field": "Computer Science (Hons)"}, headers=auth())

    _analyse(live_client, profile_id)  # the same resume again
    b = _bundle(live_client, profile_id)
    titles = [e["title"] for e in b["experience"]]
    assert "Backend Engineering Intern" in titles  # the correction survives
    assert "Final Year Project: SkillForge" in [p["title"] for p in b["projects"]]
    northfield = [e for e in b["education"] if e["institution"] == "Northfield University"]
    assert len(northfield) == 1 and northfield[0]["source"] == "user"  # not added twice

    _analyse(live_client, profile_id, "weak.pdf")  # a resume without these sections: the user's entries stay
    b = _bundle(live_client, profile_id)
    assert {e["source"] for e in b["education"] + b["experience"] + b["projects"]} == {"user"}
    assert len(b["experience"]) == 1 and len(b["projects"]) == 1 and len(b["education"]) == 1


def test_resume_fills_an_empty_education_background(live_client, profile_id):
    _analyse(live_client, profile_id)
    assert _bundle(live_client, profile_id)["profile"]["academic_background"] == "BS Computer Science, Northfield University"

    # what the user writes is never overwritten
    live_client.put(f"/api/profiles/{profile_id}", json={"academic_background": "BSCS, final year"}, headers=auth())
    _analyse(live_client, profile_id)
    assert _bundle(live_client, profile_id)["profile"]["academic_background"] == "BSCS, final year"
