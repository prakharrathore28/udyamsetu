from datetime import UTC, datetime

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.database.connection import check_database_connection

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, object]:
    settings = get_settings()
    return {
        "success": True,
        "data": {
            "status": "ok",
            "version": settings.app_version,
            "environment": settings.environment,
            "timestamp": datetime.now(UTC).isoformat(),
        },
    }


@router.get("/health/db")
def database_health() -> JSONResponse:
    if check_database_connection():
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"success": True, "data": {"status": "ok"}},
        )
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={
            "success": False,
            "error": {"code": "DATABASE_UNAVAILABLE", "message": "Database is unavailable"},
        },
    )
