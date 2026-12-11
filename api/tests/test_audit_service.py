import pytest
from unittest.mock import MagicMock

from app.services import audit_service


def test_record_event_adds_to_session():
    db = MagicMock()
    event = audit_service.record_event(
        db, audit_service.LOGIN_SUCCESS, metadata={"reason": "ok"}
    )
    db.add.assert_called_once_with(event)
    assert event.event_type == "LOGIN_SUCCESS"


@pytest.mark.parametrize("key", ["password", "Refresh_Token", "password_hash"])
def test_record_event_rejects_secrets_in_metadata(key):
    with pytest.raises(ValueError):
        audit_service.record_event(
            MagicMock(), audit_service.LOGIN_FAILED, metadata={key: "x"}
        )
