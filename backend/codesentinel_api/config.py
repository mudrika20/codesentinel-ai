from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import field_validator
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
