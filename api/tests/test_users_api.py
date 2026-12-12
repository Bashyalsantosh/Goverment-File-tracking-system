from uuid import uuid4
from app.core import security
from app.models.identity import Permission, Role, RolePermission, User, UserRole

PASSWORD = "Str0ng-Temp-Pass!2026"

def make_user(db, permissions=()):
    user = User(username=f"u-{uuid4().hex[:10]}", full_name="Test",
                password_hash=security.hash_password(PASSWORD),
                account_status="ACTIVE", must_change_password=False)
    db.add(user)
    db.flush()
    if permissions:
        role = Role(name=f"r-{uuid4().hex[:10]}")
        db.add(role)
        db.flush()
        db.add(UserRole(user_id=user.id, role_id=role.id))
        for code in permissions:
            perm = db.query(Permission).filter_by(code=code).one_or_none()
            if perm is None:
                perm = Permission(code=code)
                db.add(perm)
                db.flush()
            db.add(RolePermission(role_id=role.id, permission_id=perm.id))
    db.flush()
    return user

def headers(user):
    token, _ = security.create_access_token(user.id)
    return {"Authorization": f"Bearer {token}"}

def test_user_lifecycle(auth_client, db_session):
    h = headers(make_user(db_session, ("user.read", "user.manage")))
    body = {"username": f"n-{uuid4().hex[:8]}", "full_name": "New",
            "temporary_password": PASSWORD}
    created = auth_client.post("/api/v1/users", json=body, headers=h)
    assert created.status_code == 201
    assert "password_hash" not in created.text
    assert auth_client.post("/api/v1/users", json=body, headers=h).status_code == 409
    url = f"/api/v1/users/{created.json()['data']['id']}"
    changed = auth_client.patch(url, json={"full_name": "Changed"}, headers=h)
    assert changed.json()["data"]["full_name"] == "Changed"
    assert auth_client.post(f"{url}/deactivate", headers=h).status_code == 200
    login = {"username": body["username"], "password": PASSWORD}
    assert auth_client.post("/api/v1/auth/login", json=login).status_code == 401
    assert auth_client.post(f"{url}/activate", headers=h).status_code == 200
    reset = auth_client.post(f"{url}/reset-password",
                             json={"temporary_password": PASSWORD + "x"}, headers=h)
    assert reset.status_code == 204
    assert auth_client.get("/api/v1/users", headers=h).status_code == 200

def test_authorization_boundaries(auth_client, db_session):
    admin = make_user(db_session, ("user.read", "user.manage"))
    plain = make_user(db_session)
    assert auth_client.get("/api/v1/users").status_code == 401
    assert auth_client.get("/api/v1/users", headers=headers(plain)).status_code == 403
    own = f"/api/v1/users/{admin.id}/deactivate"
    assert auth_client.post(own, headers=headers(admin)).status_code == 400

def test_page_size_is_bounded(auth_client, db_session):
    h = headers(make_user(db_session, ("user.read",)))
    assert auth_client.get("/api/v1/users?page_size=101", headers=h).status_code == 422
