"""Phase F3a: resume data is stored correctly, item by item, and re-analysis replaces it without duplicates.

Skills merging (user-added -> both, removed / renamed not brought back, old resume skills replaced) is covered in
test_api_resume.py; this file covers education, experience, projects, the score history, confirmations, edits,
deleting the profile and keeping the data when a guest signs up.
"""

from app.models import AtsResult, Profile, ProfileEducation, ProfileExperience, ProfileProject, ProfileSkill, Resume
from tests.conftest import FIXTURES, auth

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _analyse_file(client, pid, name, headers=None):
    headers = headers or auth()
    ctype = DOCX_TYPE if name.endswith(".docx") else "application/pdf"
    res = client.post(f"/api/profiles/{pid}/resume", files={"file": (name, (FIXTURES / name).read_bytes(), ctype)},
                      headers=headers)
    assert res.status_code == 201, res.text
    res = client.post(f"/api/profiles/{pid}/resume/analysis", headers=headers)
    assert res.status_code == 200, res.text
    return res.json()


def _bundle(client, pid, headers=None):
    return client.get(f"/api/profiles/{pid}", headers=headers or auth()).json()


def _rows(db, model, pid):
    db.expire_all()
    return db.query(model).filter_by(profile_id=pid).all()


def test_education_experience_projects_are_stored_in_full(live_client, profile_id):
    _analyse_file(live_client, profile_id, "strong.pdf")
    b = _bundle(live_client, profile_id)

    edu = {e["institution"]: e for e in b["education"]}
    uni = edu["Northfield University"]
    assert (uni["degree"], uni["field"], uni["start_year"], uni["end_year"]) == ("BS", "Computer Science", 2021, 2025)
    assert (edu["Lakeside College"]["degree"], edu["Lakeside College"]["start_year"]) == ("Intermediate", 2019)

    intern = b["experience"][0]
    assert (intern["title"], intern["organization"], intern["type"]) == (
        "Software Engineering Intern", "Brightpath Labs", "internship")
    assert (intern["start_date"], intern["end_date"]) == ("Jun 2024", "Aug 2024")
    assert intern["description"].startswith("Built 6 REST API endpoints in FastAPI")
    assert intern["description"].count("\n") >= 2  # every bullet kept, one per line

    project = next(p for p in b["projects"] if p["title"].startswith("SkillMatch"))
    assert project["source"] == "resume" and project["link"] == "github.com/ayesha-example/skillmatch"
    assert project["skills"] == ["React", "TypeScript", "FastAPI", "PostgreSQL", "Docker", "Linux"]
    assert "200 daily users" in project["description"]


def test_present_means_no_end_date(live_client, profile_id):
    _analyse_file(live_client, profile_id, "strong.docx")
    [job] = _bundle(live_client, profile_id)["experience"]
    assert (job["organization"], job["start_date"], job["end_date"]) == ("Greenleaf Retail", "Jan 2025", None)


def test_reanalysis_replaces_entries_without_duplicates(live_client, db, profile_id):
    for _ in range(2):  # the same resume twice: same rows, not twice as many
        _analyse_file(live_client, profile_id, "strong.pdf")
    assert (len(_rows(db, ProfileEducation, profile_id)), len(_rows(db, ProfileExperience, profile_id)),
            len(_rows(db, ProfileProject, profile_id))) == (2, 2, 2)

    _analyse_file(live_client, profile_id, "strong.docx")  # another person's resume: only its entries remain
    b = _bundle(live_client, profile_id)
    assert [e["institution"] for e in b["education"]] == ["Riverside Institute of Technology"]
    assert [e["organization"] for e in b["experience"]] == ["Greenleaf Retail"]
    assert [p["title"] for p in b["projects"]] == ["Customer Churn Model"]

    _analyse_file(live_client, profile_id, "weak.pdf")  # no such sections: nothing left over from before
    b = _bundle(live_client, profile_id)
    assert b["education"] == b["experience"] == b["projects"] == []


def test_score_history_and_latest_result(live_client, db, profile_id):
    first = _analyse_file(live_client, profile_id, "strong.pdf")["ats_result"]
    second = _analyse_file(live_client, profile_id, "weak.pdf")["ats_result"]
    assert first["total_score"] > second["total_score"]

    latest = live_client.get(f"/api/profiles/{profile_id}/resume/analysis", headers=auth()).json()
    assert latest["ats_id"] == second["ats_id"] and latest["total_score"] == second["total_score"]

    resumes = _rows(db, Resume, profile_id)
    assert len(resumes) == 2  # a history of analyses, no files or text kept
    assert all(r.processing_status == "completed" and r.stored_path is None and r.extracted_text is None for r in resumes)
    assert db.query(AtsResult).filter(AtsResult.resume_id.in_([r.resume_id for r in resumes])).count() == 2


def test_confirmed_and_edited_skills_survive_reanalysis(live_client, db, profile_id):
    skills = _analyse_file(live_client, profile_id, "strong.pdf")["extracted_skills"]
    unsure = [s for s in skills if not s["confirmed_by_user"]]
    assert unsure, "strong.pdf should give at least one skill to review"
    confirmed_id = unsure[0]["profile_skill_id"]
    updated = []
    for s in skills:
        if s["profile_skill_id"] == confirmed_id:
            s = {**s, "confirmed_by_user": True}
        if s["skill_name"] == "Pandas":
            s = {**s, "skill_name": "pandas (Python)"}
        updated.append(s)
    assert live_client.put(f"/api/profiles/{profile_id}/skills", json={"skills": updated}, headers=auth()).status_code == 200

    after = {s["profile_skill_id"]: s for s in _analyse_file(live_client, profile_id, "strong.pdf")["extracted_skills"]}
    assert after[confirmed_id]["confirmed_by_user"] is True  # not asked again

    db.expire_all()
    edited = db.query(ProfileSkill).filter_by(profile_id=profile_id, skill_name="pandas (Python)").one()
    assert edited.user_edited and edited.original_name == "Pandas" and not edited.removed_by_user
    names = [s["skill_name"] for s in after.values()]
    assert "Pandas" not in names and len(names) == len({n.lower() for n in names})


def test_deleting_the_profile_removes_all_resume_data(live_client, db, profile_id):
    _analyse_file(live_client, profile_id, "strong.pdf")
    resume_ids = [r.resume_id for r in _rows(db, Resume, profile_id)]
    assert live_client.delete(f"/api/profiles/{profile_id}", headers=auth()).status_code == 200
    db.expire_all()
    for model in (Resume, ProfileEducation, ProfileExperience, ProfileProject, ProfileSkill):
        assert db.query(model).filter_by(profile_id=profile_id).count() == 0, model.__name__
    assert db.query(AtsResult).filter(AtsResult.resume_id.in_(resume_ids)).count() == 0
    assert db.get(Profile, profile_id) is None


def test_guest_signing_up_keeps_resume_data(live_client):
    guest = live_client.post("/api/auth/guest", json={"remember_me": True}).json()
    headers = {"Authorization": f"Bearer {guest['token']}"}
    pid = guest["profile_id"]
    before = _analyse_file(live_client, pid, "strong.pdf", headers)

    res = live_client.post("/api/auth/upgrade", headers=headers, json={
        "name": "Test Student", "email": "f3a.storage@example.com", "password": "secret123", "remember_me": True})
    assert res.status_code == 200, res.text
    member = {"Authorization": f"Bearer {res.json()['token']}"}
    assert res.json()["profile_id"] == pid

    b = _bundle(live_client, pid, member)
    assert len(b["skills"]) == len(before["extracted_skills"])
    assert len(b["education"]) == 2 and len(b["experience"]) == 2 and len(b["projects"]) == 2
    latest = live_client.get(f"/api/profiles/{pid}/resume/analysis", headers=member).json()
    assert latest["ats_id"] == before["ats_result"]["ats_id"]
