"""Phase E2: job-post data for the skill gap (loader, role mapping, frequencies, min-posts rule, insights)."""

import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from app.config import SCORING
from app.models import DataSource, JobPosting, RoleMarketStat, RoleSkill, SkillMarketStat
from app.services.market.job_data import (
    JobDataError, dedupe_key, load_job_posts, load_title_rules, map_title, read_job_file, rebuild_market_stats,
    split_post_sections,
)
from app.services.skill_gap_service import demand_level, trend_text
from tests.conftest import auth

JOBS = Path(__file__).resolve().parents[1] / "data" / "jobs"
RULES = JOBS / "role_title_rules.json"
SAMPLE = JOBS / "sample_job_posts.json"
ALL_RULE_ROLES = {r.role_id for r in load_title_rules(RULES)}


def _post(n: int, title: str, skills: list[str], day: date, company: str = "Test Co") -> dict:
    lines = [f"{company} is hiring a {title}. The role is based in our Lahore office.", "",
             "What you will do:", "- Build useful things with the team.", "", "Requirements:"]
    lines += [f"- Hands-on experience with {s}" for s in skills]
    return {"external_id": f"t{n}", "title": title, "company": f"{company} {n}", "location": "Lahore",
            "posted_at": day.isoformat(), "description": "\n".join(lines)}


def _write(tmp_path: Path, posts: list[dict], source_type: str = "synthetic") -> Path:
    path = tmp_path / "jobs.json"
    path.write_text(json.dumps({
        "source": {"source_id": "src_test", "name": "Test posts", "type": source_type,
                   "licence_note": "test", "collected_at": "2026-12-01"},
        "posts": posts,
    }), encoding="utf-8")
    return path


# ---------- file checks, mapping, duplicates (no models) ----------

def test_read_job_file_lists_every_problem(tmp_path):
    bad = [{"external_id": "a", "title": "Data Scientist", "posted_at": "14/03/2026", "description": "short"},
           {"external_id": "a", "title": "", "posted_at": "2026-03-14", "description": "x" * 60}]
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"source": {"source_id": "s", "name": "n", "type": "scraped"}, "posts": bad}))
    with pytest.raises(JobDataError) as err:
        read_job_file(path)
    text = " ".join(err.value.problems)
    assert "source.type" in text and "posted_at" in text and "too short" in text and "missing title" in text


@pytest.mark.parametrize("title, role", [
    ("Senior Machine Learning Engineer", "role_ml_engineer"),
    ("Junior Data Scientist", "role_data_scientist"),
    ("Data Engineer", "role_data_engineer"),
    ("Business Intelligence Analyst", "role_bi_analyst"),
    # Phase F3c: more specific careers win over broader ones
    ("DevSecOps Engineer", "role_devsecops_engineer"), ("Application Security Engineer", "role_devsecops_engineer"),
    ("Security Analyst", "role_cybersecurity_analyst"), ("MLOps Engineer", "role_mlops_engineer"),
    ("Junior LLM Engineer", "role_ai_engineer"), ("Power BI Developer", "role_bi_analyst"),
    ("Android Developer", "role_android_developer"), ("Senior iOS Developer", "role_ios_developer"),
    ("Flutter Developer", "role_mobile_developer"), ("Cloud Engineer", "role_cloud_engineer"),
    ("DevOps Engineer", "role_cloud_devops"), ("Network Engineer", "role_network_engineer"),
    ("Help Desk Technician", "role_it_support"), ("Junior DBA", "role_database_administrator"),
    ("SQA Engineer", "role_qa_engineer"), ("Unity Developer", "role_game_developer"),
    ("Product Designer", "role_ui_ux_designer"), ("Associate Product Manager", "role_product_manager"),
    ("Technical Writer", "role_technical_writer"), ("Solidity Developer", "role_blockchain_developer"),
    ("Shopify Developer", "role_wordpress_developer"), ("Firmware Engineer", "role_embedded_engineer"),
    ("MERN Stack Developer", "role_fullstack_developer"), ("Full Stack Developer", "role_fullstack_developer"),
    ("Content Writer", None), ("Graphic Designer", None),
    ("Full Stack Developer (AI Products)", "role_fullstack_ai"),
    ("React Developer", "role_frontend_architect"),
    ("React Native Developer", "role_mobile_developer"),
    ("Site Reliability Engineer", "role_cloud_devops"),
    ("SOC Analyst", "role_cybersecurity_analyst"),
    ("Node.js Developer", "role_backend_engineer"),
    ("Sales Engineer", None),
])
def test_title_rules(title, role):
    rules = load_title_rules(RULES)
    assert map_title(title, rules, ALL_RULE_ROLES)[0] == role


def test_role_not_in_database_yet_is_unmapped_but_remembered():
    rules = load_title_rules(RULES)
    assert map_title("Flutter Developer", rules, {"role_ml_engineer"}) == (None, "role_mobile_developer")
    assert map_title("Office Administrator", rules, ALL_RULE_ROLES) == (None, None)


def test_reposted_advert_has_the_same_dedupe_key():
    a = _post(1, "Data Scientist", ["Python"], date(2026, 1, 1), company="Same")
    b = dict(a, external_id="other", posted_at="2026-01-09")
    b["description"] = a["description"].replace("\n", "\n  ")
    assert dedupe_key(a) == dedupe_key(b)


def test_split_post_sections():
    parts = split_post_sections("Intro text.\n\nWhat you will do:\n- Ship\n\nRequirements:\n- Go\n\nNice to have:\n- R")
    assert parts["skills"] == "- Go\n- R"
    assert "Ship" in parts["other"] and "Intro" in parts["other"]


def test_demand_and_trend_wording():
    assert demand_level(0.7, None) == "high"
    assert demand_level(0.2, 0.10) == "rising"
    assert demand_level(0.35, 0.0) == "moderate" and demand_level(0.1, None) == "low"
    assert trend_text(None) == "Not enough posts for a trend"
    assert trend_text(0.12) == "Up 12 points in 6 months" and trend_text(-0.05) == "Down 5 points in 6 months"
    assert trend_text(0.01) == "Steady over 6 months"


def test_sample_dataset_is_synthetic_and_covers_every_career():
    source, posts = read_job_file(SAMPLE)
    assert source["type"] == "synthetic" and "Not real" in source["licence_note"]
    assert 2200 <= len(posts) <= 2700
    rules = load_title_rules(RULES)
    per_role: dict[str, int] = {}
    for p in posts:
        role = map_title(p["title"], rules, ALL_RULE_ROLES)[0]
        per_role[role] = per_role.get(role, 0) + 1
    assert all(per_role.get(r, 0) >= 60 for r in ALL_RULE_ROLES), per_role
    # Roles must not all have the same number of posts, or the job-demand factor in career
    # recommendations adds the same points to every career and can't change the order.
    assert len({per_role[r] for r in ALL_RULE_ROLES}) >= 5, per_role
    assert len(ALL_RULE_ROLES) == 29
    # Phase F3c: every role post says what experience it asks for, and juniors are not asked for "N+ years"
    role_posts = [p for p in posts if map_title(p["title"], rules, ALL_RULE_ROLES)[0]]
    assert all(p.get("experience") for p in role_posts)
    fresh = [p for p in role_posts if p["experience"] in ("Fresh graduates welcome", "Internship (3 to 6 months)")]
    assert fresh and not any("+ years of experience with" in p["description"] for p in fresh)
    assert all(p["description"].isascii() for p in posts)  # English adverts: no Urdu aliases
    months = {p["posted_at"][:7] for p in posts}
    assert len(months) == 12
    readme = (JOBS / "README.md").read_text(encoding="utf-8").lower()
    assert "synthetic" in readme and "not" in readme


# ---------- loading + statistics (real extractor) ----------

@pytest.fixture
def load(db, seeded, skill_extractor, skill_dictionary, embedding_service):
    def run(path: Path):
        return load_job_posts(db, path, RULES, skill_extractor, skill_dictionary, embedding_service)
    return run


def test_load_counts_duplicates_unmapped_and_skills(tmp_path, load, db):
    day = date(2026, 6, 1)
    posts = [_post(i, "Data Scientist", ["Python", "SQL"], day) for i in range(5)]
    posts.append(dict(posts[0], external_id="dup"))  # re-posted
    posts.append(_post(90, "Flutter Developer", ["Flutter"], day))  # mobile role exists since Phase E4
    posts.append(_post(91, "Office Administrator", [], day))  # no rule, no skills
    summary = load(_write(tmp_path, posts))

    assert (summary.records_read, summary.duplicates_removed, summary.stored) == (8, 1, 7)
    assert summary.mapped["role_data_scientist"] == 5
    assert summary.mapped["role_mobile_developer"] == 1 and summary.unmapped_no_rule == 1
    assert summary.posts_without_skills == 1
    stored = db.query(JobPosting).filter_by(external_id="t0").one()
    assert {"sk_python", "sk_sql"} <= set(stored.skill_ids)
    assert db.get(DataSource, "src_test").record_count == 7
    # fewer posts than MIN_ROLE_POSTS: statistics exist, but the frequency is not used
    assert db.get(RoleMarketStat, "role_data_scientist").post_count == 5
    assert summary.roles_below_minimum == ["role_data_scientist", "role_mobile_developer"]
    rs = db.get(RoleSkill, {"role_id": "role_data_scientist", "skill_id": "sk_python"})
    assert rs.posting_frequency is None


def test_frequencies_trend_and_reload(tmp_path, load, db):
    end = date(2026, 11, 30)
    posts = []
    # 40 Data Scientist posts: 30 mention SQL; Statistics only in the last 6 months; Kafka is not a role skill
    for i in range(40):
        recent = i < 20
        day = end - timedelta(days=10 + i) if recent else end - timedelta(days=200 + i)
        skills = ["Python"] + (["SQL"] if i < 30 else []) + (["Statistics"] if recent else []) + (["Apache Kafka"] if i % 2 else [])
        posts.append(_post(i, "Data Scientist", skills, day))
    path = _write(tmp_path, posts)
    load(path)

    freq = {rs.skill_id: rs.posting_frequency for rs in db.query(RoleSkill).filter_by(role_id="role_data_scientist")}
    assert freq["sk_python"] == 1.0 and freq["sk_sql"] == 0.75 and freq["sk_statistics"] == 0.5
    assert freq["sk_tableau"] == 0.0  # a role skill no post mentions
    stat = db.get(SkillMarketStat, {"role_id": "role_data_scientist", "skill_id": "sk_statistics"})
    assert (stat.recent_frequency, stat.previous_frequency) == (1.0, 0.0)
    kafka = db.get(SkillMarketStat, {"role_id": "role_data_scientist", "skill_id": "sk_kafka"})
    assert kafka.frequency == 0.5 and not kafka.in_role_profile
    other_role = db.get(RoleSkill, {"role_id": "role_ml_engineer", "skill_id": "sk_python"})
    assert other_role.posting_frequency is None  # no posts for that role

    load(path)  # loading the same source again replaces it
    assert db.query(JobPosting).count() == 40 and db.query(DataSource).count() == 1

    db.query(JobPosting).delete()
    db.flush()
    rebuild_market_stats(db, SCORING)
    assert db.get(RoleSkill, {"role_id": "role_data_scientist", "skill_id": "sk_sql"}).posting_frequency is None


def test_skill_gap_uses_job_data_only_with_enough_posts(tmp_path, live_client, db, profile_id,
                                                        skill_extractor, skill_dictionary, embedding_service):
    client = live_client
    client.put(f"/api/profiles/{profile_id}/skills",
               json={"skills": [{"skill_name": "Python"}, {"skill_name": "Pandas"}]}, headers=auth())
    before = client.post(f"/api/profiles/{profile_id}/skill-gap", json={"role_id": "role_data_scientist"},
                         headers=auth()).json()
    assert before["market_data_used"] is False and before["market_insights"] == []
    assert "market_data" not in before

    end = date(2026, 11, 30)
    posts = []
    for i in range(40):  # SQL in every post, Statistics in few, Apache Kafka (not a role skill) in most
        skills = ["Python", "SQL"] + (["Statistics"] if i < 4 else []) + (["Apache Kafka"] if i < 30 else [])
        posts.append(_post(i, "Data Scientist", skills, end - timedelta(days=i * 9)))
    load_job_posts(db, _write(tmp_path, posts), RULES, skill_extractor, skill_dictionary, embedding_service)

    after = client.post(f"/api/profiles/{profile_id}/skill-gap", json={"role_id": "role_data_scientist"},
                        headers=auth()).json()
    assert after["market_data_used"] is True
    assert after["market_data"] == {"role_post_count": 40, "sample_data": True,
                                    "period_start": (end - timedelta(days=39 * 9)).isoformat(),
                                    "period_end": end.isoformat()}
    old = {i["skill_name"]: i for i in before["items"]}
    new = {i["skill_name"]: i for i in after["items"]}
    assert new["SQL"]["posting_frequency"] == 1.0
    assert new["SQL"]["priority_score"] == pytest.approx(SCORING.ALPHA * 1.0 + (1 - SCORING.ALPHA) * 1.0)
    assert new["Statistics"]["priority_score"] < old["Statistics"]["priority_score"]  # rare in posts -> lower

    insights = {m["skill_name"]: m for m in after["market_insights"]}
    assert "Python" not in insights  # the user has it
    assert insights["SQL"]["frequency_percent"] == 100 and insights["SQL"]["demand_level"] == "high"
    assert "sample job posts" in insights["SQL"]["note"] and insights["SQL"]["in_role_profile"] is True
    kafka = insights["Apache Kafka"]
    assert kafka["in_role_profile"] is False and "not a requirement" in kafka["note"]
    # gap skills first, then the FR-28 observations
    flags = [m["in_role_profile"] for m in after["market_insights"]]
    assert flags == sorted(flags, reverse=True)
