from uuid import UUID

from sqlalchemy.orm import Session

from app.models.audit import AuditEvent

# --- Authentication घटना ---
LOGIN_SUCCESS = "LOGIN_SUCCESS"
LOGIN_FAILED = "LOGIN_FAILED"
ACCOUNT_LOCKED = "ACCOUNT_LOCKED"
LOGOUT = "LOGOUT"
TOKEN_REUSE_DETECTED = "TOKEN_REUSE_DETECTED"
PASSWORD_CHANGED = "PASSWORD_CHANGED"
PASSWORD_RESET_BY_ADMIN = "PASSWORD_RESET_BY_ADMIN"
USER_CREATED = "USER_CREATED"
USER_UPDATED = "USER_UPDATED"
USER_ACTIVATED = "USER_ACTIVATED"
USER_DEACTIVATED = "USER_DEACTIVATED"
USER_UNLOCKED = "USER_UNLOCKED"

# यी key कहिल्यै metadata मा नराखिने (सुरक्षाका लागि दोहोरो जाँच)
_FORBIDDEN_KEYS = {"password", "new_password", "old_password",
                   "temporary_password", "password_hash",
                   "token", "access_token", "refresh_token"}


def record_event(
    db: Session,
    event_type: str,
    *,
    actor_user_id: UUID | None = None,
    file_id: UUID | None = None,
    metadata: dict | None = None,
    source_ip: str | None = None,
    correlation_id: UUID | None = None,
) -> AuditEvent:
    """घटना session मा थप्छ। commit caller को जिम्मा हो, ताकि मुख्य
    कामसँग एउटै transaction मा बसोस्।"""
    if metadata and _FORBIDDEN_KEYS & {k.lower() for k in metadata}:
        raise ValueError("audit metadata मा password वा token राख्न मिल्दैन")

    event = AuditEvent(
        event_type=event_type,
        actor_user_id=actor_user_id,
        file_id=file_id,
        event_metadata=metadata,
        source_ip=source_ip,
        correlation_id=correlation_id,
    )
    db.add(event)
    return event
