"""Accounts and login (FR-02, UC-13, NFR-S12): sign up, log in, log out, me, delete account."""

from datetime import timedelta
from pathlib import Path

from sqlalchemy import select

from app.config import get_settings
from app.ids import utcnow
from app.models import AuthSession, Profile, UserAccount
from app.passwords import hash_password, verify_password
from tests.conftest import auth

NEW = {"name": "  Sara   Khan ", "email": " Sara@Example.com ", "password": "goodpass1", "remember_me": True}


def _register(client, **changes):
    return client.post("/api/auth/register", json={**NEW, **changes})


def _login(client, email="sara@example.com", password="goodpass1", remember_me=True):
    return client.post("/api/auth/login", json={"email": email, "password": password, "remember_me": remember_me})


def test_password_hash_is_salted_and_verifies():
    a, b = hash_password("goodpass1"), hash_password("goodpass1")
    assert a != b and a.startswith("scrypt$") and "goodpass1" not in a
    assert verify_password("goodpass1", a)
    assert not verify_password("goodpass2", a)
    assert not verify_password("goodpass1", "!")


def test_register_creates_account_profile_and_login(client, db):
    res = _register(client)
    assert res.status_code == 201, res.text
    body = res.json()
    assert set(body) == {"token", "expires_at", "account", "profile_id"}
    assert body["account"]["name"] == "Sara Khan"
    assert body["account"]["email"] == "sara@example.com"
    assert "password" not in str(body["account"]).lower()
    assert body["expires_at"].endswith("Z")

    account = db.scalar(select(UserAccount).where(UserAccount.email == "sara@example.com"))
    assert account.password_hash.startswith("scrypt$") and "goodpass1" not in account.password_hash
    session = db.scalar(select(AuthSession).where(AuthSession.account_id == account.account_id))
    assert session.token_hash != body["token"]  # only the hash is stored

    profile = client.get(f"/api/profiles/{body['profile_id']}", headers=auth(body["token"]))
    assert profile.status_code == 200
    assert profile.json()["profile"]["account_id"] == account.account_id


def test_register_rejects_duplicate_email_case_insensitive(client):
    assert _register(client).status_code == 201
    res = _register(client, email="SARA@example.com")
    assert res.status_code == 409
    assert "already exists" in res.json()["detail"]


def test_register_validation_messages_are_plain(client):
    cases = [
        ({"name": "   "}, "name"),
        ({"email": "not-an-email"}, "valid email"),
        ({"password": "short1"}, "at least 8"),
        ({"password": "onlyletters"}, "letter and a number"),
        ({"password": "12345678"}, "letter and a number"),
    ]
    for change, phrase in cases:
        res = _register(client, **change)
        assert res.status_code == 400, change
        assert phrase in res.json()["detail"], res.json()


def test_login_and_wrong_password_give_same_message_as_unknown_email(client):
    _register(client)
    ok = _login(client, email="  SARA@example.com")
    assert ok.status_code == 200
    assert ok.json()["profile_id"] == client.get("/api/auth/me", headers=auth(ok.json()["token"])).json()["profile_id"]

    wrong = _login(client, password="badpass99")
    unknown = _login(client, email="nobody@example.com")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json() == {"detail": "The email or password is incorrect."}


def test_each_login_is_a_separate_session(client):
    first = _register(client).json()["token"]
    second = _login(client).json()["token"]
    assert first != second
    assert client.get("/api/auth/me", headers=auth(first)).status_code == 200
    assert client.get("/api/auth/me", headers=auth(second)).status_code == 200


def test_session_length_follows_remember_me(client, db):
    _register(client)
    _login(client, remember_me=False)
    sessions = db.scalars(select(AuthSession).join(UserAccount).where(UserAccount.email == "sara@example.com")).all()
    lengths = sorted((s.expires_at - s.created_at) for s in sessions)
    settings = get_settings()
    assert lengths == [timedelta(hours=settings.session_hours), timedelta(days=settings.session_days_remember)]


def test_logout_ends_the_session(client):
    token = _register(client).json()["token"]
    res = client.post("/api/auth/logout", headers=auth(token))
    assert res.status_code == 200
    me = client.get("/api/auth/me", headers=auth(token))
    assert me.status_code == 401
    assert "log in again" in me.json()["detail"]


def test_expired_session_is_rejected_and_removed(client, db):
    body = _register(client).json()
    session = db.scalar(select(AuthSession).join(UserAccount).where(UserAccount.email == "sara@example.com"))
    session_id = session.session_id
    session.expires_at = utcnow() - timedelta(minutes=1)
    db.commit()
    assert client.get("/api/auth/me", headers=auth(body["token"])).status_code == 401
    assert client.get(f"/api/profiles/{body['profile_id']}", headers=auth(body["token"])).status_code == 401
    db.expire_all()
    assert db.scalar(select(AuthSession).where(AuthSession.session_id == session_id)) is None


def test_missing_token_on_me_is_401(client):
    assert client.get("/api/auth/me").status_code == 401


def test_too_many_wrong_passwords_blocks_for_a_while(client):
    _register(client)
    limit = get_settings().login_max_failures
    for _ in range(limit):
        assert _login(client, password="badpass99").status_code == 401
    blocked = _login(client)  # even the right password waits
    assert blocked.status_code == 429
    assert "wait a few minutes" in blocked.json()["detail"]
    # another email is not affected
    assert _login(client, email="other@example.com").status_code == 401


def test_me_recreates_profile_after_data_deleted(client):
    body = _register(client).json()
    token, old_pid = body["token"], body["profile_id"]
    assert client.delete(f"/api/profiles/{old_pid}", headers=auth(token)).status_code == 200
    me = client.get("/api/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["profile_id"] != old_pid
    assert client.get(f"/api/profiles/{me.json()['profile_id']}", headers=auth(token)).status_code == 200


def test_delete_account_removes_everything(client, db):
    body = _register(client).json()
    token, pid = body["token"], body["profile_id"]
    client.put(f"/api/profiles/{pid}/skills", json={"skills": [{"skill_name": "Python"}]}, headers=auth(token))
    upload_dir = Path(get_settings().upload_dir) / pid
    upload_dir.mkdir(parents=True, exist_ok=True)
    (upload_dir / "resume.pdf").write_bytes(b"%PDF-1.4 test")

    res = client.delete("/api/auth/account", headers=auth(token))
    assert res.status_code == 200 and res.json()["success"] is True
    assert not upload_dir.exists()
    db.expire_all()
    assert db.scalar(select(UserAccount).where(UserAccount.email == "sara@example.com")) is None
    assert db.get(Profile, pid) is None
    assert client.get("/api/auth/me", headers=auth(token)).status_code == 401
    assert _login(client).status_code == 401
    # the email can be used again
    assert _register(client).status_code == 201


def test_another_account_cannot_see_my_profile(client):
    mine = _register(client).json()
    theirs = _register(client, email="ali@example.com").json()
    assert client.get(f"/api/profiles/{mine['profile_id']}", headers=auth(theirs["token"])).status_code == 404
    assert client.get(f"/api/profiles/{mine['profile_id']}", headers=auth(mine["token"])).status_code == 200


# ---------- guest accounts (start without signing up, upgrade later) ----------

def _guest(client, remember_me=True):
    res = client.post("/api/auth/guest", json={"remember_me": remember_me})
    assert res.status_code == 201, res.text
    return res.json()


def test_guest_gets_account_profile_and_token(client, db):
    body = _guest(client)
    assert body["account"]["is_guest"] is True
    assert body["account"]["email"] is None
    me = client.get("/api/auth/me", headers=auth(body["token"]))
    assert me.status_code == 200 and me.json()["profile_id"] == body["profile_id"]
    assert client.get(f"/api/profiles/{body['profile_id']}", headers=auth(body["token"])).status_code == 200
    # two guests are two separate accounts (NULL emails don't clash)
    other = _guest(client)
    assert other["profile_id"] != body["profile_id"]
    assert client.get(f"/api/profiles/{body['profile_id']}", headers=auth(other["token"])).status_code == 404


def test_guest_body_is_optional(client):
    assert client.post("/api/auth/guest").status_code == 201


def test_upgrade_keeps_profile_and_data(client, db):
    g = _guest(client)
    pid, old_token = g["profile_id"], g["token"]
    client.put(f"/api/profiles/{pid}", json={"career_goal": "Data Scientist"}, headers=auth(old_token))

    res = client.post("/api/auth/upgrade", json=NEW, headers=auth(old_token))
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["profile_id"] == pid
    assert body["account"]["account_id"] == g["account"]["account_id"]
    assert body["account"]["is_guest"] is False and body["account"]["email"] == "sara@example.com"
    # the guest token ends; the new one works and the data is still there
    assert client.get("/api/auth/me", headers=auth(old_token)).status_code == 401
    prof = client.get(f"/api/profiles/{pid}", headers=auth(body["token"]))
    assert prof.json()["profile"]["career_goal"] == "Data Scientist"
    # and the person can now log in with the password
    assert _login(client).status_code == 200


def test_upgrade_checks_fields_and_email(client):
    assert _register(client).status_code == 201  # sara@example.com taken
    g = _guest(client)
    assert client.post("/api/auth/upgrade", json=NEW, headers=auth(g["token"])).status_code == 409
    weak = client.post("/api/auth/upgrade", json={**NEW, "email": "new@example.com", "password": "short"}, headers=auth(g["token"]))
    assert weak.status_code == 400
    assert client.get("/api/auth/me", headers=auth(g["token"])).json()["account"]["is_guest"] is True


def test_upgrade_needs_a_guest_login(client):
    member = _register(client).json()
    res = client.post("/api/auth/upgrade", json={**NEW, "email": "x@example.com"}, headers=auth(member["token"]))
    assert res.status_code == 400 and res.json()["detail"] == "This account already has a login."
    assert client.post("/api/auth/upgrade", json=NEW).status_code == 401


def test_guest_cannot_log_in_with_a_password(client):
    _guest(client)
    assert _login(client, email="", password="!").status_code in (400, 401)
    assert _login(client, email="guest", password="!").status_code == 401


def test_guest_can_delete_account(client, db):
    g = _guest(client)
    assert client.delete("/api/auth/account", headers=auth(g["token"])).status_code == 200
    assert db.get(Profile, g["profile_id"]) is None
