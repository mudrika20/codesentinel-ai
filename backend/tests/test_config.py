import pytest
from pydantic import ValidationError

from codesentinel_api.config import Settings


def test_defaults_without_local_env(monkeypatch):
    for key in ("ENVIRONMENT", "DEMO_ENABLED", "FRONTEND_ORIGIN"):
        monkeypatch.delenv(f"CODESENTINEL_{key}", raising=False)
    config = Settings(_env_file=None)
    assert config.demo_enabled is False
    assert config.frontend_origin == "http://localhost:5173"


def test_environment_file_is_loaded_and_process_environment_takes_precedence(tmp_path, monkeypatch):
    for key in ("ENVIRONMENT", "DEMO_ENABLED", "FRONTEND_ORIGIN"):
        monkeypatch.delenv(f"CODESENTINEL_{key}", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("CODESENTINEL_DEMO_ENABLED=true\n", encoding="utf-8")
    assert Settings(_env_file=env_file).demo_enabled is True
    monkeypatch.setenv("CODESENTINEL_DEMO_ENABLED", "false")
    assert Settings(_env_file=env_file).demo_enabled is False


@pytest.mark.parametrize(
    "origin",
    [
        "*",
        "https://external.example",
        "http://localhost:5173/",
        "http://localhost:5173/path",
        "http://localhost:5173?token=bad",
        "http://localhost:5173#fragment",
        "http://user:password@localhost:5173",
        "ftp://localhost:5173",
        "http://localhost:99999",
        "http://localhost:",
        "http://localhost:0",
        "http://localhost\n",
    ],
)
def test_invalid_or_nonlocal_origin_is_rejected(origin):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, frontend_origin=origin)


def test_local_origin_can_be_changed_explicitly():
    config = Settings(_env_file=None, frontend_origin="http://127.0.0.1:5174")
    assert config.frontend_origin == "http://127.0.0.1:5174"


@pytest.mark.parametrize(
    "values", [{"demo_enabled": "not-a-boolean"}, {"environment": "production"}]
)
def test_unsupported_configuration_fails_early(values):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **values)
