from datetime import UTC, datetime
from typing import Any, Generic, TypeVar
from uuid import uuid4

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiMeta(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ApiSuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T
    message: str | None = None
    meta: ApiMeta = Field(default_factory=ApiMeta)


class ApiErrorBody(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ApiErrorResponse(BaseModel):
    success: bool = False
    error: ApiErrorBody
    meta: ApiMeta = Field(default_factory=ApiMeta)


def success_response(
    data: T,
    *,
    message: str | None = None,
    meta: ApiMeta | None = None,
) -> ApiSuccessResponse[T]:
    return ApiSuccessResponse(data=data, message=message, meta=meta or ApiMeta())


def error_response(
    *,
    code: str,
    message: str,
    details: Any | None = None,
    meta: ApiMeta | None = None,
) -> ApiErrorResponse:
    return ApiErrorResponse(
        error=ApiErrorBody(code=code, message=message, details=details),
        meta=meta or ApiMeta(),
    )
