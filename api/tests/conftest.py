import os
from pathlib import Path

import pytest
from sqlalchemy.engine import make_url


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"
TEST_DATABASE = "gft_oams_test"

env_values = {}

if ENV_FILE.is_file():
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        env_values[key.strip()] = value.strip().strip('"').strip("'")

raw_database_url = (
    env_values.get("DATABASE_URL") or os.environ.get("DATABASE_URL")
)

if not raw_database_url:
    raise RuntimeError("DATABASE_URL is not configured")

source_url = make_url(raw_database_url)

if source_url.database != "gft_oams":
    raise RuntimeError("Unexpected source database; refusing test setup")

test_url = source_url.set(database=TEST_DATABASE)

if ENV_FILE.is_file():
    test_url = test_url.set(host="localhost")

if test_url.database != TEST_DATABASE:
    raise RuntimeError("Unsafe test database configuration")

os.environ["DATABASE_URL"] = test_url.render_as_string(
    hide_password=False
)

os.environ["JWT_SECRET"] = (
    "test-secret-not-for-production-0123456789abcdef"
)


@pytest.fixture
def db_session():
    from sqlalchemy.orm import Session

    from app.db.session import engine

    connection = engine.connect()
    outer_transaction = connection.begin()

    session = Session(
        bind=connection,
        autoflush=False,
        autocommit=False,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session
    finally:
        session.close()

        if outer_transaction.is_active:
            outer_transaction.rollback()

        connection.close()


@pytest.fixture
def auth_client(db_session):
    from fastapi.testclient import TestClient

    from app.db.dependencies import get_db
    from app.main import app

    def override_get_db():
        yield db_session

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(
            app,
            client=("127.0.0.1", 50000),
        ) as test_client:
            yield test_client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override
