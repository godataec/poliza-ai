from datetime import datetime

from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.config import settings


class AppException(Exception):
    def __init__(self, status_code: int, message: str, detail: str = None):
        self.status_code = status_code
        self.message = message
        self.detail = detail


async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": exc.status_code,
            "message": exc.message,
            "detail": exc.detail,
            "path": str(request.url),
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "status": 500,
            "message": "Error interno del servidor",
            "detail": str(exc) if settings.DEBUG else None,
            "path": str(request.url),
            "timestamp": datetime.utcnow().isoformat(),
        },
    )
