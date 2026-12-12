from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class Meta(BaseModel):
    request_id: str | None = None


class SuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Operation completed successfully"
    data: T
    meta: Meta = Field(default_factory=Meta)


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[Any] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorBody
    meta: Meta = Field(default_factory=Meta)


class PageMeta(BaseModel):
    page: int
    page_size: int
    total_items: int
    total_pages: int


class PageResponse(BaseModel, Generic[T]):
    success: bool = True
    data: list[T]
    meta: PageMeta