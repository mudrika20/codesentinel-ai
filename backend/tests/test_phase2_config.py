import pytest
from cryptography.fernet import Fernet
from pydantic import ValidationError

from codesentinel_api.config import Settings
from codesentinel_api.errors import ApiError
from codesentinel_api.pagination import next_cursor, read_cursor


def live_values():
    return dict(
        _env_file=None,
        environment="test",
        live_enabled=True,
        demo_enabled=False,
        database_url="sqlite://",
        github_app_id=123,
        github_client_id="fixture-client",
        github_client_secret="fixture-secret",
        token_encryption_key=Fernet.generate_key().decode(),
    )


@pytest.mark.parametrize(
    "change",
    [
        {"database_url": None},
        {"github_app_id": None},
        {"github_client_id": None},
        {"github_client_secret": None},
        {"token_encryption_key": None},
        {"token_encryption_key": "invalid"},
        {"demo_enabled": True},
        {"backend_origin": "https://external.example"},
        {"backend_origin": "http://127.0.0.1:8000"},
        {"backend_origin": "https://localhost:8000"},
        {"session_ttl_seconds": 99999},
        {"session_ttl_seconds": 0},
        {"github_client_secret": ""},
        {"github_client_id": ""},
    ],
)
def test_live_config_refuses_unsafe_or_incomplete_values(change):
    values = live_values()
    values.update(change)
    with pytest.raises(ValidationError):
        Settings(**values)


def test_sqlite_is_rejected_outside_tests():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, environment="development", database_url="sqlite://")


def test_secret_settings_do_not_show_values_in_repr():
    config = Settings(**live_values())
    assert "fixture-secret" not in repr(config)
    assert config.token_encryption_key.get_secret_value() not in repr(config)


def test_cursor_validation_and_page_cap():
    assert read_cursor(next_cursor(1, True, "fixture"), "fixture") == 2
    assert next_cursor(2, False, "fixture") is None
    for value in ["x" * 513, "%%%%", "4piD"]:
        with pytest.raises(ApiError):
            read_cursor(value, "fixture")
    with pytest.raises(ApiError):
        next_cursor(1000, True, "fixture")


def test_https_live_cookies_are_secure():
    from types import SimpleNamespace

    from fastapi import Request, Response

    from codesentinel_api.security import set_cookie

    response = Response()
    request = Request(
        {
            "type": "http",
            "app": SimpleNamespace(
                state=SimpleNamespace(
                    settings=SimpleNamespace(backend_origin="https://localhost:8000")
                )
            ),
        }
    )
    set_cookie(response, request, "fixture", "synthetic", 60)
    assert "Secure" in response.headers["set-cookie"]
    assert "HttpOnly" in response.headers["set-cookie"]


def test_documented_entrypoint_disables_access_logs(monkeypatch):
    import runpy

    import uvicorn

    calls = []
    monkeypatch.setattr(uvicorn, "run", lambda *args, **kwargs: calls.append((args, kwargs)))
    runpy.run_module("codesentinel_api", run_name="__main__")
    assert calls[0][1]["access_log"] is False
