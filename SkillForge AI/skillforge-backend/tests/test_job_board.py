"""Phase F2: the job board on the Skill gaps page (list, filters, "you have" counts) and a gap report per post."""

from datetime import date

import pytest

from app.models import DataSource, JobPosting
from app.services.market.job_board import experience_needed
from tests.conftest import TOKEN_B, auth

ANALYST_POST = """Lakeview Retail is hiring a Junior Data Analyst.

Requirements:
- Strong SQL
- Excel for reporting
- Dashboards in Power BI

Nice to have:
- Python
- Statistics
"""


@pytest.fixture
def board(db, seeded):
    """Five stored posts: two data analyst (Karachi, Lahore), one backend (Remote), one unmapped with no skills and
    one with only two skills (both left off the board)."""
    db.add(DataSource(source_id="src_test", name="Test posts", type="synthetic", record_count=5))
    rows = [
        ("jp_1", "Junior Data Analyst", "Lakeview Retail", "Karachi", date(2026, 11, 1), "role_data_analyst",
         ["sk_sql", "sk_excel", "sk_power_bi", "sk_python", "sk_statistics"], ANALYST_POST),
        ("jp_2", "Senior Data Analyst", "Copperleaf Bank", "Lahore", date(2026, 10, 1), "role_data_analyst",
         ["sk_sql", "sk_tableau", "sk_statistics"], "Requirements:\n- 4+ years of SQL\n- Tableau"),
        ("jp_3", "Backend Developer", "Northwind Labs", "Remote", date(2026, 11, 20), "role_backend_engineer",
         ["sk_python", "sk_sql", "sk_docker", "sk_postgresql"], "Requirements:\n- 2+ years of Python\n- SQL"),
        ("jp_4", "Office Assistant", "Bluegate", "Karachi", date(2026, 9, 1), None, [], "Answer phones."),
        ("jp_5", "Data Entry Clerk", "Bluegate", "Karachi", date(2026, 11, 30), None, ["sk_excel", "sk_sql"],
         "Requirements:\n- Excel\n- SQL"),
    ]
    for pid, title, company, city, day, role, skills, text in rows:
        db.add(JobPosting(posting_id=pid, source_id="src_test", external_id=pid, title=title, company=company,
                          location=city, posted_at=day, role_id=role, description=text, skill_ids=skills))
    db.commit()


def _skills(client, pid, *names):
    res = client.put(f"/api/profiles/{pid}/skills", json={"skills": [{"skill_name": n} for n in names]}, headers=auth())
    assert res.status_code == 200, res.text


def _list(client, pid, **params):
    res = client.get(f"/api/profiles/{pid}/job-posts", params=params, headers=auth())
    assert res.status_code == 200, res.text
    return res.json()


def test_work_setup_and_job_type():
    from app.services.market.job_board import job_type, work_setup

    assert work_setup("Lahore", "...\nWork setup: Hybrid (3 days a week in the office), Lahore.") == "Hybrid"
    assert work_setup("Karachi", "Work setup: On-site, Karachi.") == "On-site"
    assert work_setup("Remote", "No setup line") == "Remote"
    assert work_setup("Lahore", "No setup line") is None
    assert job_type("Data Analyst Intern", "") == "Internship"
    assert job_type("Junior Data Analyst", "Internship (3 to 6 months)") == "Internship"
    assert job_type("Junior Data Analyst", "Fresh graduates welcome") == "Full-time"


@pytest.mark.parametrize("title, text, expected", [
    ("Data Analyst Intern", "1+ years", "Internship"),
    ("Junior Data Analyst", "1+ years of SQL", "Entry level"),
    ("Associate Software Engineer", "", "Entry level"),
    ("Senior Backend Engineer", "- 3+ years of Python\n- 4+ years of SQL", "Senior, 4+ years"),
    ("Senior Backend Engineer", "Python", "Senior"),
    ("Backend Developer", "- 2+ years of experience with Django", "2+ years"),
    ("Backend Developer", "- 1 to 3 years in a similar role", "1 to 3 years"),
    ("Backend Developer", "- 2-4 years of Java", "2 to 4 years"),
    ("Backend Developer", "We have 120 years of history and 2 offices", "Not stated"),
    ("Backend Developer", "Python and SQL", "Not stated"),
])
def test_experience_needed(title, text, expected):
    assert experience_needed(title, text) == expected


def test_list_shows_skills_you_have_and_sorts_by_match(client, board, profile_id):
    _skills(client, profile_id, "SQL", "Excel", "Power BI")
    body = _list(client, profile_id)
    assert body["total"] == 3 and body["sample_data"] is True  # jp_4 and jp_5 name too few skills to check
    assert body["cities"] == ["Karachi", "Lahore", "Remote"]  # Remote last
    first = body["items"][0]
    assert first["posting_id"] == "jp_1"  # 3 of 5 = 60%, the best share
    assert (first["have_count"], first["skill_count"]) == (3, 5)
    assert first["company"] == "Lakeview Retail" and first["role_title"] == "Data Analyst"
    assert first["experience"] == "Entry level" and first["sample_data"] is True
    assert [s["name"] for s in first["skills"] if s["have"]] == ["SQL", "Excel", "Power BI"]
    assert {p["posting_id"] for p in body["items"]} == {"jp_1", "jp_2", "jp_3"}


def test_flagged_skills_dont_count_as_had(client, board, profile_id, db):
    _skills(client, profile_id, "SQL")
    skills = client.get(f"/api/profiles/{profile_id}/skills", headers=auth()).json()
    skills[0]["confirmed_by_user"] = False
    client.put(f"/api/profiles/{profile_id}/skills", json={"skills": skills}, headers=auth())
    assert all(p["have_count"] == 0 for p in _list(client, profile_id)["items"])


def test_filters_search_newest_and_pages(client, board, profile_id):
    assert [p["posting_id"] for p in _list(client, profile_id, role_id="role_data_analyst", sort="newest")["items"]] \
        == ["jp_1", "jp_2"]
    assert [p["posting_id"] for p in _list(client, profile_id, city="Karachi", sort="newest")["items"]] == ["jp_1"]
    assert [p["posting_id"] for p in _list(client, profile_id, q="tableau")["items"]] == ["jp_2"]  # a skill name
    assert [p["posting_id"] for p in _list(client, profile_id, q="copperleaf analyst")["items"]] == ["jp_2"]
    assert _list(client, profile_id, q="nothing like this")["total"] == 0
    page2 = _list(client, profile_id, sort="newest", page=2, page_size=2)
    assert (page2["total"], page2["page"], [p["posting_id"] for p in page2["items"]]) == (3, 2, ["jp_2"])


def test_list_checks_and_ownership(client, board, profile_id):
    assert client.get(f"/api/profiles/{profile_id}/job-posts", params={"sort": "salary"}, headers=auth()).status_code == 400
    assert client.get(f"/api/profiles/{profile_id}/job-posts", params={"page_size": 500}, headers=auth()).status_code == 400
    assert client.get(f"/api/profiles/{profile_id}/job-posts", headers=auth(TOKEN_B)).status_code == 404
    assert client.get(f"/api/profiles/{profile_id}/job-posts").status_code == 401


def test_list_works_while_models_load(client, board, profile_id):
    # `client` has no model services on app.state: the board still answers
    assert _list(client, profile_id)["total"] == 3


def test_gap_report_for_a_board_post(live_client, board, profile_id):
    _skills(live_client, profile_id, "SQL", "Excel")
    res = live_client.post(f"/api/profiles/{profile_id}/skill-gap", json={"job_post_id": "jp_1"}, headers=auth())
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["source"] == "job_post" and "role_id" not in body
    assert body["role_title"] == body["job_title"] == "Junior Data Analyst"
    post = body["job_post"]
    assert post["posting_id"] == "jp_1" and post["company"] == "Lakeview Retail"
    assert post["description"] == ANALYST_POST and post["sample_data"] is True
    items = {i["skill_name"]: i for i in body["items"]}
    assert items["SQL"]["status"] == items["Excel"]["status"] == "matched"
    assert items["Power BI"]["status"] != "matched" and items["Power BI"]["importance"] == "required"
    assert items["Python"]["importance"] == "preferred"
    # the career report for Data Analyst is not replaced by the job post report
    career = live_client.post(f"/api/profiles/{profile_id}/skill-gap", json={"role_id": "role_data_analyst"},
                              headers=auth()).json()
    assert career["source"] == "role" and career["role_id"] == "role_data_analyst"


def test_gap_report_for_unknown_or_vague_post(live_client, board, profile_id):
    res = live_client.post(f"/api/profiles/{profile_id}/skill-gap", json={"job_post_id": "jp_missing"}, headers=auth())
    assert res.status_code == 404 and res.json()["detail"].startswith("Job post not found.")
    res = live_client.post(f"/api/profiles/{profile_id}/skill-gap", json={"job_post_id": "jp_4"}, headers=auth())
    assert res.status_code == 400 and "too few skills" in res.json()["detail"]
    res = live_client.post(f"/api/profiles/{profile_id}/skill-gap",
                           json={"job_post_id": "jp_1", "role_id": "role_data_analyst"}, headers=auth())
    assert res.status_code == 400
