
import pytest

from app.core import security
from app.core.config import settings
from app.models.identity import RefreshToken, User


TEST_PASSWORD = "Correct-Test-Password-123!"


@pytest.fixture
def active_user(db_session):
    user = User(
        username="test.admin",
        full_name="Test Administrator",
        password_hash=security.hash_password(TEST_PASSWORD),
        account_status="ACTIVE",
        failed_login_count=0,
        must_change_password=False,
    )
    db_session.add(user)
    db_session.flush()
    return user


def auth_url(path: str) -> str:
    return f"{settings.api_v1_prefix}/auth/{path}"


def test_login_success(auth_client, active_user):
    response = auth_client.post(
        auth_url("login"),
        json={
            "username": active_user.username,
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 200

    body = response.json()
    assert body["success"] is True
    assert body["message"] == "Login successful"

    data = body["data"]
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0
    assert data["must_change_password"] is False

    assert data["access_token"] != data["refresh_token"]


def test_login_rejects_wrong_password(auth_client, active_user):
    response = auth_client.post(
        auth_url("login"),
        json={
            "username": active_user.username,
            "password": "Wrong-Password-123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_rejects_unknown_username(auth_client):
    response = auth_client.post(
        auth_url("login"),
        json={
            "username": "unknown.user",
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_rejects_inactive_user(auth_client, db_session):
    user = User(
        username="inactive.user",
        full_name="Inactive User",
        password_hash=security.hash_password(TEST_PASSWORD),
        account_status="INACTIVE",
        failed_login_count=0,
        must_change_password=False,
    )
    db_session.add(user)
    db_session.flush()

    response = auth_client.post(
        auth_url("login"),
        json={
            "username": user.username,
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_rejects_missing_password(auth_client):
    response = auth_client.post(
        auth_url("login"),
        json={"username": "test.admin"},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


NEW_PASSWORD = "New-Strong-Password-456!"


def _login_for_password_change(auth_client, username, password=TEST_PASSWORD):
    response = auth_client.post(
        auth_url("login"),
        json={"username": username, "password": password},
    )
    assert response.status_code == 200
    return response.json()["data"]


def test_change_password_success_revokes_all_refresh_tokens(
    auth_client, active_user, db_session
):
    # एउटै user का दुईवटा छुट्टाछुट्टै login sessions बनाउने।
    first_login = _login_for_password_change(
        auth_client, active_user.username
    )
    second_login = _login_for_password_change(
        auth_client, active_user.username
    )

    response = auth_client.post(
        auth_url("change-password"),
        headers={
            "Authorization": f"Bearer {first_login['access_token']}"
        },
        json={
            "old_password": TEST_PASSWORD,
            "new_password": NEW_PASSWORD,
        },
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"]["status"] == "password_changed"

    # Database मा password परिवर्तन persist भएको पुष्टि।
    db_session.refresh(active_user)
    assert security.verify_password(
        NEW_PASSWORD, active_user.password_hash
    )
    assert active_user.must_change_password is False
    assert active_user.password_changed_at is not None

    # दुवै पुराना refresh-token sessions revoke भएको पुष्टि।
    tokens = (
        db_session.query(RefreshToken)
        .filter(RefreshToken.user_id == active_user.id)
        .all()
    )

    assert len(tokens) == 2
    assert all(token.revoked_at is not None for token in tokens)

    # पुरानो password अब स्वीकार हुनु हुँदैन।
    old_login = auth_client.post(
        auth_url("login"),
        json={
            "username": active_user.username,
            "password": TEST_PASSWORD,
        },
    )
    assert old_login.status_code == 401

    # नयाँ password बाट login सफल हुनुपर्छ।
    new_login = auth_client.post(
        auth_url("login"),
        json={
            "username": active_user.username,
            "password": NEW_PASSWORD,
        },
    )
    assert new_login.status_code == 200


def test_change_password_rejects_wrong_old_password(
    auth_client, active_user, db_session
):
    login_data = _login_for_password_change(
        auth_client, active_user.username
    )

    response = auth_client.post(
        auth_url("change-password"),
        headers={
            "Authorization": f"Bearer {login_data['access_token']}"
        },
        json={
            "old_password": "Wrong-Old-Password-123!",
            "new_password": NEW_PASSWORD,
        },
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_PASSWORD"

    db_session.refresh(active_user)
    assert security.verify_password(
        TEST_PASSWORD, active_user.password_hash
    )

    token = (
        db_session.query(RefreshToken)
        .filter(RefreshToken.user_id == active_user.id)
        .one()
    )
    assert token.revoked_at is None


def test_change_password_rejects_password_reuse(
    auth_client, active_user, db_session
):
    login_data = _login_for_password_change(
        auth_client, active_user.username
    )

    response = auth_client.post(
        auth_url("change-password"),
        headers={
            "Authorization": f"Bearer {login_data['access_token']}"
        },
        json={
            "old_password": TEST_PASSWORD,
            "new_password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "PASSWORD_REUSE"

    db_session.refresh(active_user)
    assert security.verify_password(
        TEST_PASSWORD, active_user.password_hash
    )


def test_change_password_requires_authentication(auth_client, active_user):
    response = auth_client.post(
        auth_url("change-password"),
        json={
            "old_password": TEST_PASSWORD,
            "new_password": NEW_PASSWORD,
        },
    )

    assert response.status_code == 401
