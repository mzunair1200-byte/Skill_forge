"""Phase E4: Career Recommendation Engine (SRDS 2.3.3, FR-32..42, Algorithm 5.3, NFR-P05)."""

import json
import time
from datetime import date, timedelta

import pytest

from app.config import SCORING
from app.services.market.job_data import load_job_posts
from app.services.recommendation_service import rescaled_weights, scale_similarity
from tests.conftest import TOKEN_B, auth
from tests.test_job_data import RULES, _post, _write


def _set_skills(client, pid, names):
    res = client.put(f"/api/profiles/{pid}/skills", json={"skills": [{"skill_name": n} for n in names]}, headers=auth())
    assert res.status_code == 200, res.text


def _recommend(client, pid, token=None):
    return client.post(f"/api/profiles/{pid}/recommendations", headers=auth(token) if token else auth())


# ---------- pure parts ----------

def test_weights_rescale_over_the_factors_used():
    all_four = rescaled_weights(["skill_match", "semantic", "market_demand", "interest"])
    assert all_four == pytest.approx(SCORING.REC_WEIGHTS)
    two = rescaled_weights(["skill_match", "semantic"])
    assert two == pytest.approx({"skill_match": 0.4 / 0.7, "semantic": 0.3 / 0.7})
    assert sum(rescaled_weights(["skill_match", "semantic", "interest"]).values()) == pytest.approx(1.0)


def test_similarity_scale_is_fixed_and_clipped():
    assert scale_similarity(SCORING.REC_SIM_LOW) == 0.0 and scale_similarity(-0.3) == 0.0
    assert scale_similarity(SCORING.REC_SIM_HIGH) == 1.0 and scale_similarity(0.95) == 1.0
    assert scale_similarity((SCORING.REC_SIM_LOW + SCORING.REC_SIM_HIGH) / 2) == pytest.approx(0.5)


# ---------- API ----------

@pytest.mark.parametrize("skills, expected", [
    (["SQL", "Excel", "Power BI", "Tableau", "Statistics", "Data Cleaning", "Data Visualization"], "role_data_analyst"),
    (["Flutter", "Kotlin", "Android Development", "Firebase", "Git", "REST APIs"], "role_mobile_developer"),
    (["Network Security", "Linux", "Computer Networking", "Penetration Testing", "Cryptography", "Bash Scripting"],
     "role_cybersecurity_analyst"),
    (["Docker", "Kubernetes", "Terraform", "AWS", "Linux", "CI/CD", "Git"], "role_cloud_devops"),
    (["Python", "PyTorch", "Machine Learning", "Deep Learning", "Scikit-learn", "NumPy", "Model Evaluation"],
     "role_ml_engineer"),
    (["Python", "SQL", "Apache Spark", "Apache Airflow", "ETL Pipelines", "Data Warehousing"], "role_data_engineer"),
    (["HTML", "CSS", "JavaScript", "TypeScript", "React", "Web Accessibility"], "role_frontend_architect"),
    # Phase F3b careers
    (["Manual Testing", "Selenium", "Postman", "API Testing", "SQL", "Agile and Scrum"], "role_qa_engineer"),
    (["Figma", "User Research", "Wireframing and Prototyping", "Usability Testing", "Visual Design"], "role_ui_ux_designer"),
    (["WordPress", "PHP", "HTML", "CSS", "WooCommerce", "SEO Basics"], "role_wordpress_developer"),
    (["C", "Arduino", "Microcontroller Programming", "Electronics Basics", "Embedded Systems"], "role_embedded_engineer"),
    (["Python", "Large Language Models", "Prompt Engineering", "Retrieval-Augmented Generation", "LangChain", "FastAPI"],
     "role_ai_engineer"),
    (["JavaScript", "React", "Node.js", "Express.js", "MongoDB", "REST APIs", "Git"], "role_fullstack_developer"),
    (["Windows Server", "Active Directory", "IT Support and Troubleshooting", "Microsoft 365 Administration",
      "Computer Networking"], "role_it_support"),
])
def test_clear_profiles_rank_their_career_first(live_client, profile_id, skills, expected):
    _set_skills(live_client, profile_id, skills)
    recs = _recommend(live_client, profile_id).json()
    assert recs[0]["role_id"] == expected, [(r["role_id"], r["final_score"]) for r in recs[:3]]


def test_response_ranking_scores_and_explanation(live_client, profile_id):
    _set_skills(live_client, profile_id, ["Python", "SQL", "Pandas", "Statistics", "Machine Learning"])
    started = time.perf_counter()
    res = _recommend(live_client, profile_id)
    assert time.perf_counter() - started < 10  # NFR-P05
    assert res.status_code == 200, res.text
    recs = res.json()
    assert len(recs) == 29 and [r["rank"] for r in recs] == list(range(1, 30))
    finals = [r["final_score"] for r in recs]
    assert finals == sorted(finals, reverse=True) and all(0 <= f <= 100 for f in finals)
    top = recs[0]
    assert top["role_id"] == "role_data_scientist"
    # no job data and no interests in this test DB: both factors left out, weights rescaled (FR-39)
    assert top["demand_score"] is None and top["interest_score"] is None
    w = rescaled_weights(["skill_match", "semantic"])
    assert top["final_score"] == pytest.approx(w["skill_match"] * top["skill_match_score"]
                                               + w["semantic"] * top["semantic_score"], abs=0.2)
    # explanation built from the real numbers (FR-40/42)
    assert "Python" in top["explanation"] and set(top["top_matching_skills"]) <= {"Python", "SQL", "Pandas", "Statistics", "Machine Learning"}
    assert top["key_missing_skills"] and top["key_missing_skills"][0] in top["explanation"]
    assert "Job demand isn't used yet" in top["explanation"] and "Add your interests" in top["explanation"]
    assert {"role_title", "category", "run_id", "recommendation_id"} <= set(top)
    # Phase E5: points per factor add up to the final score; unused factors are null
    c = top["contributions"]
    assert c["market_demand"] is None and c["interest"] is None
    assert c["skill_match"] + c["semantic"] == pytest.approx(top["final_score"], abs=0.2)
    assert "Python" in top["required_skills"] and top["post_count"] is None and top["sample_data"] is False


def test_interests_add_a_factor_and_change_scores(live_client, profile_id):
    _set_skills(live_client, profile_id, ["Python", "SQL", "Git"])
    before = {r["role_id"]: r for r in _recommend(live_client, profile_id).json()}
    res = live_client.put(f"/api/profiles/{profile_id}",
                          json={"interests": ["mobile apps", "Android"], "preferred_industry": "consumer apps",
                                "experience_level": "student"}, headers=auth())
    assert res.status_code == 200 and res.json()["experience_level"] == "student"
    after = {r["role_id"]: r for r in _recommend(live_client, profile_id).json()}
    assert all(r["interest_score"] is not None for r in after.values())
    mobile = after["role_mobile_developer"]
    # Phase F3b: "mobile apps, Android" fits the Android Developer career at least as well as the general mobile one
    top_interest = max(after.values(), key=lambda r: r["interest_score"])
    assert top_interest["role_id"] in {"role_mobile_developer", "role_android_developer"}
    assert mobile["interest_score"] >= sorted((r["interest_score"] for r in after.values()), reverse=True)[2]
    assert before["role_mobile_developer"]["interest_score"] is None
    assert "As a student" in mobile["explanation"]

    # different interests -> different results (interest weighs 10%, so it reorders close careers, not all)
    live_client.put(f"/api/profiles/{profile_id}", json={"interests": ["cyber security", "ethical hacking"],
                                                         "preferred_industry": "banking security"}, headers=auth())
    security = {r["role_id"]: r for r in _recommend(live_client, profile_id).json()}
    assert security["role_cybersecurity_analyst"]["interest_score"] == max(r["interest_score"] for r in security.values())
    assert security["role_cybersecurity_analyst"]["final_score"] > after["role_cybersecurity_analyst"]["final_score"]
    assert security["role_mobile_developer"]["final_score"] < after["role_mobile_developer"]["final_score"]


def test_job_data_adds_demand(tmp_path, live_client, db, profile_id, skill_extractor, skill_dictionary, embedding_service):
    end = date(2026, 11, 30)
    posts = [_post(i, "Data Scientist", ["Python", "SQL"], end - timedelta(days=i)) for i in range(40)]
    posts += [_post(100 + i, "DevOps Engineer", ["Docker", "Linux"], end - timedelta(days=i)) for i in range(30)]
    load_job_posts(db, _write(tmp_path, posts), RULES, skill_extractor, skill_dictionary, embedding_service)
    _set_skills(live_client, profile_id, ["Python", "SQL"])
    recs = {r["role_id"]: r for r in _recommend(live_client, profile_id).json()}
    assert recs["role_data_scientist"]["demand_score"] == 100.0
    assert recs["role_cloud_devops"]["demand_score"] == 75.0  # 30 / 40 posts
    assert recs["role_ml_engineer"]["demand_score"] == 0.0  # no posts for that role
    assert "40 sample job posts" in recs["role_data_scientist"]["explanation"]
    ds = recs["role_data_scientist"]
    assert ds["post_count"] == 40 and ds["sample_data"] is True and ds["contributions"]["market_demand"] > 0
    assert recs["role_ml_engineer"]["post_count"] is None


def test_needs_skills_and_ownership(live_client, profile_id):
    res = _recommend(live_client, profile_id)
    assert res.status_code == 400 and res.json()["detail"].startswith("Add your skills first")
    assert _recommend(live_client, profile_id, token=TOKEN_B).status_code == 404


def test_profile_rejects_unknown_experience_level(client, profile_id):
    res = client.put(f"/api/profiles/{profile_id}", json={"experience_level": "expert"}, headers=auth())
    assert res.status_code == 400


def test_recommendations_need_models(client, seeded, profile_id):
    res = _recommend(client, profile_id)
    assert res.status_code == 503 and "starting up" in res.json()["detail"]


def test_saved_run_records_weights(live_client, db, profile_id):
    from app.models import RecommendationRun

    _set_skills(live_client, profile_id, ["React", "TypeScript"])
    _recommend(live_client, profile_id)
    run = db.query(RecommendationRun).filter_by(profile_id=profile_id).one()
    assert run.factors_used == ["skill_match", "semantic"]
    assert run.weights_used["market_demand"] == 0.0 and sum(run.weights_used.values()) == pytest.approx(1.0, abs=1e-3)
    assert "Left out: job demand and interest match" in run.rebalanced_note
    assert len(run.recommendations) == 29
    json.dumps(run.weights_used)  # stored as plain JSON


# ---------- Phase F5: the explanation points to the user's own projects and jobs ----------

def test_explanation_names_the_project_that_fits(live_client, profile_id):
    _set_skills(live_client, profile_id, ["SQL", "Power BI", "Excel", "Data Visualization", "Python"])
    base = f"/api/profiles/{profile_id}"
    live_client.post(f"{base}/projects", json={"title": "Sales dashboard", "skills": ["Power BI", "SQL", "Excel"]},
                     headers=auth())
    live_client.post(f"{base}/experience", json={"title": "Data Intern", "organization": "Copperleaf Retail",
                                                 "type": "internship",
                                                 "description": "Built weekly reports with SQL and Excel."}, headers=auth())
    recs = {r["role_id"]: r for r in _recommend(live_client, profile_id).json()}
    bi = recs["role_bi_analyst"]["explanation"]
    sentence = next(x for x in bi.split(". ") if x.startswith('Your project "Sales dashboard" used'))
    assert sentence.endswith("which BI Analyst needs") and all(n in sentence for n in ("SQL", "Power BI", "Excel")), bi
    # a career whose skills the project doesn't show gets no such sentence
    assert "Your project" not in recs["role_game_developer"]["explanation"]


def test_explanation_can_name_a_job_and_needs_two_shared_skills(live_client, profile_id):
    _set_skills(live_client, profile_id, ["SQL", "Excel", "Python"])
    live_client.post(f"/api/profiles/{profile_id}/experience",
                     json={"title": "Data Intern", "organization": "Copperleaf Retail", "type": "internship",
                           "description": "Built weekly reports with SQL and Excel."}, headers=auth())
    live_client.post(f"/api/profiles/{profile_id}/projects", json={"title": "Calculator", "skills": ["Python"]},
                     headers=auth())
    recs = {r["role_id"]: r for r in _recommend(live_client, profile_id).json()}
    analyst = recs["role_data_analyst"]["explanation"]
    sentence = next(x for x in analyst.split(". ") if x.startswith("Your internship at Copperleaf Retail used"))
    assert sentence.endswith("which Data Analyst needs") and "SQL" in sentence and "Excel" in sentence, analyst
    assert "Calculator" not in analyst  # one shared skill is not enough to name a project
