import asyncio
from unittest.mock import MagicMock, patch

import httpx
import pytest
from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.db.dependencies import get_db


def test_get_db_yields_session_and_closes():
    mock_session = MagicMock()

    with patch(
        "app.db.dependencies.SessionLocal",
        return_value=mock_session,
    ):
        generator = get_db()
        session = next(generator)

        assert session is mock_session

        with pytest.raises(StopIteration):
            next(generator)

        mock_session.rollback.assert_not_called()
        mock_session.close.assert_called_once()


def test_get_db_rolls_back_and_closes_on_exception():
    mock_session = MagicMock()

    with patch(
        "app.db.dependencies.SessionLocal",
        return_value=mock_session,
    ):
        generator = get_db()
        session = next(generator)

        assert session is mock_session

        with pytest.raises(RuntimeError, match="Database operation failed"):
            generator.throw(RuntimeError("Database operation failed"))

        mock_session.rollback.assert_called_once()
        mock_session.close.assert_called_once()


def test_fastapi_uses_separate_sessions_for_separate_requests():
    session_a = MagicMock()
    session_b = MagicMock()
    app = FastAPI()

    def endpoint(db: Session = Depends(get_db)):
        return {"session_id": id(db)}

    app.get("/first")(endpoint)
    app.get("/second")(endpoint)

    async def make_requests():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            first = await client.get("/first")
            second = await client.get("/second")
            return first, second

    with patch(
        "app.db.dependencies.SessionLocal",
        side_effect=[session_a, session_b],
    ) as session_factory:
        first, second = asyncio.run(make_requests())

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["session_id"] == id(session_a)
    assert second.json()["session_id"] == id(session_b)
    assert session_a is not session_b

    assert session_factory.call_count == 2
    session_a.close.assert_called_once()
    session_b.close.assert_called_once()
    session_a.rollback.assert_not_called()
    session_b.rollback.assert_not_called()

def test_fastapi_reuses_dependency_within_same_request():
    mock_session = MagicMock()
    app = FastAPI()

    @app.get("/reuse")
    def reuse(
        db1: Session = Depends(get_db),
        db2: Session = Depends(get_db),
    ):
        return {"same_session": db1 is db2}

    async def make_request():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            return await client.get("/reuse")

    with patch(
        "app.db.dependencies.SessionLocal",
        return_value=mock_session,
    ) as session_factory:
        response = asyncio.run(make_request())

    assert response.status_code == 200
    assert response.json() == {"same_session": True}
    session_factory.assert_called_once()
    mock_session.close.assert_called_once()
