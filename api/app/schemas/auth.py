from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import settings


def _check_password_length(value: str) -> str:
    if len(value) < settings.min_password_length:
        raise ValueError(
            f"password कम्तीमा {settings.min_password_length} अक्षरको हुनुपर्छ"
        )
    return value


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    must_change_password: bool


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class LogoutRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(min_length=1, max_length=256)
    new_password: str = Field(max_length=256)

    @field_validator("new_password")
    @classmethod
    def _validate_new_password(cls, value: str) -> str:
        return _check_password_length(value)


class UserRead(BaseModel):
    """password_hash कहिल्यै समावेश नगर्ने।"""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    full_name: str
    email: str | None
    account_status: str
    must_change_password: bool
    last_login_at: datetime | None
    created_at: datetime
