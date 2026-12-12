from app.core.config import settings
from tests.test_users_api import PASSWORD, headers, make_user

def login(client, user, password=PASSWORD):
    return client.post("/api/v1/auth/login",
                       json={"username": user.username, "password": password})

def test_me_updates_last_login(auth_client, db_session):
    user = make_user(db_session)
    assert login(auth_client, user).status_code == 200
    db_session.refresh(user)
    assert user.last_login_at is not None
    me = auth_client.get("/api/v1/auth/me", headers=headers(user))
    assert me.status_code == 200
    assert "password_hash" not in me.text

def test_expired_access_token_rejected(auth_client, db_session, monkeypatch):
    user = make_user(db_session)
    monkeypatch.setattr(settings, "access_token_minutes", -1)
    response = auth_client.get("/api/v1/auth/me", headers=headers(user))
    assert response.status_code == 401

def test_refresh_reuse_and_logout(auth_client, db_session):
    user = make_user(db_session)
    first = login(auth_client, user).json()["data"]["refresh_token"]

    def refresh(token):
        return auth_client.post("/api/v1/auth/refresh", json={"refresh_token": token})

    second = refresh(first).json()["data"]["refresh_token"]
    assert refresh(first).status_code == 401
    assert refresh(second).status_code == 401
    third = login(auth_client, user).json()["data"]["refresh_token"]
    out = auth_client.post("/api/v1/auth/logout", json={"refresh_token": third})
    assert out.status_code == 200
    assert refresh(third).status_code == 401

def test_account_locks_after_failures(auth_client, db_session):
    user = make_user(db_session)
    for _ in range(settings.max_failed_logins):
        assert login(auth_client, user, "wrong-password").status_code == 401
    assert login(auth_client, user).status_code == 423
