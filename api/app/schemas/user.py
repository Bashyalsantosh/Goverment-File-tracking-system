from pydantic import BaseModel, Field, field_validator

from app.schemas.auth import _check_password_length


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    full_name: str = Field(min_length=1, max_length=200)
    email: str | None = Field(default=None, max_length=255)
    temporary_password: str = Field(max_length=256)

    @field_validator("temporary_password")
    @classmethod
    def _validate_password(cls, value: str) -> str:
        return _check_password_length(value)


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    email: str | None = Field(default=None, max_length=255)


class ResetPasswordRequest(BaseModel):
    temporary_password: str = Field(max_length=256)

    @field_validator("temporary_password")
    @classmethod
    def _validate_password(cls, value: str) -> str:
        return _check_password_length(value)
