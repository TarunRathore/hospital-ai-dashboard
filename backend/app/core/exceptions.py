from typing import Any


class AppException(Exception):
    def __init__(
        self,
        message: str,
        *,
        code: str = "APP_ERROR",
        status_code: int = 400,
        details: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details


class NotFoundError(AppException):
    def __init__(self, message: str = "Resource not found", details: Any | None = None) -> None:
        super().__init__(message, code="NOT_FOUND", status_code=404, details=details)


class NotImplementedFeatureError(AppException):
    def __init__(self, feature: str) -> None:
        super().__init__(
            f"Feature '{feature}' is not implemented yet.",
            code="NOT_IMPLEMENTED",
            status_code=501,
            details={"feature": feature},
        )


class ServiceUnavailableError(AppException):
    def __init__(self, message: str = "Service unavailable", details: Any | None = None) -> None:
        super().__init__(
            message,
            code="SERVICE_UNAVAILABLE",
            status_code=503,
            details=details,
        )
