from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from codesentinel_api.auth import router as auth_router
from codesentinel_api.browsing import router as browsing_router
from codesentinel_api.config import Settings
from codesentinel_api.database import Database
from codesentinel_api.demo import router as demo_router
from codesentinel_api.errors import ApiError, api_error_handler
from codesentinel_api.github import GitHubClient
from codesentinel_api.schemas import HealthResponse
from codesentinel_api.security import OAUTH_COOKIE, SESSION_COOKIE


def create_app(settings: Settings | None = None, *, database=None, github=None) -> FastAPI:
    config = settings if settings is not None else Settings()

    @asynccontextmanager
    async def lifespan(application):
        if config.live_enabled:
            application.state.database = database or Database(
                config.database_url.get_secret_value()
            )
            application.state.github = github or GitHubClient(config)
        try:
            yield
        finally:
            if config.live_enabled:
                if database is None:
                    application.state.database.engine.dispose()
                if github is None:
                    application.state.github.close()

    application = FastAPI(
        title="CodeSentinel AI - Local Backend",
        version="0.1.0",
        description="Local backend. Live GitHub browsing and synthetic demo modes are separate.",
        lifespan=lifespan,
    )
    application.state.settings = config

    @application.exception_handler(ApiError)
    def handle_api_error(request: Request, error: ApiError):
        response = api_error_handler(request, error)
        if error.status == 401:
            response.delete_cookie(SESSION_COOKIE, path="/")
        if error.code.startswith("oauth_") or error.code == "invalid_oauth_state":
            response.delete_cookie(OAUTH_COOKIE, path="/")
        return response

    @application.exception_handler(SQLAlchemyError)
    def handle_database_error(_request: Request, _error: SQLAlchemyError):
        return JSONResponse(
            {
                "error": {
                    "code": "database_unavailable",
                    "message": "The database operation could not complete.",
                }
            },
            status_code=503,
            headers={"Cache-Control": "no-store"},
        )

    @application.exception_handler(ValidationError)
    def handle_upstream_validation(_request: Request, _error: ValidationError):
        return JSONResponse(
            {
                "error": {
                    "code": "github_invalid_response",
                    "message": "GitHub returned invalid data.",
                }
            },
            status_code=502,
            headers={"Cache-Control": "no-store"},
        )

    @application.middleware("http")
    async def prevent_live_caching(request: Request, call_next):
        response = await call_next(request)
        if config.live_enabled:
            response.headers["Cache-Control"] = "no-store"
            response.headers["Referrer-Policy"] = "no-referrer"
        return response

    application.add_middleware(
        CORSMiddleware,
        allow_origins=[config.frontend_origin],
        allow_credentials=config.live_enabled,
        allow_methods=["GET", "POST"] if config.live_enabled else ["GET"],
        allow_headers=["Accept", "X-CSRF-Token"],
        expose_headers=["X-CodeSentinel-Mode", "Retry-After"],
    )

    @application.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
    def health() -> HealthResponse:
        return HealthResponse(mode="demo" if config.demo_enabled else "development")

    if config.demo_enabled:
        application.include_router(demo_router)
    if config.live_enabled:
        application.include_router(auth_router)
        application.include_router(browsing_router)

    return application


app = create_app()
