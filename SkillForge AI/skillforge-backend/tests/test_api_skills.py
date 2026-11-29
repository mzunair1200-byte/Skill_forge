"""Phase 1: PUT/GET /profiles/{id}/skills (UC-04, FR-06, FR-15, FR-21)."""

from sqlalchemy import select

from app.models import ProfileSkill, Skill, SkillAlias
from tests.conftest import TOKEN_B, auth


def _put(client, pid, skills, token=None):
    return client.put(f"/api/profiles/{pid}/skills", json={"skills": skills}, headers=auth(token) if token else auth())


def _seed_python(db):
    db.add(Skill(skill_id="sk_python", name="Python", category="backend", description="", topics=[]))
    db.add(SkillAlias(alias_id="al_py3", skill_id="sk_python", alias_text="python3"))
    db.commit()


def test_put_then_get_skills_keeps_order(client, profile_id):
    res = _put(client, profile_id, [
        {"profile_skill_id": "ps_abc1234", "skill_name": "Docker", "category": "devops"},
        {"profile_skill_id": "ps_abc5678", "skill_name": "Figma", "category": "frontend"},
    ])
    assert res.status_code == 200
    names = [s["skill_name"] for s in res.json()]
    assert names == ["Docker", "Figma"]

    got = client.get(f"/api/profiles/{profile_id}/skills", headers=auth()).json()
    assert [s["skill_name"] for s in got] == ["Docker", "Figma"]
    assert got[0]["profile_skill_id"] == "ps_abc1234"  # browser id kept
    assert got[0]["source"] == "user"
    assert got[0]["category"] == "devops"


def test_dictionary_skill_is_resolved_by_name_or_alias(client, db, profile_id):
    _seed_python(db)
    res = _put(client, profile_id, [
        {"skill_name": "python3", "skill_id": "sk_python3"},
        {"skill_name": "Underwater Basket Weaving", "category": "nonsense"},
    ])
    skills = res.json()
    assert skills[0]["skill_id"] == "sk_python"
    assert skills[0]["category"] == "backend"  # from the dictionary
    assert skills[1]["skill_id"] == "custom_underwater_basket_weaving"
    assert skills[1]["category"] == "other"


def test_duplicate_names_are_dropped(client, profile_id):
    res = _put(client, profile_id, [{"skill_name": "SQL"}, {"skill_name": "  sql "}])
    assert [s["skill_name"] for s in res.json()] == ["SQL"]


def test_removed_skill_is_soft_deleted_and_hidden(client, db, profile_id):
    _put(client, profile_id, [{"profile_skill_id": "ps_keep0001", "skill_name": "Git"},
                              {"profile_skill_id": "ps_drop0001", "skill_name": "Java"}])
    res = _put(client, profile_id, [{"profile_skill_id": "ps_keep0001", "skill_name": "Git"}])
    assert [s["skill_name"] for s in res.json()] == ["Git"]

    row = db.get(ProfileSkill, "ps_drop0001")
    assert row is not None and row.removed_by_user is True

    # re-adding with the same id creates a new row instead of reviving the removed one
    res = _put(client, profile_id, [{"profile_skill_id": "ps_keep0001", "skill_name": "Git"},
                                    {"profile_skill_id": "ps_drop0001", "skill_name": "Java"}])
    java = [s for s in res.json() if s["skill_name"] == "Java"][0]
    assert java["profile_skill_id"] != "ps_drop0001"


def test_edit_keeps_resume_evidence(client, db, profile_id):
    """FR-06: a resume-extracted skill keeps its original text after the user renames it."""
    db.add(ProfileSkill(profile_skill_id="ps_fromresume", profile_id=profile_id, skill_name="ReactJS",
                        original_name="ReactJS", source="resume", section_found="skills",
                        confidence=0.7, confirmed_by_user=False, flagged_reason="We think this might be React"))
    db.commit()

    res = _put(client, profile_id, [{"profile_skill_id": "ps_fromresume", "skill_name": "React",
                                     "confirmed_by_user": True, "confidence": 1.0, "source": "user"}])
    skill = res.json()[0]
    assert skill["skill_name"] == "React"
    assert skill["source"] == "resume"  # server-owned, not taken from the client
    assert skill["confirmed_by_user"] is True
    assert skill["flagged_reason"] is None
    assert skill["section_found"] == "skills"

    db.expire_all()
    row = db.get(ProfileSkill, "ps_fromresume")
    assert row.original_name == "ReactJS"
    assert row.user_edited is True


def test_client_id_taken_by_another_profile_gets_a_new_id(client, profile_id):
    other = client.post("/api/profiles", json={}, headers=auth(TOKEN_B)).json()["profile_id"]
    _put(client, other, [{"profile_skill_id": "ps_shared01", "skill_name": "Go"}], token=TOKEN_B)

    res = _put(client, profile_id, [{"profile_skill_id": "ps_shared01", "skill_name": "Rust"}])
    assert res.json()[0]["profile_skill_id"] != "ps_shared01"
    # the other profile's skill is untouched
    theirs = client.get(f"/api/profiles/{other}/skills", headers=auth(TOKEN_B)).json()
    assert [s["skill_name"] for s in theirs] == ["Go"]


def test_empty_skill_name_is_400(client, profile_id):
    res = _put(client, profile_id, [{"skill_name": "   "}])
    assert res.status_code == 400
    assert isinstance(res.json()["detail"], str)


def test_skills_appear_in_profile_bundle(client, db, profile_id):
    _put(client, profile_id, [{"skill_name": "Linux"}])
    body = client.get(f"/api/profiles/{profile_id}", headers=auth()).json()
    assert [s["skill_name"] for s in body["skills"]] == ["Linux"]
    assert db.scalars(select(ProfileSkill)).first().profile_id == profile_id
