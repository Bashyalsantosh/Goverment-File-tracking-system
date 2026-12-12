from uuid import UUID
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core import security
from app.core.errors import AppError
from app.models.identity import User
from app.services import audit_service as audit
from app.services import auth_service

def _record(db, event, actor, target, ip):
    audit.record_event(
        db, event, actor_user_id=actor.id,
        metadata={"target_user_id": str(target.id)}, source_ip=ip)

def _exists():
    return AppError("USER_EXISTS", "username वा email पहिले नै छ", 409)

def get_user(db: Session, user_id: UUID) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise AppError("USER_NOT_FOUND", "प्रयोगकर्ता भेटिएन", 404)
    return user

def list_users(db, page, page_size):
    total = db.scalar(select(func.count()).select_from(User))
    stmt = select(User).order_by(User.username)
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    return list(db.scalars(stmt)), total

def create_user(db, data, actor, ip):
    user = User(
        username=data.username, full_name=data.full_name, email=data.email,
        password_hash=security.hash_password(data.temporary_password),
        account_status=auth_service.ACTIVE, must_change_password=True)
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise _exists()
    _record(db, audit.USER_CREATED, actor, user, ip)
    db.commit()
    return user

def update_user(db, user_id, data, actor, ip):
    user = get_user(db, user_id)
    changes = data.model_dump(exclude_unset=True)
    if changes.get("full_name") is None:
        changes.pop("full_name", None)
    for field, value in changes.items():
        setattr(user, field, value)
    _record(db, audit.USER_UPDATED, actor, user, ip)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise _exists()
    return user

def set_active(db, user_id, active, actor, ip):
    user = get_user(db, user_id)
    if not active and user.id == actor.id:
        raise AppError("SELF_DEACTIVATION", "आफ्नै खाता निष्क्रिय गर्न मिल्दैन", 400)
    if active:
        user.account_status = auth_service.ACTIVE
        user.failed_login_count = 0
        user.locked_until = None
        event = audit.USER_ACTIVATED
    else:
        user.account_status = auth_service.INACTIVE
        auth_service.revoke_all_for_user(db, user.id)
        event = audit.USER_DEACTIVATED
    _record(db, event, actor, user, ip)
    db.commit()
    return user

def reset_password(db, user_id, password, actor, ip):
    user = get_user(db, user_id)
    user.password_hash = security.hash_password(password)
    user.must_change_password = True
    user.failed_login_count = 0
    user.locked_until = None
    if user.account_status == auth_service.LOCKED:
        user.account_status = auth_service.ACTIVE
    auth_service.revoke_all_for_user(db, user.id)
    _record(db, audit.PASSWORD_RESET_BY_ADMIN, actor, user, ip)
    db.commit()
