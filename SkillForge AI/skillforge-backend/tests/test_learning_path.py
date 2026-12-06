"""Phase 5: Learning Path Generator — sequencer (Alg. 5.5), relevance (Alg. 5.4), API (UC-07, FR-43..52, NFR-P06)."""

import time

from app.config import SCORING
from app.models import CareerRole, LearningPath, RoleSkill, StepResource
from app.services.learning_path.relevance_scorer import RelevanceScorer, Resource
from app.services.learning_path.sequencer import Target, sequence
from app.services.learning_path.service import weeks_for
from tests.conftest import FIXTURES, TOKEN_B, auth

NAMES = {"k8s": "Kubernetes", "docker": "Docker", "linux": "Linux", "helm": "Helm", "a": "A", "b": "B", "c": "C"}


def _t(skill_id, score, status="missing"):
    return Target(skill_id, NAMES.get(skill_id, skill_id), score, status)


# ---------- sequencer ----------

def test_prerequisites_are_added_and_placed_first():
    prereqs = {"k8s": ["docker", "linux"], "docker": ["linux"]}
    ordered, dropped = sequence([_t("k8s", 1.0)], prereqs, set(), NAMES)
    assert [s.skill_id for s in ordered] == ["linux", "docker", "k8s"]
    assert dropped == []
    docker = ordered[1]
    assert docker.added_as_prerequisite and docker.prerequisite_for == "Kubernetes"
    assert docker.priority_score == 1.0  # inherits the priority of the skill that needs it
    assert [s.level for s in ordered] == [0, 1, 2]


def test_prerequisites_the_user_has_are_not_added():
    ordered, _ = sequence([_t("k8s", 1.0)], {"k8s": ["docker", "linux"]}, {"docker", "linux"}, NAMES)
    assert [s.skill_id for s in ordered] == ["k8s"]


def test_target_prerequisite_is_ordered_not_duplicated():
    ordered, _ = sequence([_t("helm", 0.3), _t("k8s", 1.0)], {"helm": ["k8s"]}, set(), NAMES)
    assert [s.skill_id for s in ordered] == ["k8s", "helm"]
    assert not any(s.added_as_prerequisite for s in ordered)


def test_same_level_sorted_by_priority():
    ordered, _ = sequence([_t("a", 0.3), _t("b", 1.0), _t("c", 0.6)], {}, set(), NAMES)
    assert [s.skill_id for s in ordered] == ["b", "c", "a"]


def test_cycle_is_broken_at_lowest_priority_skill():
    # a needs b, b needs c, c needs a: a cycle in the data must not crash the plan.
    prereqs = {"a": ["b"], "b": ["c"], "c": ["a"]}
    ordered, dropped = sequence([_t("a", 0.9), _t("b", 0.5), _t("c", 0.2)], prereqs, set(), NAMES)
    assert dropped == [("b", "c")]  # the dependency on c (lowest priority) is dropped
    assert [s.skill_id for s in ordered] == ["b", "a", "c"]  # c no longer holds anyone back


def test_weeks_from_hours():
    def res(hours):
        r = Resource("r", "t", "d", "u", "course", "s", (), (), hours)
        return type("S", (), {"resource": r})()

    assert weeks_for([], 8) == 2  # no resources: default estimate
    assert weeks_for([res(None)], 8) == 2
    assert weeks_for([res(4)], 8) == 1
    assert weeks_for([res(12), res(10)], 8) == 3


# ---------- relevance ----------

def test_relevance_keeps_good_resources_and_drops_irrelevant(skill_dictionary, embedding_service, seed_resources):
    extra = [
        Resource("lr_cooking", "Cooking pasta at home", "Boil water, add salt and cook pasta for ten minutes.",
                 "https://example.com/pasta", "tutorial", "Example", ("cooking",), (), 2),
        Resource("lr_title_only", "Python", "", "https://example.com/py", "tutorial", "Example", (), (), 1),
    ]
    scorer = RelevanceScorer(seed_resources + extra, skill_dictionary, embedding_service, SCORING)
    assert "lr_title_only" not in {r.resource_id for r in scorer.resources}  # can't be assessed

    best = scorer.best_for("sk_python")
    assert 1 <= len(best) <= SCORING.MAX_RESOURCES
    assert all(b.relevance >= SCORING.RELEVANCE_THRESHOLD for b in best)
    assert [b.relevance for b in best] == sorted((b.relevance for b in best), reverse=True)
    assert all("sk_python" in b.resource.skills for b in best)

    cooking_index = next(i for i, r in enumerate(scorer.resources) if r.resource_id == "lr_cooking")
    assert scorer.score("sk_python", cooking_index).relevance < SCORING.RELEVANCE_THRESHOLD


def test_skill_without_resources_gets_none(skill_dictionary, embedding_service, seed_resources):
    scorer = RelevanceScorer(seed_resources, skill_dictionary, embedding_service, SCORING)
    assert scorer.best_for("sk_ruby") == []  # no Ruby resource, none close enough


# ---------- API ----------

def _path(client, pid, role_id="role_ml_engineer", token=None):
    return client.post(f"/api/profiles/{pid}/learning-path", json={"role_id": role_id},
                       headers=auth(token) if token else auth())


def _analyse_strong(client, pid):
    pdf = (FIXTURES / "strong.pdf").read_bytes()
    client.post(f"/api/profiles/{pid}/resume", files={"file": ("strong.pdf", pdf, "application/pdf")}, headers=auth())
    assert client.post(f"/api/profiles/{pid}/resume/analysis", headers=auth()).status_code == 200


def test_learning_path_for_strong_resume(live_client, db, skill_dictionary, profile_id):
    _analyse_strong(live_client, profile_id)

    started = time.perf_counter()
    res = _path(live_client, profile_id)
    assert time.perf_counter() - started < 15  # NFR-P06
    assert res.status_code == 200, res.text
    path = res.json()

    assert path["role_id"] == "role_ml_engineer" and path["role_title"] == "Machine Learning Engineer"
    steps = path["steps"]
    assert steps and [s["step_order"] for s in steps] == list(range(1, len(steps) + 1))
    assert path["total_estimated_weeks"] == sum(s["estimated_duration_weeks"] for s in steps)

    # plan check: every step's prerequisites (that are also steps) come earlier
    order = {s["skill_id"]: s["step_order"] for s in steps}
    for s in steps:
        for req in skill_dictionary.prerequisites.get(s["skill_id"], []):
            if req in order:
                assert order[req] < s["step_order"], (req, s["skill_id"])

    # skills the user has are not in the plan
    assert not {"sk_python", "sk_numpy", "sk_machine_learning"} & set(order)

    for s in steps:
        assert s["reason"]
        if s["no_resources_found"]:
            assert s["resources"] == []
        for r in s["resources"]:
            assert r["relevance_score"] >= SCORING.RELEVANCE_THRESHOLD
            assert r["url"].startswith("https://")
        assert len(s["resources"]) <= SCORING.MAX_RESOURCES
        if s["added_as_prerequisite"]:
            assert s["prerequisite_for"]

    saved = db.get(LearningPath, path["path_id"])
    assert len(saved.steps) == len(steps)
    assert db.query(StepResource).count() == sum(len(s["resources"]) for s in steps)


def test_prerequisite_step_for_a_new_user(live_client, profile_id):
    """With only Docker, a Kubernetes gap needs Linux first (Docker and Kubernetes both require it)."""
    live_client.put(f"/api/profiles/{profile_id}/skills", json={"skills": [{"skill_name": "Docker"}]}, headers=auth())
    steps = _path(live_client, profile_id, "role_cloud_devops").json()["steps"]
    order = {s["skill_id"]: s for s in steps}
    assert order["sk_linux"]["step_order"] < order["sk_kubernetes"]["step_order"]
    assert order["sk_networking"]["step_order"] < order["sk_aws"]["step_order"]


def test_report_is_reused_until_skills_change(live_client, db, profile_id):
    first = _path(live_client, profile_id, "role_data_scientist").json()
    second = _path(live_client, profile_id, "role_data_scientist").json()
    assert first["report_id"] == second["report_id"]

    live_client.put(f"/api/profiles/{profile_id}/skills", json={"skills": [{"skill_name": "Pandas"}]}, headers=auth())
    third = _path(live_client, profile_id, "role_data_scientist").json()
    assert third["report_id"] != first["report_id"]
    assert "sk_pandas" not in {s["skill_id"] for s in third["steps"]}


def test_step_without_resources_is_flagged(live_client, db, profile_id):
    db.add(CareerRole(role_id="role_test_ruby", title="Ruby Developer", category="Test", description="test"))
    db.flush()
    db.add(RoleSkill(role_id="role_test_ruby", skill_id="sk_ruby", importance_level="required"))
    db.commit()
    [step] = _path(live_client, profile_id, "role_test_ruby").json()["steps"]
    assert step["skill_name"] == "Ruby"
    assert step["no_resources_found"] is True and step["resources"] == []
    assert step["estimated_duration_weeks"] == 2


def test_no_gaps_means_no_steps(live_client, db, profile_id):
    db.add(CareerRole(role_id="role_test_py", title="Python Dev", category="Test", description="test"))
    db.flush()
    db.add(RoleSkill(role_id="role_test_py", skill_id="sk_python", importance_level="required"))
    db.commit()
    live_client.put(f"/api/profiles/{profile_id}/skills", json={"skills": [{"skill_name": "Python"}]}, headers=auth())
    path = _path(live_client, profile_id, "role_test_py").json()
    assert path["steps"] == [] and path["total_estimated_weeks"] == 0


def test_errors(live_client, client, profile_id):
    assert _path(live_client, profile_id, "role_astronaut").status_code == 404
    assert _path(live_client, profile_id, token=TOKEN_B).status_code == 404


def test_learning_path_needs_models(client, seeded, profile_id):
    res = _path(client, profile_id)
    assert res.status_code == 503 and "starting up" in res.json()["detail"]
