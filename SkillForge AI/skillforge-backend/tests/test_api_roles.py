"""Phase 1: GET /roles (empty until Phase 2 seeds data)."""

from app.models import CareerRole, RoleSkill, Skill


def test_roles_empty_before_seeding(client):
    res = client.get("/api/roles")
    assert res.status_code == 200
    assert res.json() == []


def test_roles_include_skill_count(client, db):
    db.add_all([
        Skill(skill_id="sk_python", name="Python", category="backend"),
        Skill(skill_id="sk_sql", name="SQL", category="data"),
        CareerRole(role_id="role_data_scientist", title="Data Scientist", category="AI & Data", description="d"),
    ])
    db.flush()
    db.add_all([
        RoleSkill(role_id="role_data_scientist", skill_id="sk_python", importance_level="required"),
        RoleSkill(role_id="role_data_scientist", skill_id="sk_sql", importance_level="preferred"),
    ])
    db.commit()

    roles = client.get("/api/roles").json()
    assert roles == [{
        "role_id": "role_data_scientist",
        "title": "Data Scientist",
        "category": "AI & Data",
        "description": "d",
        "required_skills_count": 2,
        # Phase F3b career facts (empty for a role created without them)
        "first_job_titles": [], "months_min": None, "months_max": None, "related_roles": [], "leads_to": [],
        "esco": roles[0]["esco"],  # checked in test_roles_carry_esco_data
    }]


def test_roles_carry_esco_data(client, seeded):
    roles = {r["role_id"]: r for r in client.get("/api/roles").json()}
    assert all(r["esco"] for r in roles.values())  # every career has ESCO data (data/esco/esco_careers.json)
    analyst = roles["role_data_analyst"]["esco"]
    assert analyst["source"] == "ESCO, European Commission"
    [occ] = analyst["occupations"]
    assert occ["title"] == "data analyst" and occ["match"] == "same"
    assert occ["description"].startswith("Data analysts") and occ["essential_skills"] and occ["essential_count"] >= 10
    assert all(o["match"] == "closest" for o in roles["role_cloud_devops"]["esco"]["occupations"])
