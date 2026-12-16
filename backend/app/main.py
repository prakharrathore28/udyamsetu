import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import Settings, get_settings
from app.core.logging_config import configure_logging
from app.routes.api.v1.router import api_router

settings = get_settings()
configure_logging(settings.logging_level)
logger = logging.getLogger(__name__)


def error_response(code: str, message: str, details: Any = None) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    return {"success": False, "error": error}


async def http_exception_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    logger.warning("HTTP error", extra={"status_code": exc.status_code})
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response("HTTP_ERROR", str(exc.detail)),
        headers=exc.headers,
    )


async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    logger.warning("Request validation failed")
    safe_details = [
        {key: error[key] for key in ("type", "loc", "msg") if key in error}
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=error_response("VALIDATION_ERROR", "Request validation failed", safe_details),
    )


async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled API error: %s", type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response("INTERNAL_SERVER_ERROR", "An unexpected error occurred"),
    )


def create_app(runtime_settings: Settings | None = None) -> FastAPI:
    app_settings = runtime_settings or get_settings()
    production = app_settings.environment == "production"

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        logger.info("Application startup", extra={"environment": app_settings.environment})
        yield
        logger.info("Application shutdown")

    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        lifespan=lifespan,
        docs_url=None if production else "/docs",
        redoc_url=None if production else "/redoc",
        openapi_url=None if production else "/openapi.json",
    )
    application.state.settings = app_settings
    frontend_policy = None
    limits = None
    if production:
        from app.production_frontend import frontend_routes
        from app.core.production_limits import ProductionLimits
        frontend_policy = frontend_routes(application)
        limits = ProductionLimits()
    application.add_exception_handler(StarletteHTTPException, http_exception_handler)
    application.add_exception_handler(RequestValidationError, validation_exception_handler)
    application.add_exception_handler(Exception, unhandled_exception_handler)

    if production:
        application.add_middleware(TrustedHostMiddleware, allowed_hosts=app_settings.allowed_hosts)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
    )

    @application.middleware("http")
    async def security_headers(request: Request, call_next):
        if limits is not None and not limits.permits(request):
            response = JSONResponse(
                status_code=429,
                content=error_response("RATE_LIMITED", "Too many requests; try again shortly"),
                headers={"Retry-After": "60"},
            )
        else:
            response = await call_next(request)
        if production:
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            response.headers["Permissions-Policy"] = "camera=(), geolocation=(), microphone=()"
            response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
            response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
            is_html = response.headers.get("content-type", "").startswith("text/html")
            response.headers["Content-Security-Policy"] = (
                frontend_policy if is_html else "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
            )
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @application.get("/", tags=["root"])
    def root() -> dict[str, Any]:
        return {
            "success": True,
            "data": {
                "name": app_settings.app_name,
                "status": "ok",
                "version": app_settings.app_version,
            },
        }

    application.include_router(api_router, prefix="/api/v1")
    return application


app = create_app(settings)
