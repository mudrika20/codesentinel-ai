from urllib.parse import parse_qs, urlencode, urlsplit

import httpx2 as httpx
import pytest
from alembic import command
from alembic.config import Config
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from sqlalchemy import select

from codesentinel_api.config import Settings
from codesentinel_api.database import Database
from codesentinel_api.github import GitHubClient
from codesentinel_api.main import create_app
from codesentinel_api.models import OAuthAttempt, RepositoryRecord, UserSession, now
from codesentinel_api.security import SESSION_COOKIE, digest, pkce_challenge


@pytest.fixture
def live():
    settings = Settings(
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
    db = Database("sqlite://")
    config = Config("alembic.ini")
    with db.engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
    state = {
        "calls": [],
        "profile_id": 1,
        "status": 200,
        "repositories": True,
        "malformed": False,
        "more": False,
    }

    def upstream(request):
        state["calls"].append(request)
        if state["status"] != 200:
            return httpx.Response(state["status"], headers=state.get("headers", {}))
        if state["malformed"]:
            return httpx.Response(200, json={"unexpected": "data"})
        path = request.url.path
        headers = {"link": '<https://api.github.com/ignored>; rel="next"'} if state["more"] else {}
        if path == "/login/oauth/access_token":
            return httpx.Response(
                200,
                json={
                    "access_token": "ghu_synthetic_test_only",
                    "token_type": "bearer",
                    "expires_in": 3600,
                },
            )
        if path == "/user":
            return httpx.Response(200, json={"id": state["profile_id"], "login": "fixture-user"})
        if path == "/user/installations":
            return httpx.Response(
                200,
                headers=headers,
                json={
                    "installations": [
                        {"id": 55, "app_id": 123, "account": {"id": 77, "login": "fixture-org"}},
                        {"id": 56, "app_id": 999, "account": {"id": 78, "login": "other-app"}},
                        {
                            "id": 57,
                            "app_id": 123,
                            "account": {"id": 79, "login": "suspended"},
                            "suspended_at": "2026-12-30T00:00:00Z",
                        },
                    ]
                },
            )
        if path == "/user/installations/55/repositories":
            items = [{"id": 100, "full_name": "fixture-org/repo"}] if state["repositories"] else []
            return httpx.Response(200, headers=headers, json={"repositories": items})
        if path == "/repos/fixture-org/repo/pulls":
            return httpx.Response(
                200,
                headers=headers,
                json=[
                    {"number": 4, "title": "Fixture PR", "state": "open", "head": {"sha": "a" * 40}}
                ],
            )
        raise AssertionError("Unexpected provider path")

    github = GitHubClient(settings, transport=httpx.MockTransport(upstream))
    with TestClient(
        create_app(settings, database=db, github=github), base_url="http://localhost:8000"
    ) as client:
        yield client, db, state, settings
    github.close()
    db.engine.dispose()


def sign_in(client):
    response = client.get("/api/v1/auth/github/login", follow_redirects=False)
    assert response.status_code == 307
    query = parse_qs(urlsplit(response.headers["location"]).query)
    callback = client.get(
        "/api/v1/auth/github/callback",
        params={"code": "fixture-code", "state": query["state"][0]},
        follow_redirects=False,
    )
    assert callback.status_code == 303
    return query, callback


def discover(client):
    installations = client.get("/api/v1/installations")
    assert installations.status_code == 200
    assert len(installations.json()["items"]) == 1
    installation = installations.json()["items"][0]["id"]
    repositories = client.get("/api/v1/repositories", params={"installation_id": installation})
    assert repositories.status_code == 200
    return installation, repositories.json()["items"][0]["id"]


def test_login_session_encryption_and_rotation(live):
    client, db, state, settings = live
    assert client.get("/api/v1/auth/session").status_code == 401
    query, response = sign_in(client)
    assert query["code_challenge_method"] == ["S256"]
    exchange = state["calls"][0]
    form = parse_qs(exchange.content.decode())
    assert pkce_challenge(form["code_verifier"][0]) == query["code_challenge"][0]
    assert response.headers["location"] == settings.frontend_origin + "/#repositories"
    assert "HttpOnly" in response.headers.get("set-cookie")
    assert "SameSite=lax" in response.headers.get("set-cookie")
    view = client.get("/api/v1/auth/session")
    assert view.status_code == 200
    assert view.json()["user"]["github_id"] == 1
    assert "access_token" not in view.text
    raw_cookie = client.cookies.get(SESSION_COOKIE)
    with db.sessions() as session:
        stored = session.scalar(select(UserSession))
        assert stored.token_hash == digest(raw_cookie)
        assert "ghu_synthetic_test_only" not in stored.encrypted_access_token
        assert stored.expires_at <= now() + 3600
    sign_in(client)
    assert client.cookies.get(SESSION_COOKIE) != raw_cookie
    with db.sessions() as session:
        assert (
            session.scalar(select(UserSession).where(UserSession.token_hash == digest(raw_cookie)))
            is None
        )


def test_state_binding_replay_and_expiry(live):
    client, db, _state, _settings = live
    query, _ = sign_in(client)
    replay = client.get(
        "/api/v1/auth/github/callback", params={"state": query["state"][0], "code": "fixture-code"}
    )
    assert replay.status_code == 400
    login = client.get("/api/v1/auth/github/login", follow_redirects=False)
    state = parse_qs(urlsplit(login.headers["location"]).query)["state"][0]
    response = client.get("/api/v1/auth/github/callback", params={"state": "wrong", "code": "x"})
    assert response.status_code == 400
    login = client.get("/api/v1/auth/github/login", follow_redirects=False)
    state = parse_qs(urlsplit(login.headers["location"]).query)["state"][0]
    with db.sessions() as session:
        attempt = session.get(OAuthAttempt, digest(state))
        attempt.expires_at = now() - 1
        session.commit()
    expired = client.get("/api/v1/auth/github/callback", params={"state": state, "code": "x"})
    assert expired.status_code == 400
    assert _state["calls"][-1].url.path == "/user"


def test_logout_requires_origin_and_csrf_and_revokes_session(live):
    client, _db, _state, settings = live
    sign_in(client)
    token = client.get("/api/v1/auth/session").json()["csrf_token"]
    assert client.post("/api/v1/auth/logout").status_code == 403
    assert (
        client.post(
            "/api/v1/auth/logout", headers={"Origin": "https://evil.example", "X-CSRF-Token": token}
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/auth/logout",
            headers={"Origin": settings.frontend_origin, "X-CSRF-Token": "wrong"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/auth/logout",
            headers={"Origin": settings.frontend_origin, "X-CSRF-Token": token},
        ).status_code
        == 204
    )
    assert client.get("/api/v1/auth/session").status_code == 401


def test_session_expiry(live):
    client, db, _state, _settings = live
    sign_in(client)
    with db.sessions() as session:
        stored = session.scalar(select(UserSession))
        stored.expires_at = now() - 1
        session.commit()
    assert client.get("/api/v1/auth/session").status_code == 401
    assert client.get("/api/v1/installations").status_code == 401


def test_authorized_browsing_persists_and_revoked_membership_is_denied(live):
    client, db, state, _settings = live
    sign_in(client)
    _installation, repository = discover(client)
    assert "state" not in state["calls"][-1].url.params
    response = client.get(f"/api/v1/repositories/{repository}/pulls")
    assert response.status_code == 200
    assert response.json()["items"][0]["number"] == 4
    assert response.json()["items"][0]["head_sha"] == "a" * 40
    assert state["calls"][-1].url.params["state"] == "open"
    with db.sessions() as session:
        assert session.get(RepositoryRecord, repository).github_id == 100
    state["repositories"] = False
    assert client.get(f"/api/v1/repositories/{repository}/pulls").status_code == 403


def test_cross_user_ids_do_not_grant_access(live):
    client, _db, state, _settings = live
    sign_in(client)
    installation, repository = discover(client)
    state["profile_id"] = 2
    sign_in(client)
    count = len(state["calls"])
    assert (
        client.get("/api/v1/repositories", params={"installation_id": installation}).status_code
        == 403
    )
    assert client.get(f"/api/v1/repositories/{repository}/pulls").status_code == 403
    assert len(state["calls"]) == count


def test_resource_scoped_pagination_and_no_arbitrary_link_following(live):
    client, _db, state, _settings = live
    sign_in(client)
    state["more"] = True
    first = client.get("/api/v1/installations").json()
    cursor = first["next_cursor"]
    assert cursor
    assert client.get("/api/v1/installations?" + urlencode({"cursor": cursor})).status_code == 200
    assert str(state["calls"][-1].url.params.get("page")) == "2"
    installation = first["items"][0]["id"]
    assert (
        client.get(
            "/api/v1/repositories", params={"installation_id": installation, "cursor": cursor}
        ).status_code
        == 400
    )
    assert client.get("/api/v1/installations", params={"cursor": "bad"}).status_code == 400
    assert all(call.url.host in {"github.com", "api.github.com"} for call in state["calls"])


@pytest.mark.parametrize("status,expected", [(401, 401), (403, 403), (404, 403), (500, 502)])
def test_upstream_failures_are_sanitized(live, status, expected):
    client, _db, state, _settings = live
    sign_in(client)
    state["status"] = status
    response = client.get("/api/v1/installations")
    assert response.status_code == expected
    assert "error" in response.json()
    assert "ghu_" not in response.text
    if status == 401:
        assert client.get("/api/v1/auth/session").status_code == 401


def test_rate_limits_and_invalid_upstream_data(live):
    client, _db, state, _settings = live
    sign_in(client)
    state.update(status=403, headers={"x-ratelimit-remaining": "0", "retry-after": "45"})
    response = client.get("/api/v1/installations")
    assert response.status_code == 429
    assert response.headers["Retry-After"] == "45"
    state.update(status=200, malformed=True)
    response = client.get("/api/v1/installations")
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "github_invalid_response"


def test_live_cors_cookies_and_nostore(live):
    client, _db, _state, settings = live
    sign_in(client)
    response = client.get("/api/v1/auth/session", headers={"Origin": settings.frontend_origin})
    assert response.headers["Access-Control-Allow-Credentials"] == "true"
    assert response.headers["Access-Control-Allow-Origin"] == settings.frontend_origin
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    blocked = client.get("/api/v1/auth/session", headers={"Origin": "https://evil.example"})
    assert "Access-Control-Allow-Origin" not in blocked.headers


def test_migration_roundtrip(live):
    _client, db, _state, _settings = live
    config = Config("alembic.ini")
    with db.engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, "base")
        command.upgrade(config, "head")


def test_callback_without_browser_binding_never_exchanges_code(live):
    client, _db, state, _settings = live
    response = client.get("/api/v1/auth/github/login", follow_redirects=False)
    query = parse_qs(urlsplit(response.headers["location"]).query)
    client.cookies.clear()
    callback = client.get(
        "/api/v1/auth/github/callback", params={"state": query["state"][0], "code": "fixture-code"}
    )
    assert callback.status_code == 400
    assert not state["calls"]


def test_denied_oauth_consumes_the_attempt_without_creating_session(live):
    client, db, state, _settings = live
    response = client.get("/api/v1/auth/github/login", follow_redirects=False)
    value = parse_qs(urlsplit(response.headers["location"]).query)["state"][0]
    denied = client.get(
        "/api/v1/auth/github/callback", params={"state": value, "error": "access_denied"}
    )
    assert denied.status_code == 400
    with db.sessions() as session:
        assert session.get(OAuthAttempt, digest(value)) is None
        assert session.scalar(select(UserSession)) is None
    assert not state["calls"]


def test_empty_repositories_are_success_not_permission_failure(live):
    client, _db, state, _settings = live
    sign_in(client)
    installation = client.get("/api/v1/installations").json()["items"][0]["id"]
    state["repositories"] = False
    response = client.get("/api/v1/repositories", params={"installation_id": installation})
    assert response.status_code == 200
    assert response.json() == {"items": [], "next_cursor": None}


def test_network_failures_are_safe_and_do_not_invent_data(live):
    client, _db, _state, settings = live
    sign_in(client)

    def timeout(request):
        raise httpx.ConnectTimeout("synthetic network outage", request=request)

    replacement = GitHubClient(settings, transport=httpx.MockTransport(timeout))
    client.app.state.github = replacement
    response = client.get("/api/v1/installations")
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "github_unavailable"
    replacement.close()


def test_session_survives_application_recreation(live):
    client, db, _state, settings = live
    sign_in(client)
    cookie = client.cookies.get(SESSION_COOKIE)
    app = create_app(settings, database=db, github=client.app.state.github)
    with TestClient(app, base_url="http://localhost:8000") as restarted:
        restarted.cookies.set(SESSION_COOKIE, cookie)
        assert restarted.get("/api/v1/auth/session").status_code == 200


def test_metadata_matches_migrated_schema(live):
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    from codesentinel_api.models import Base

    _client, db, _state, _settings = live
    with db.engine.connect() as connection:
        assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []


def test_persistence_after_closing_and_reopening_database(tmp_path):
    from codesentinel_api.models import User

    url = "sqlite:///" + (tmp_path / "persistence.sqlite").as_posix()
    config = Config("alembic.ini")
    original = Database(url)
    with original.engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
    with original.sessions() as session:
        session.add(User(github_id=321, login="persisted-fixture"))
        session.commit()
    original.engine.dispose()
    reopened = Database(url)
    with reopened.sessions() as session:
        user = session.scalar(select(User).where(User.github_id == 321))
        assert user.login == "persisted-fixture"
    reopened.engine.dispose()
