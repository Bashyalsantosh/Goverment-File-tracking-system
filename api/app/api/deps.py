
from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.core.security import decode_access_token
from app.db.dependencies import get_db
from app.models.identity import User
from app.services import auth_service

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    """Token वैध र खाता ACTIVE हुनुपर्छ।

    हरेक अनुरोधमा DB जाँच हुन्छ, त्यसैले deactivate गरेपछि
    access token को बाँकी अवधि पनि अवैध हुन्छ।
    """
    if creds is None:
        raise AppError("UNAUTHENTICATED", "प्रमाणीकरण आवश्यक छ", 401)

    try:
        payload = decode_access_token(creds.credentials)
        user_id = UUID(payload["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise AppError(
            "INVALID_TOKEN",
            "Token अवैध वा म्याद सकिएको छ",
            401,
        )

    user = db.get(User, user_id)

    if user is None or user.account_status != auth_service.ACTIVE:
        raise AppError(
            "INVALID_TOKEN",
            "Token अवैध वा म्याद सकिएको छ",
            401,
        )

    return user


def get_authenticated_user(
    user: User = Depends(get_current_user),
) -> User:
    """must_change_password बाँकी भए सामान्य API access रोक्छ।"""
    if user.must_change_password:
        raise AppError(
            "PASSWORD_CHANGE_REQUIRED",
            "पहिले password परिवर्तन गर्नुहोस्",
            403,
        )

    return user


def require_permission(code: str):
    """दिइएको permission code भएको authenticated user मात्र स्वीकार गर्छ।"""

    def checker(
        user: User = Depends(get_authenticated_user),
        db: Session = Depends(get_db),
    ) -> User:
        if code not in auth_service.get_user_permissions(db, user.id):
            raise AppError(
                "FORBIDDEN",
                "यो कार्यको अनुमति छैन",
                403,
            )

        return user

    return checker
