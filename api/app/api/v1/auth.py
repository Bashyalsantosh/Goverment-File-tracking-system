from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.dependencies import get_db
from app.models.identity import User
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    TokenResponse,
    UserRead,
)
from app.schemas.common import SuccessResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _request_ip(request: Request) -> str | None:
    if request.client is None:
        return None
    return request.client.host


def _user_agent(request: Request) -> str | None:
    return request.headers.get("user-agent")


@router.post("/login", response_model=SuccessResponse[TokenResponse])
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    access, refresh, expires_in, must_change = auth_service.login(
        db=db,
        username=payload.username,
        password=payload.password,
        ip=_request_ip(request),
        user_agent=_user_agent(request),
    )

    return SuccessResponse(
        message="Login successful",
        data=TokenResponse(
            access_token=access,
            refresh_token=refresh,
            expires_in=expires_in,
            must_change_password=must_change,
        ),
    )


@router.post("/refresh", response_model=SuccessResponse[TokenResponse])
def refresh(
    payload: RefreshRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    access, refresh_token, expires_in, must_change = auth_service.refresh(
        db=db,
        raw_token=payload.refresh_token,
        ip=_request_ip(request),
        user_agent=_user_agent(request),
    )

    return SuccessResponse(
        message="Token refreshed successfully",
        data=TokenResponse(
            access_token=access,
            refresh_token=refresh_token,
            expires_in=expires_in,
            must_change_password=must_change,
        ),
    )


@router.post("/logout", response_model=SuccessResponse[dict[str, str]])
def logout(
    payload: LogoutRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    auth_service.logout(
        db=db,
        raw_token=payload.refresh_token,
        ip=_request_ip(request),
    )

    return SuccessResponse(
        message="Logout successful",
        data={"status": "logged_out"},
    )


@router.get("/me", response_model=SuccessResponse[UserRead])
def me(
    user: User = Depends(get_current_user),
):
    return SuccessResponse(
        message="Current user retrieved successfully",
        data=UserRead.model_validate(user),
    )


@router.post(
    "/change-password",
    response_model=SuccessResponse[dict[str, str]],
)
def change_password(
    payload: ChangePasswordRequest,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    auth_service.change_password(
        db=db,
        user=user,
        old_password=payload.old_password,
        new_password=payload.new_password,
        ip=_request_ip(request),
    )

    return SuccessResponse(
        message="Password changed successfully",
        data={"status": "password_changed"},
    )
