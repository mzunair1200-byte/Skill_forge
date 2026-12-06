"""Phase 4: Skill Gap Analyzer — Algorithm 5.2 / Table 5.17 cases and the API (UC-05, FR-22..31, NFR-P04)."""

import time

import pytest

from app.config import SCORING
from app.models import RoleSkill, SkillGapItem, SkillGapReport
from app.services.skill_gap_service import UserSkill, classify, priority_band
from tests.conftest import FIXTURES, TOKEN_B, auth


def _role(*skills):
    """RoleSkill rows: ("sk_x", "required"[, posting_frequency])."""
    return [RoleSkill(role_id="role_t", skill_id=s[0], importance_level=s[1],
                      posting_frequency=s[2] if len(s) > 2 else None) for s in skills]


def _user(*ids):
    return [UserSkill(i, i.removeprefix("sk_").title()) for i in ids]


def _by_id(items):
    return {i.skill_id: i for i in items}


# ---------- Table 5.17 ----------

def test_exact_match_is_matched(skill_dictionary):
    [item] = classify(_role(("sk_python", "required")), _user("sk_python"), skill_dictionary)
    assert (item.status, item.similarity, item.matched_with_skill) == ("matched", 1.0, "Python")
    assert item.priority_score == 0 and item.priority == "low"


def test_similar_skill_is_partial_with_severity_one_minus_sim(skill_dictionary):
    [item] = classify(_role(("sk_postgresql", "required")), _user("sk_mysql"), skill_dictionary)
    assert item.status == "partial"
    assert item.matched_with_skill == "Mysql"
    assert SCORING.T_PARTIAL <= item.similarity < 1.0
    assert item.priority_score == pytest.approx(1.0 * (1 - item.similarity), abs=1e-3)


def test_unrelated_skill_is_missing(skill_dictionary):
    [item] = classify(_role(("sk_pytorch", "preferred")), _user("sk_html", "sk_excel"), skill_dictionary)
    assert item.status == "missing"
    assert item.matched_with_skill is None
    assert item.priority_score == pytest.approx(SCORING.IMPORTANCE_SCALE["preferred"])


def test_known_close_pairs_are_partial_and_unrelated_pairs_are_missing(skill_dictionary):
    close = [("sk_pytorch", "sk_tensorflow"), ("sk_kubernetes", "sk_docker"), ("sk_aws", "sk_azure"),
             ("sk_tableau", "sk_power_bi"), ("sk_ci_cd", "sk_github_actions")]
    unrelated = [("sk_fastapi", "sk_python"), ("sk_react", "sk_statistics"), ("sk_deep_learning", "sk_sql"),
                 ("sk_pandas", "sk_python")]
    for role_skill, user_skill in close:
        [item] = classify(_role((role_skill, "required")), _user(user_skill), skill_dictionary)
        assert item.status == "partial", (role_skill, user_skill, item.similarity)
    for role_skill, user_skill in unrelated:
        [item] = classify(_role((role_skill, "required")), _user(user_skill), skill_dictionary)
        assert item.status == "missing", (role_skill, user_skill, item.similarity)


def test_priority_ordering(skill_dictionary):
    items = classify(
        _role(("sk_python", "required"), ("sk_terraform", "bonus"), ("sk_kubernetes", "required"),
              ("sk_figma", "preferred"), ("sk_postgresql", "required")),
        _user("sk_python", "sk_mysql"),
        skill_dictionary,
    )
    order = [i.skill_id for i in items]
    # missing required (1.0) > missing preferred (0.6) > partial required (1 - sim) > missing bonus (0.3) > matched
    assert order[0] == "sk_kubernetes"
    assert order[1] == "sk_figma"
    assert order[-1] == "sk_python"
    scores = [i.priority_score for i in items if i.status != "matched"]
    assert scores == sorted(scores, reverse=True)
    assert _by_id(items)["sk_kubernetes"].priority == "high"
    assert _by_id(items)["sk_terraform"].priority == "medium"  # 0.3 is the medium cut-off


def test_profile_without_skills_has_everything_missing(skill_dictionary):
    items = classify(_role(("sk_python", "required"), ("sk_sql", "preferred")), [], skill_dictionary)
    assert {i.status for i in items} == {"missing"}


def test_importance_uses_posting_frequency_only_when_present(skill_dictionary):
    without, with_freq = classify(
        _role(("sk_docker", "required"), ("sk_git", "required", 0.2)), [], skill_dictionary
    )
    assert without.priority_score == pytest.approx(1.0)  # Importance = I_role
    expected = SCORING.ALPHA * 1.0 + (1 - SCORING.ALPHA) * 0.2
    assert with_freq.priority_score == pytest.approx(expected)


def test_priority_bands():
    assert priority_band(0.61, SCORING) == "high"
    assert priority_band(0.6, SCORING) == "medium"  # a missing "nice to have" skill (0.6 x 1) is not high
    assert priority_band(0.59, SCORING) == "medium"
    assert priority_band(0.3, SCORING) == "medium"
    assert priority_band(0.29, SCORING) == "low"


# ---------- API ----------

def _gap(client, pid, role_id="role_fullstack_ai", token=None):
    return client.post(f"/api/profiles/{pid}/skill-gap", json={"role_id": role_id}, headers=auth(token) if token else auth())


def test_strong_resume_against_fullstack_role(live_client, db, profile_id):
    pdf = (FIXTURES / "strong.pdf").read_bytes()
    live_client.post(f"/api/profiles/{profile_id}/resume", files={"file": ("strong.pdf", pdf, "application/pdf")}, headers=auth())
    assert live_client.post(f"/api/profiles/{profile_id}/resume/analysis", headers=auth()).status_code == 200

    started = time.perf_counter()
    res = _gap(live_client, profile_id)
    assert time.perf_counter() - started < 10  # NFR-P04
    assert res.status_code == 200, res.text
    report = res.json()

    assert report["role_id"] == "role_fullstack_ai"
    assert report["role_title"] == "Full-Stack AI Engineer"
    assert report["market_data_used"] is False and report["market_insights"] == []
    statuses = {i["status"] for i in report["items"]}
    assert statuses == {"matched", "partial", "missing"}  # plan check: a mix of all three

    s = report["summary"]
    assert s["total_required"] == len(report["items"]) == 15
    assert s["matched_count"] + s["partial_count"] + s["missing_count"] == 15
    assert s["match_percentage"] == round((s["matched_count"] + 0.5 * s["partial_count"]) / 15 * 100, 1)

    items = report["items"]
    first_matched = next(n for n, i in enumerate(items) if i["status"] == "matched")
    assert all(i["status"] == "matched" for i in items[first_matched:])  # gaps first
    assert all("posting_frequency" not in i for i in items)  # no market data: field left out, not null
    python = next(i for i in items if i["skill_name"] == "Python")
    assert python["status"] == "matched" and python["similarity"] == 1.0

    saved = db.get(SkillGapReport, report["report_id"])
    assert saved is not None and len(saved.items) == 15
    assert db.query(SkillGapItem).filter_by(report_id=report["report_id"]).count() == 15


def test_flagged_skills_are_not_used_until_confirmed(live_client, profile_id):
    skills = [{"skill_name": "Kubernetes", "confirmed_by_user": False, "flagged_reason": "Not sure"}]
    live_client.put(f"/api/profiles/{profile_id}/skills", json={"skills": skills}, headers=auth())
    item = next(i for i in _gap(live_client, profile_id, "role_cloud_devops").json()["items"] if i["skill_name"] == "Kubernetes")
    assert item["status"] != "matched"

    skills[0].update(confirmed_by_user=True, flagged_reason=None)
    live_client.put(f"/api/profiles/{profile_id}/skills", json={"skills": skills}, headers=auth())
    item = next(i for i in _gap(live_client, profile_id, "role_cloud_devops").json()["items"] if i["skill_name"] == "Kubernetes")
    assert item["status"] == "matched"


def test_empty_profile_report(live_client, profile_id):
    report = _gap(live_client, profile_id, "role_data_scientist").json()
    assert report["summary"]["matched_count"] == 0 and report["summary"]["match_percentage"] == 0.0
    assert {i["status"] for i in report["items"]} == {"missing"}


def test_unknown_role_and_ownership(live_client, profile_id):
    res = _gap(live_client, profile_id, "role_astronaut")
    assert res.status_code == 404 and "Career not found" in res.json()["detail"]
    assert _gap(live_client, profile_id, token=TOKEN_B).status_code == 404
    assert live_client.post(f"/api/profiles/{profile_id}/skill-gap", json={}, headers=auth()).status_code == 400


def test_skill_gap_needs_models(client, seeded, profile_id):
    res = _gap(client, profile_id)
    assert res.status_code == 503 and "starting up" in res.json()["detail"]


# ---------- Phase E3: pasted job posts ----------

JOB_POST = """Backend Developer (Python)

About us:
We build delivery software for shops in Lahore.

Requirements:
- 2+ years of experience with Python and Django
- Strong SQL and PostgreSQL skills
- Experience with REST APIs and Git

Nice to have:
- Docker
- Some AWS experience

Experience with Redis is a plus.
"""


def test_split_job_post_groups_required_and_preferred():
    from app.services.skill_gap_service import split_job_post

    parts = split_job_post(JOB_POST)
    assert "Django" in parts[("required", "skills")] and "Docker" in parts[("preferred", "skills")]
    assert "Redis is a plus" in parts[("preferred", "skills")]  # a line that says so itself
    assert "delivery software" in parts[("required", "other")]


def test_job_post_skills_are_required_or_preferred(gap_service):
    levels = {rs.skill_id: rs.importance_level for rs in gap_service.job_post_skills(JOB_POST)}
    assert {levels[s] for s in ("sk_python", "sk_django", "sk_sql", "sk_postgresql", "sk_rest_api", "sk_git")} == {"required"}
    assert levels["sk_docker"] == "preferred" and levels["sk_aws"] == "preferred" and levels["sk_redis"] == "preferred"


def test_gap_against_pasted_job_post(live_client, profile_id):
    live_client.put(f"/api/profiles/{profile_id}/skills",
                    json={"skills": [{"skill_name": "Python"}, {"skill_name": "MySQL"}]}, headers=auth())
    res = live_client.post(f"/api/profiles/{profile_id}/skill-gap",
                           json={"job_description": JOB_POST, "job_title": "Backend Developer at Shopline"}, headers=auth())
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["source"] == "job_description" and "role_id" not in body
    assert body["role_title"] == body["job_title"] == "Backend Developer at Shopline"
    assert body["market_data_used"] is False and body["market_insights"] == []
    items = {i["skill_name"]: i for i in body["items"]}
    assert items["Python"]["status"] == "matched"
    assert items["PostgreSQL"]["status"] == "partial"  # close to MySQL
    assert items["Docker"]["importance"] == "preferred" and items["Django"]["importance"] == "required"
    assert all("posting_frequency" not in i for i in body["items"])

    # without a title the page still has something to show; the learning path still works for careers
    untitled = live_client.post(f"/api/profiles/{profile_id}/skill-gap", json={"job_description": JOB_POST}, headers=auth())
    assert untitled.json()["role_title"] == "Pasted job post"
    assert live_client.post(f"/api/profiles/{profile_id}/learning-path", json={"role_id": "role_data_scientist"},
                            headers=auth()).status_code == 200


@pytest.mark.parametrize("payload, message", [
    ({}, "Choose a career, a job post, or paste a job post (one of them)."),
    ({"role_id": "role_ml_engineer", "job_description": JOB_POST}, "Choose a career, a job post, or paste a job post (one of them)."),
    ({"job_description": "   Python dev   "}, "Paste the whole job post (at least 20 characters)."),
])
def test_job_post_request_checks(live_client, profile_id, payload, message):
    res = live_client.post(f"/api/profiles/{profile_id}/skill-gap", json=payload, headers=auth())
    assert res.status_code == 400 and res.json()["detail"] == message


def test_job_post_with_too_few_known_skills(live_client, profile_id):
    res = live_client.post(f"/api/profiles/{profile_id}/skill-gap",
                           json={"job_description": "We need a friendly person for our front desk who loves Python."},
                           headers=auth())
    assert res.status_code == 400
    assert res.json()["detail"].startswith("We found only 1 skill we know in this job post.")