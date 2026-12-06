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
    }]
