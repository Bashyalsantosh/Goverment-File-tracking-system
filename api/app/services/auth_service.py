from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core import security
from app.core.config import settings
from app.core.errors import AppError
from app.models.identity import (
    Permission,
    RefreshToken,
    Role,
    RolePermission,
    User,
    UserRole,
)
from app.services import audit_service as audit

ACTIVE = "ACTIVE"
INACTIVE = "INACTIVE"
LOCKED = "LOCKED"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _invalid_credentials() -> AppError:
    # कुन भाग गलत भन्ने कहिल्यै नखुलाउने
    return AppError("INVALID_CREDENTIALS", "username वा password गलत छ", 401)


def _invalid_token() -> AppError:
    return AppError("INVALID_TOKEN", "Token अवैध वा म्याद सकिएको छ", 401)


def _issue_refresh_token(
    db: Session,
    user_id: UUID,
    family_id: UUID,
    ip: str | None,
    user_agent: str | None,
) -> tuple[str, RefreshToken]:
    raw, hashed = security.generate_refresh_token()
    row = RefreshToken(
        user_id=user_id,
        family_id=family_id,
        token_hash=hashed,
        expires_at=_now() + timedelta(days=settings.refresh_token_days),
        ip_address=ip,
        user_agent=user_agent,
    )
    db.add(row)
    db.flush()  # row.id पाउन
    return raw, row


def _revoke_family(db: Session, family_id: UUID) -> None:
    db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.family_id == family_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=_now())
    )


def revoke_all_for_user(db: Session, user_id: UUID) -> None:
    db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=_now())
    )


def get_user_permissions(db: Session, user_id: UUID) -> set[str]:
    stmt = (
        select(Permission.code)
        .join(RolePermission, RolePermission.permission_id == Permission.id)
        .join(Role, Role.id == RolePermission.role_id)
        .join(UserRole, UserRole.role_id == Role.id)
        .where(UserRole.user_id == user_id, Role.is_active.is_(True))
        .distinct()
    )
    return set(db.scalars(stmt))


def login(
    db: Session,
    username: str,
    password: str,
    ip: str | None,
    user_agent: str | None,
) -> tuple[str, str, int, bool]:
    """(access_token, refresh_token, expires_in, must_change_password)"""
    now = _now()
    user = db.scalar(select(User).where(User.username == username))
    # प्रयोगकर्ता नभए पनि dummy जाँच हुन्छ (समय बराबर राख्न)
    password_ok = security.verify_password(
        password, user.password_hash if user else None
    )

    if user is None:
        audit.record_event(
            db, audit.LOGIN_FAILED,
            metadata={"reason": "unknown_user"}, source_ip=ip,
        )
        db.commit()
        raise _invalid_credentials()

    if user.account_status == LOCKED:
        if user.locked_until is None or user.locked_until > now:
            audit.record_event(
                db, audit.LOGIN_FAILED, actor_user_id=user.id,
                metadata={"reason": "locked"}, source_ip=ip,
            )
            db.commit()
            raise AppError(
                "ACCOUNT_LOCKED",
                "खाता अस्थायी रूपमा बन्द छ। केही बेरपछि प्रयास गर्नुहोस् "
                "वा Admin सँग सम्पर्क गर्नुहोस्",
                423,
            )
        # Lock को म्याद सकियो
        user.account_status = ACTIVE
        user.failed_login_count = 0
        user.locked_until = None

    if user.account_status != ACTIVE:
        audit.record_event(
            db, audit.LOGIN_FAILED, actor_user_id=user.id,
            metadata={"reason": "inactive"}, source_ip=ip,
        )
        db.commit()
        raise _invalid_credentials()

    if not password_ok:
        user.failed_login_count += 1
        if user.failed_login_count >= settings.max_failed_logins:
            user.account_status = LOCKED
            user.locked_until = now + timedelta(minutes=settings.lock_minutes)
            audit.record_event(
                db, audit.ACCOUNT_LOCKED, actor_user_id=user.id, source_ip=ip,
            )
        else:
            audit.record_event(
                db, audit.LOGIN_FAILED, actor_user_id=user.id,
                metadata={"reason": "bad_password"}, source_ip=ip,
            )
        db.commit()
        raise _invalid_credentials()

    user.failed_login_count = 0
    user.locked_until = None
    user.last_login_at = now
    must_change = user.must_change_password

    refresh_raw, _ = _issue_refresh_token(db, user.id, uuid4(), ip, user_agent)
    access, expires_in = security.create_access_token(user.id)
    audit.record_event(
        db, audit.LOGIN_SUCCESS, actor_user_id=user.id, source_ip=ip,
    )
    db.commit()
    return access, refresh_raw, expires_in, must_change


def refresh(
    db: Session,
    raw_token: str,
    ip: str | None,
    user_agent: str | None,
) -> tuple[str, str, int, bool]:
    row = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == security.hash_refresh_token(raw_token))
        .with_for_update()
    )
    if row is None:
        raise _invalid_token()

    if row.revoked_at is not None:
        # revoke भइसकेको token फेरि आयो: चोरी भएको संकेत, सबै रद्द
        _revoke_family(db, row.family_id)
        audit.record_event(
            db, audit.TOKEN_REUSE_DETECTED,
            actor_user_id=row.user_id, source_ip=ip,
        )
        db.commit()
        raise _invalid_token()

    if row.expires_at <= _now():
        raise _invalid_token()

    user = db.get(User, row.user_id)
    if user is None or user.account_status != ACTIVE:
        _revoke_family(db, row.family_id)
        db.commit()
        raise _invalid_token()

    new_raw, new_row = _issue_refresh_token(
        db, user.id, row.family_id, ip, user_agent
    )
    row.revoked_at = _now()
    row.replaced_by = new_row.id
    access, expires_in = security.create_access_token(user.id)
    must_change = user.must_change_password
    db.commit()
    return access, new_raw, expires_in, must_change


def logout(db: Session, raw_token: str, ip: str | None) -> None:
    """Idempotent: token नभेटिए पनि सफल।"""
    row = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == security.hash_refresh_token(raw_token)
        )
    )
    if row is not None and row.revoked_at is None:
        row.revoked_at = _now()
        audit.record_event(
            db, audit.LOGOUT, actor_user_id=row.user_id, source_ip=ip,
        )
        db.commit()


def change_password(
    db: Session,
    user: User,
    old_password: str,
    new_password: str,
    ip: str | None,
) -> None:
    if not security.verify_password(old_password, user.password_hash):
        raise AppError("INVALID_PASSWORD", "हालको password गलत छ", 400)
    if security.verify_password(new_password, user.password_hash):
        raise AppError(
            "PASSWORD_REUSE", "नयाँ password हालको भन्दा फरक हुनुपर्छ", 400
        )
    user.password_hash = security.hash_password(new_password)
    user.password_changed_at = _now()
    user.must_change_password = False
    revoke_all_for_user(db, user.id)  # अरू सबै session बाहिर निस्कन्छन्
    audit.record_event(
        db, audit.PASSWORD_CHANGED, actor_user_id=user.id, source_ip=ip,
    )
    db.commit()
    db.commit()