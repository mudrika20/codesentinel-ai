from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from cryptography.fernet import Fernet
from pydantic import Field, PositiveInt, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CODESENTINEL_",
        env_file=Path(__file__).resolve().parents[1] / ".env",
        env_file_encoding="utf-8",
        extra="forbid",
        hide_input_in_errors=True,
    )

    environment: Literal["development", "test"] = "development"
    demo_enabled: bool = False
    frontend_origin: str = "http://localhost:5173"
    live_enabled: bool = False
    database_url: SecretStr | None = Field(default=None, min_length=1)
    github_app_id: int | None = Field(default=None, gt=0)
    github_client_id: str | None = Field(default=None, min_length=1)
    github_client_secret: SecretStr | None = Field(default=None, min_length=1)
    token_encryption_key: SecretStr | None = Field(default=None, min_length=1)
    backend_origin: str = "http://localhost:8000"
    session_ttl_seconds: int = Field(default=28800, ge=300, le=28800)
    pipeline_enabled: bool = False
    publication_enabled: bool = False
    webhook_secret: SecretStr | None = Field(default=None, min_length=32)
    github_private_key_file: Path | None = None
    github_app_slug: str | None = Field(default=None, pattern=r"^[a-z0-9-]+$")
    review_repository_ids: list[PositiveInt] = Field(default_factory=list, max_length=100)
    broker_url: SecretStr = SecretStr("redis://localhost:6379/0")
    container_mode: bool = False
    review_provider: Literal["mock", "local"] = "mock"
    local_model: str | None = Field(default=None, min_length=1, max_length=200)
    local_model_origin: str = "http://127.0.0.1:11434"
    local_inference_confirmed: bool = False
    max_review_files: int = Field(default=20, ge=1, le=50)
    max_diff_characters: int = Field(default=30000, ge=100, le=100000)
    max_findings: int = Field(default=5, ge=1, le=20)
    max_review_jobs_repo_day: int = Field(default=10, ge=1, le=100)
    max_review_jobs_user_day: int = Field(default=5, ge=1, le=100)
    max_review_reads_user_hour: int = Field(default=120, ge=1, le=1000)
    max_publications_repo_day: int = Field(default=20, ge=1, le=100)
    max_publications_user_day: int = Field(default=10, ge=1, le=100)
    max_worker_attempts: int = Field(default=3, ge=1, le=5)
    max_dispatch_attempts: int = Field(default=5, ge=1, le=10)
    worker_lease_seconds: int = Field(default=300, ge=180, le=900)
    retention_days: int = Field(default=7, ge=1, le=30)

    @model_validator(mode="after")
    def validate_live_configuration(self):
        self.validate_local_origin(self.backend_origin)
        if self.database_url is not None:
            url = self.database_url.get_secret_value()
            if not url.startswith("postgresql+psycopg://") and not (
                self.environment == "test" and url.startswith("sqlite")
            ):
                raise ValueError("Use PostgreSQL with psycopg; SQLite is allowed only in tests.")
        if self.live_enabled:
            if self.demo_enabled:
                raise ValueError("Live and synthetic demo modes cannot run together.")
            required = (
                self.database_url,
                self.github_app_id,
                self.github_client_id,
                self.github_client_secret,
                self.token_encryption_key,
            )
            if not all(required):
                raise ValueError(
                    "Live mode requires database, GitHub App OAuth and encryption settings."
                )
            frontend, backend = urlsplit(self.frontend_origin), urlsplit(self.backend_origin)
            if frontend.hostname != backend.hostname or frontend.scheme != backend.scheme:
                raise ValueError("Use the same scheme and loopback hostname for browser cookies.")
            try:
                Fernet(self.token_encryption_key.get_secret_value().encode())
            except (ValueError, TypeError):
                raise ValueError("TOKEN_ENCRYPTION_KEY must be a valid Fernet key.") from None
        return self

    @model_validator(mode="after")
    def validate_pipeline_configuration(self):
        if self.pipeline_enabled:
            if not self.live_enabled or not self.webhook_secret or not self.review_repository_ids:
                raise ValueError(
                    "Pipeline needs live mode, a webhook secret and explicit test repositories."
                )
            if self.environment != "test" and (
                self.github_private_key_file is None or not self.github_private_key_file.is_file()
            ):
                raise ValueError("Configure an existing GitHub App private key file.")
            broker = urlsplit(self.broker_url.get_secret_value())
            allowed = {"localhost", "127.0.0.1"} | ({"redis"} if self.container_mode else set())
            if (
                broker.scheme != "redis"
                or broker.hostname not in allowed
                or broker.username
                or broker.password
            ):
                raise ValueError(
                    "Use the local Redis broker; hosted/credential URLs are not enabled."
                )
            port = broker.port
            if (
                port == 0
                or broker.netloc.endswith(":")
                or broker.query
                or broker.fragment
                or broker.path not in {"", "/0"}
            ):
                raise ValueError("Use Redis database 0 without URL options.")
            self.validate_local_origin(self.local_model_origin)
            if self.review_provider == "local" and (
                not self.local_model
                or not self.local_inference_confirmed
                or "cloud" in self.local_model.lower()
                or "://" in self.local_model
            ):
                raise ValueError(
                    "Confirm an installed local model with server cloud features disabled."
                )
        if self.publication_enabled and (not self.pipeline_enabled or not self.github_app_slug):
            raise ValueError("Publication requires the pipeline and the configured App slug.")
        return self

    @field_validator("frontend_origin")
    @classmethod
    def validate_local_origin(cls, value: str) -> str:
        origin = urlsplit(value)
        port = origin.port
        if (
            origin.scheme not in {"http", "https"}
            or origin.hostname not in {"localhost", "127.0.0.1"}
            or origin.username is not None
            or origin.password is not None
            or origin.path
            or origin.query
            or origin.fragment
            or value != f"{origin.scheme}://{origin.netloc}"
            or port == 0
        ):
            raise ValueError("Use an exact localhost or 127.0.0.1 HTTP origin without a path.")
        if origin.netloc.endswith(":"):
            raise ValueError("An origin with a colon must include a valid port.")
        return value
