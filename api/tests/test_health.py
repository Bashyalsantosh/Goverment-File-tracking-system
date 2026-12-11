from unittest.mock import MagicMock, Mock

from fastapi.testclient import TestClient
from sqlalchemy.orm import configure_mappers

from app import main
from app.db.base import Base


client = TestClient(main.app)


def mock_database_connection(monkeypatch):
    connection = MagicMock()
    context_manager = MagicMock()
    context_manager.__enter__.return_value = connection

    connect_mock = Mock(return_value=context_manager)
    monkeypatch.setattr(main.engine, "connect", connect_mock)

    return connect_mock, connection


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "application": main.settings.app_name,
        "status": "running",
        "environment": main.settings.app_env,
    }


def test_liveness_endpoint():
    response = client.get(
        f"{main.settings.api_v1_prefix}/health/live"
    )

    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_readiness_when_dependencies_are_available(monkeypatch):
    connect_mock, connection = mock_database_connection(monkeypatch)
    redis_client = MagicMock()
    redis_factory = Mock(return_value=redis_client)

    monkeypatch.setattr(main.Redis, "from_url", redis_factory)

    response = client.get(
        f"{main.settings.api_v1_prefix}/health/ready"
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "database": "connected",
        "redis": "connected",
    }

    connect_mock.assert_called_once()
    connection.execute.assert_called_once()
    redis_factory.assert_called_once_with(
        main.settings.redis_url,
        socket_connect_timeout=2,
    )
    redis_client.ping.assert_called_once()
    redis_client.close.assert_called_once()


def test_readiness_when_database_is_unavailable(monkeypatch):
    connect_mock = Mock(
        side_effect=RuntimeError("Database unavailable")
    )
    redis_factory = Mock()

    monkeypatch.setattr(main.engine, "connect", connect_mock)
    monkeypatch.setattr(main.Redis, "from_url", redis_factory)

    response = client.get(
        f"{main.settings.api_v1_prefix}/health/ready"
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "A required dependency is unavailable"
    )

    connect_mock.assert_called_once()
    redis_factory.assert_not_called()


def test_readiness_when_redis_is_unavailable(monkeypatch):
    mock_database_connection(monkeypatch)

    redis_client = MagicMock()
    redis_client.ping.side_effect = RuntimeError("Redis unavailable")
    redis_factory = Mock(return_value=redis_client)

    monkeypatch.setattr(main.Redis, "from_url", redis_factory)

    response = client.get(
        f"{main.settings.api_v1_prefix}/health/ready"
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "A required dependency is unavailable"
    )

    redis_client.ping.assert_called_once()
    redis_client.close.assert_called_once()


def test_sqlalchemy_orm_mappers_and_tables():
    configure_mappers()

    expected_tables = {
        "organizations",
        "positions",
        "user_position_assignments",
        "users",
        "roles",
        "permissions",
        "user_roles",
        "role_permissions",
        "audit_events",
        "refresh_tokens",
    }

    assert set(Base.metadata.tables.keys()) == expected_tables
