from typing import Any, Dict

from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Base application exception"""

    def __init__(self, status_code: int, error_type: str, title: str, detail: str):
        self.status_code = status_code
        self.error_type = error_type
        self.title = title
        self.detail = detail


class ValidationError(AppException):
    def __init__(self, detail: str):
        super().__init__(
            status.HTTP_400_BAD_REQUEST,
            "/errors/validation-error",
            "Validation Error",
            detail,
        )


class NotFoundError(AppException):
    def __init__(self, detail: str):
        super().__init__(status.HTTP_404_NOT_FOUND, "/errors/not-found", "Not Found", detail)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "type": exc.error_type,
            "title": exc.title,
            "status": exc.status_code,
            "detail": exc.detail,
            "instance": str(request.url),
        },
    )
