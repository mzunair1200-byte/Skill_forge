"""Phase F6: the admin dashboard (admins only, numbers, data checks, accounts list, make_admin script)."""

import subprocess
import sys
from datetime import timedelta

import pytest

from app.ids import utcnow
from app.models import (
    AtsResult, AuthSession, DataSource, JobPosting, Profile, Resume, SkillGapItem, SkillGapReport, UserAccount,
)
from tests.conftest import TOKEN_A, TOKEN_B, auth

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]


@pytest.fixture
def admin(db):
    db.get(UserAccount, "acc_test_a").is_admin = True
    db.commit()


def test_only_admins_see_the_dashboard(client, admin):
    assert client.get("/api/admin/overview", headers=auth(TOKEN_B)).status_code == 404  # not an admin: "not found"
    assert client.get("/api/admin/accounts", headers=auth(TOKEN_B)).status_code == 404
    assert client.get("/api/admin/overview").status_code == 401
    assert client.get("/api/admin/overview", headers=auth(TOKEN_A)).status_code == 200


def test_me_says_who_is_admin(client, admin):
    assert client.get("/api/auth/me", headers=auth(TOKEN_A)).json()["account"]["is_admin"] is True
    assert client.get("/api/auth/me", headers=auth(TOKEN_B)).json()["account"]["is_admin"] is False


def _dataset(db, profile_id):
    """One analysed resume (score 72), one failed upload, two gap reports with missing skills, an old guest,
    and 3 job posts of which 1 is unmapped."""
    now = utcnow()
    db.add(Resume(resume_id="res_ok", profile_id=profile_id, file_name="cv.pdf", file_type="pdf", file_size=1,
                  processing_status="completed"))
    db.add(Resume(resume_id="res_bad", profile_id=profile_id, file_name="scan.pdf", file_type="pdf", file_size=1,
                  processing_status="failed"))
    db.flush()
    db.add(AtsResult(ats_id="ats_1", resume_id="res_ok", total_score=72, criteria_scores={}, suggestions=[],
                     config_version="v1", created_at=now))
    db.get(Profile, profile_id).career_goal = "Data Analyst"
    for n, source in enumerate(["role", "job_post"]):
        rep = SkillGapReport(report_id=f"rep_{n}", profile_id=profile_id, source=source, config_version="v1",
                             role_id="role_data_analyst" if source == "role" else None)
        rep.items = [SkillGapItem(item_id=f"it_{n}", skill_id="sk_power_bi", skill_name="Power BI", status="missing",
                                  importance="required", priority_score=0.9, priority="high")]
        db.add(rep)
    old = now - timedelta(days=60)
    db.add(UserAccount(account_id="acc_old_guest", name="", email=None, password_hash="!", is_guest=True, created_at=old))
    db.add(AuthSession(session_id="ses_old", account_id="acc_old_guest", token_hash="x" * 64, created_at=old,
                       expires_at=old + timedelta(days=30)))
    db.add(DataSource(source_id="src_t", name="Test posts", type="synthetic", record_count=3))
    for i, role in enumerate(["role_data_analyst", "role_data_analyst", None]):
        db.add(JobPosting(posting_id=f"jp_{i}", source_id="src_t", external_id=str(i), title="T", role_id=role,
                          posted_at=now.date(), description="x" * 60, skill_ids=[]))
    db.commit()


def test_overview_numbers_and_checks(client, db, seeded, admin, profile_id):
    _dataset(db, profile_id)
    o = client.get("/api/admin/overview", headers=auth(TOKEN_A)).json()

    assert o["accounts"]["admins"] == 1 and o["accounts"]["guests"] == 1 and o["accounts"]["members"] == 2
    assert o["resumes"]["analysed"] == 1 and o["resumes"]["average_score"] == 72.0 and o["resumes"]["failed"] == 1
    assert o["resumes"]["score_bands"] == {"strong": 0, "good": 1, "needs_work": 0}
    assert o["activity"]["skill_gap_reports"] == {"career": 1, "job_board": 1, "pasted": 0}
    assert o["top_careers"] == [{"title": "Data Analyst", "count": 1}]
    assert o["top_missing_skills"] == [{"skill": "Power BI", "count": 2}]
    assert len(o["daily"]) == 30 and o["daily"][-1]["resumes"] == 1
    assert o["data"]["careers"] == 29 and o["data"]["job_posts"] == 3 and o["data"]["job_posts_unmapped"] == 1
    assert o["data"]["sample_job_data"] is True

    checks = {c["key"]: c for c in o["checks"]}
    assert checks["careers_job_posts"]["ok"] is False  # 2 posts is below the minimum
    assert checks["unmapped_posts"]["ok"] is False and "1 of 3" in checks["unmapped_posts"]["detail"]
    assert checks["sample_data"]["ok"] is False
    assert checks["failed_resumes"]["ok"] is False and checks["failed_resumes"]["detail"].startswith("1 ")
    assert checks["old_guests"]["ok"] is False and checks["old_guests"]["detail"].startswith("1 ")
    assert checks["resources"]["ok"] is True  # the seed gives every career skill 2+ resources


def test_accounts_list(client, db, admin, profile_id):
    body = client.get("/api/admin/accounts", headers=auth(TOKEN_A)).json()
    assert body["total"] == 2 and {a["email"] for a in body["items"]} == {"a@example.com", "b@example.com"}
    a = next(x for x in body["items"] if x["email"] == "a@example.com")
    assert a["is_admin"] is True and a["is_guest"] is False and a["latest_score"] is None
    assert client.get("/api/admin/accounts", params={"q": "b@example"}, headers=auth(TOKEN_A)).json()["total"] == 1
    page = client.get("/api/admin/accounts", params={"page": 2, "page_size": 1}, headers=auth(TOKEN_A)).json()
    assert page["page"] == 2 and len(page["items"]) == 1


def test_make_admin_script(tmp_path):
    db_url = f"sqlite:///{(tmp_path / 'admin.db').as_posix()}"
    env = {**__import__("os").environ, "DATABASE_URL": db_url, "LOAD_MODELS": "false"}
    setup = ("from app.db import init_db, SessionLocal; from app.models import UserAccount; init_db(); s = SessionLocal(); "
             "s.add(UserAccount(account_id='acc_x', name='X', email='x@example.com', password_hash='!')); "
             "s.add(UserAccount(account_id='acc_g', name='', email=None, password_hash='!', is_guest=True)); s.commit()")
    subprocess.run([sys.executable, "-c", setup], cwd=ROOT, env=env, check=True)

    def run(*args):
        return subprocess.run([sys.executable, "scripts/make_admin.py", *args], cwd=ROOT, env=env,
                              capture_output=True, text=True)

    assert "now an admin" in run("--email", "X@example.com").stdout
    assert "x@example.com" in run("--list").stdout
    assert "no longer an admin" in run("--email", "x@example.com", "--remove").stdout
    assert run("--email", "nobody@example.com").returncode == 1
