"""Phase 1: profile endpoints, ownership by account (NFR-S12) and data deletion (FR-08)."""

from pathlib import Path

from app.config import get_settings
from tests.conftest import TOKEN_A, TOKEN_B, auth


def test_create_profile_returns_profile_without_token_hash(client):
    res = client.post("/api/profiles", json={"career_goal": "Data Scientist"}, headers=auth())
    assert res.status_code == 201
    body = res.json()
    assert body["profile_id"].startswith("prof_")
    assert body["career_goal"] == "Data Scientist"
    assert body["academic_background"] == ""
    assert body["interests"] == []
    assert body["account_id"] == "acc_test_a"
    assert body["created_at"].endswith("Z")


def test_create_profile_without_body(client):
    res = client.post("/api/profiles", headers=auth())
    assert res.status_code == 201


def test_missing_or_bad_token_is_rejected(client):
    assert client.post("/api/profiles", json={}).status_code == 401
    res = client.post("/api/profiles", json={}, headers={"X-Session-Token": "short"})
    assert res.status_code == 401
    assert isinstance(res.json()["detail"], str)


def test_unknown_token_is_rejected(client):
    res = client.post("/api/profiles", json={}, headers=auth("sf_auth_not-a-real-login-123"))
    assert res.status_code == 401
    assert "log in" in res.json()["detail"]


def test_bearer_header_alone_is_accepted(client):
    res = client.post("/api/profiles", json={}, headers={"Authorization": f"Bearer {TOKEN_A}"})
    assert res.status_code == 201
    pid = res.json()["profile_id"]
    assert client.get(f"/api/profiles/{pid}", headers={"X-Session-Token": TOKEN_A}).status_code == 200


def test_one_profile_per_account(client, profile_id):
    assert client.post("/api/profiles", json={}, headers=auth()).status_code == 409


def test_get_profile_bundle(client, profile_id):
    res = client.get(f"/api/profiles/{profile_id}", headers=auth())
    assert res.status_code == 200
    body = res.json()
    assert set(body) == {"profile", "education", "experience", "projects", "skills"}
    assert body["profile"]["profile_id"] == profile_id
    assert body["education"] == body["experience"] == body["projects"] == body["skills"] == []


def test_update_profile(client, profile_id):
    res = client.put(
        f"/api/profiles/{profile_id}",
        json={
            "career_goal": "  Machine Learning Engineer ",
            "interests": ["AI", "Cloud"],
            "profile_id": "prof_hacked",  # ignored
            "account_id": "acc_test_b",  # ignored
        },
        headers=auth(),
    )
    assert res.status_code == 200
    body = res.json()
    assert body["profile_id"] == profile_id
    assert body["career_goal"] == "Machine Learning Engineer"
    assert body["interests"] == ["AI", "Cloud"]
    # untouched field stays
    assert body["academic_background"] == ""


def test_update_profile_invalid_input_gives_plain_400(client, profile_id):
    res = client.put(f"/api/profiles/{profile_id}", json={"career_goal": "x" * 201}, headers=auth())
    assert res.status_code == 400
    assert isinstance(res.json()["detail"], str)
    assert "career_goal" in res.json()["detail"]


def test_wrong_token_gets_404_everywhere(client, profile_id):
    other = auth(TOKEN_B)
    assert client.get(f"/api/profiles/{profile_id}", headers=other).status_code == 404
    assert client.put(f"/api/profiles/{profile_id}", json={"career_goal": "x"}, headers=other).status_code == 404
    assert client.get(f"/api/profiles/{profile_id}/skills", headers=other).status_code == 404
    assert client.put(f"/api/profiles/{profile_id}/skills", json={"skills": []}, headers=other).status_code == 404
    assert client.delete(f"/api/profiles/{profile_id}", headers=other).status_code == 404
    # still there for the owner
    assert client.get(f"/api/profiles/{profile_id}", headers=auth()).status_code == 200


def test_unknown_profile_is_404(client):
    res = client.get("/api/profiles/prof_doesnotexist", headers=auth())
    assert res.status_code == 404
    assert res.json() == {"detail": "Profile not found."}


def test_delete_profile_removes_rows_and_files(client, profile_id):
    upload_dir = Path(get_settings().upload_dir) / profile_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    (upload_dir / "resume.pdf").write_bytes(b"%PDF-1.4 test")
    client.put(f"/api/profiles/{profile_id}/skills", json={"skills": [{"skill_name": "Python"}]}, headers=auth())

    res = client.delete(f"/api/profiles/{profile_id}", headers=auth())
    assert res.status_code == 200
    assert res.json()["success"] is True
    assert not upload_dir.exists()
    assert client.get(f"/api/profiles/{profile_id}", headers=auth()).status_code == 404


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "models_loaded": False, "models_status": "off"}


def test_cors_preflight_allows_frontend(client):
    res = client.options(
        "/api/profiles",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "X-Session-Token, Authorization, Content-Type",
        },
    )
    assert res.status_code == 200
    assert res.headers["access-control-allow-origin"] == "http://localhost:5173"
