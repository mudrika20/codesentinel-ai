from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from cryptography.fernet import Fernet
from pydantic import Field, SecretStr, field_validator, model_validator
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
