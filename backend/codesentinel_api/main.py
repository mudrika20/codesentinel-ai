from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from codesentinel_api.config import Settings
from codesentinel_api.demo import router as demo_router
from codesentinel_api.schemas import HealthResponse


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings if settings is not None else Settings()
    application = FastAPI(
        title="CodeSentinel AI - Local Backend",
        version="0.1.0",
        description="Phase 1 local development. Demo data is synthetic; no GitHub or AI calls.",
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[config.frontend_origin],
        allow_credentials=False,
        allow_methods=["GET"],
        allow_headers=["Accept"],
        expose_headers=["X-CodeSentinel-Mode"],
    )

    @application.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
    def health() -> HealthResponse:
        return HealthResponse(mode="demo" if config.demo_enabled else "development")

    if config.demo_enabled:
        application.include_router(demo_router)

    return application


app = create_app()
