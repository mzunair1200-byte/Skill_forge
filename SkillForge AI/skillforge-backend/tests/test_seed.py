"""Phase 2: seed data is valid, loads idempotently, and the skill dictionary works."""

import copy

import numpy as np
from sqlalchemy import func, select

from app.models import CareerRole, LearningResource, ResourceSkill, RoleSkill, Skill, SkillAlias, SkillPrerequisite
from app.nlp.skill_dictionary import SkillDictionary
from app.seed import FRONTEND_ROLE_IDS, find_cycle, upsert, validate


def _count(db, model) -> int:
    return db.scalar(select(func.count()).select_from(model))


def test_seed_files_are_valid(seed_data):
    assert validate(seed_data) == []


def test_seed_loads_twice_without_duplicates(db, seed_data):
    first = upsert(db, seed_data)
    totals = {m.__name__: _count(db, m) for m in
              (Skill, SkillAlias, SkillPrerequisite, CareerRole, RoleSkill, LearningResource, ResourceSkill)}
    second = upsert(db, seed_data)
    again = {m.__name__: _count(db, m) for m in
             (Skill, SkillAlias, SkillPrerequisite, CareerRole, RoleSkill, LearningResource, ResourceSkill)}
    assert totals == again
    assert first.skills == second.skills == totals["Skill"] >= 150
    assert totals["CareerRole"] == 29
    assert second.stale == {}


def test_roles_match_frontend_and_have_a_mix_of_levels(seed_data):
    assert {r["role_id"] for r in seed_data.roles} == FRONTEND_ROLE_IDS
    for role in seed_data.roles:
        levels = [s["importance_level"] for s in role["skills"]]
        assert 10 <= len(levels) <= 15, role["role_id"]
        assert {"required", "preferred", "bonus"} <= set(levels), role["role_id"]


def test_every_role_and_resource_skill_exists(db, seeded):
    skill_ids = set(db.scalars(select(Skill.skill_id)))
    assert set(db.scalars(select(RoleSkill.skill_id))) <= skill_ids
    assert set(db.scalars(select(ResourceSkill.skill_id))) <= skill_ids


def test_every_skill_a_learner_may_need_has_two_to_four_resources(seed_data):
    requires = {p["skill_id"]: p["requires"] for p in seed_data.prerequisites}
    needed = {rs["skill_id"] for r in seed_data.roles for rs in r["skills"]}
    stack = list(needed)
    while stack:
        for req in requires.get(stack.pop(), []):
            if req not in needed:
                needed.add(req)
                stack.append(req)
    per_skill = {sid: 0 for sid in needed}
    for res in seed_data.resources:
        for sid in res["skills"]:
            if sid in per_skill:
                per_skill[sid] += 1
    out_of_range = {sid: n for sid, n in per_skill.items() if not 2 <= n <= 4}
    assert out_of_range == {}


def test_no_prerequisite_cycles_and_cycles_are_detected(seed_data):
    requires = {p["skill_id"]: p["requires"] for p in seed_data.prerequisites}
    assert find_cycle(requires) is None

    broken = copy.deepcopy(seed_data)
    broken.prerequisites.append({"skill_id": "sk_python", "requires": ["sk_fastapi"]})  # fastapi already needs python
    errors = validate(broken)
    assert any("cycle" in e for e in errors)


def test_validate_reports_unknown_skills_and_alias_clashes(seed_data):
    broken = copy.deepcopy(seed_data)
    broken.roles[0]["skills"].append({"skill_id": "sk_does_not_exist", "importance_level": "required"})
    broken.resources[0]["skills"].append("sk_also_missing")
    broken.skills[0]["aliases"].append("python")  # the name of another skill
    errors = validate(broken)
    assert any("sk_does_not_exist" in e for e in errors)
    assert any("sk_also_missing" in e for e in errors)
    assert any("'python'" in e for e in errors)


def test_roles_endpoint_after_seeding(client, seeded):
    roles = client.get("/api/roles").json()
    assert {r["role_id"] for r in roles} == FRONTEND_ROLE_IDS
    fullstack = next(r for r in roles if r["role_id"] == "role_fullstack_ai")
    assert fullstack["title"] == "Full-Stack AI Engineer"
    assert fullstack["required_skills_count"] == 15


def test_dictionary_lookup_by_name_and_alias(db, seeded):
    d = SkillDictionary.from_db(db)
    assert len(d) >= 150
    assert d.lookup("ReactJS").skill_id == "sk_react"
    assert d.lookup("  K8s ").skill_id == "sk_kubernetes"
    assert d.lookup("Postgres").skill_id == "sk_postgresql"
    assert d.lookup("Underwater basket weaving") is None
    assert d.get("sk_go").case_sensitive is True
    assert "sk_python" in d.prerequisites["sk_fastapi"]
    terms = {(t.text, t.skill_id) for t in d.terms()}
    assert ("golang", "sk_go") in terms and ("Go", "sk_go") in terms


def test_profile_skill_put_resolves_seeded_aliases(client, seeded, profile_id):
    from tests.conftest import auth

    res = client.put(f"/api/profiles/{profile_id}/skills", json={"skills": [{"skill_name": "sklearn"}]}, headers=auth())
    assert res.json()[0]["skill_id"] == "sk_scikit_learn"


def test_skill_embeddings(db, seeded, embedding_service):
    d = SkillDictionary.from_db(db)
    d.attach_embeddings(embedding_service)
    assert d.embeddings.shape == (len(d), embedding_service.dimension)
    assert np.allclose(np.linalg.norm(d.embeddings, axis=1), 1.0, atol=1e-3)

    query = embedding_service.encode(["Postgres relational database administration"])[0]
    best = [s.skill_id for s, _ in d.most_similar(query, top_k=3)]
    assert "sk_postgresql" in best


def test_every_career_has_its_facts(client, seeded):
    """Phase F3b: first-job titles, months to job-ready, related careers and where it leads, for all 29 careers."""
    roles = {r["role_id"]: r for r in client.get("/api/roles").json()}
    assert len(roles) == 29
    for rid, r in roles.items():
        assert r["first_job_titles"] and r["leads_to"], rid
        assert 0 < r["months_min"] <= r["months_max"] <= 36, rid
        assert r["related_roles"] and set(r["related_roles"]) <= set(roles) - {rid}, rid
    assert roles["role_frontend_architect"]["title"] == "Frontend Developer"
    assert roles["role_cloud_devops"]["title"] == "DevOps Engineer"
    wp = roles["role_wordpress_developer"]
    assert "WordPress Developer" in wp["first_job_titles"] and (wp["months_min"], wp["months_max"]) == (3, 6)


def test_tools_are_their_own_skills_not_aliases(db, seeded):
    """Phase F3b: tools that were aliases of a broader skill are skills of their own (rule from Phase E7)."""
    from app.nlp.skill_dictionary import SkillDictionary

    d = SkillDictionary.from_db(db)
    for term, skill_id in [("unity", "sk_unity"), ("unreal engine", "sk_unreal"), ("solidity", "sk_solidity"),
                           ("arduino", "sk_arduino"), ("raspberry pi", "sk_raspberry_pi"), ("jetpack compose", "sk_jetpack_compose"),
                           ("swiftui", "sk_swiftui"), ("wireframing", "sk_wireframing"), ("firewalls", "sk_firewalls_vpn"),
                           ("model deployment", "sk_model_serving"), ("wordpress", "sk_wordpress")]:
        found = d.lookup(term)
        assert found is not None and found.skill_id == skill_id, (term, found)
