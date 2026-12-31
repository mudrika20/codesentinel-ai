import hashlib
import hmac
import json
from types import SimpleNamespace
from uuid import uuid4

import httpx2 as httpx
import pytest
from alembic import command
from alembic.config import Config
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from test_phase2 import discover, sign_in

from codesentinel_api.config import Settings
from codesentinel_api.database import Database
from codesentinel_api.github import GitHubClient, GitHubPull
from codesentinel_api.installation_api import ChangedFile, IntegrationError
from codesentinel_api.main import create_app
from codesentinel_api.maintenance import cleanup
from codesentinel_api.models import (
    PublicationReceipt,
    ReviewDispatch,
    ReviewRecord,
    UsageBudget,
    WebhookDelivery,
    now,
)
from codesentinel_api.providers import MockReviewer
from codesentinel_api.review_worker import dispatch_pending, process_review


def pull(sha="a" * 40):
    return {"number": 4, "title": "Synthetic test PR", "state": "open", "head": {"sha": sha}}


class FakeApp:
    def __init__(self, state):
        self.state = state
        self.posts = []
        self.confirmed = {}
        self.error = None
        self.read_error = None

    def token(self, target, *, write=False):
        assert target.repository_id == 100
        return "synthetic-app-token"

    def pull(self, target, token):
        if self.read_error:
            raise self.read_error
        return GitHubPull.model_validate(pull(self.state.get("app_sha", self.state["sha"])))

    def files(self, target, token):
        return [ChangedFile(filename="example.py", patch="@@ -0,0 +1,1 @@\n+print('demo')")]

    def publish(self, target, token, review_id, sha, findings, mode):
        self.posts.append([item.id for item in findings])
        if self.error:
            raise self.error
        assert mode == "mock"
        return 9001

    def reconcile(self, target, token, review_id, sha, findings):
        return {item.id: self.confirmed[item.id] for item in findings if item.id in self.confirmed}

    def close(self):
        self.closed = True


@pytest.fixture
def pipeline():
    settings = Settings(
        _env_file=None,
        environment="test",
        live_enabled=True,
        database_url="sqlite://",
        github_app_id=123,
        github_client_id="synthetic-client",
        github_client_secret="synthetic-secret",
        token_encryption_key=Fernet.generate_key().decode(),
        pipeline_enabled=True,
        publication_enabled=True,
        webhook_secret="s" * 40,
        review_repository_ids=[100],
        github_app_slug="codesentinel-test",
    )
    db = Database("sqlite://")
    migration = Config("alembic.ini")
    with db.engine.begin() as connection:
        migration.attributes["connection"] = connection
        command.upgrade(migration, "head")
    state = {"sha": "a" * 40, "profile_id": 1, "member": True, "write": True, "queue": True}

    def upstream(request):
        path = request.url.path
        if path == "/login/oauth/access_token":
            return httpx.Response(
                200, json={"access_token": "synthetic-user", "token_type": "bearer"}
            )
        if path == "/user":
            return httpx.Response(200, json={"id": state["profile_id"], "login": "synthetic-user"})
        if path == "/user/installations":
            return httpx.Response(
                200,
                json={
                    "installations": [
                        {"id": 55, "app_id": 123, "account": {"id": 77, "login": "fixture-org"}}
                    ]
                },
            )
        if path == "/user/installations/55/repositories":
            return httpx.Response(
                200,
                json={
                    "repositories": [{"id": 100, "full_name": "fixture-org/repo"}]
                    if state["member"]
                    else []
                },
            )
        if path == "/repos/fixture-org/repo":
            return httpx.Response(
                200,
                json={
                    "id": 100,
                    "full_name": "fixture-org/repo",
                    "permissions": {"push": state["write"]},
                },
            )
        if path == "/repos/fixture-org/repo/pulls":
            return httpx.Response(200, json=[pull(state["sha"])])
        if path == "/repos/fixture-org/repo/pulls/4":
            return httpx.Response(200, json=pull(state["sha"]))
        raise AssertionError("Unexpected upstream route")

    github = GitHubClient(settings, transport=httpx.MockTransport(upstream))
    app_api = FakeApp(state)
    application = create_app(
        settings,
        database=db,
        github=github,
        installation_api=app_api,
        broker_check=lambda: state["queue"],
    )
    with TestClient(application, base_url=settings.backend_origin) as client:
        context = SimpleNamespace(client=client, db=db, state=state, settings=settings, app=app_api)
        yield context
    github.close()
    db.engine.dispose()


def event(context, *, sha=None):
    return {
        "action": "opened",
        "number": 4,
        "repository": {"id": 100, "full_name": "fixture-org/repo"},
        "installation": {"id": 55},
        "pull_request": pull(sha or context.state["sha"]),
        "sender": {"id": 1, "login": "synthetic-user"},
    }


def send(context, payload=None, *, identity=None, event_type="pull_request", signature=None):
    body = json.dumps(payload if payload is not None else event(context)).encode()
    secret = context.settings.webhook_secret.get_secret_value().encode()
    signed = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
    return context.client.post(
        "/api/v1/webhooks/github",
        content=body,
        headers={
            "X-Hub-Signature-256": signature or signed,
            "X-GitHub-Delivery": identity or str(uuid4()),
            "X-GitHub-Event": event_type,
            "Content-Type": "application/json",
        },
    )


def run(context, identity):
    return process_review(
        context.db, context.settings, context.app, MockReviewer(context.settings), identity
    )


def completed(context):
    sign_in(context.client)
    _, repository = discover(context.client)
    response = context.client.get(f"/api/v1/repositories/{repository}/pulls")
    assert response.status_code == 200
    accepted = send(context)
    assert accepted.status_code == 202
    identity = accepted.json()["review_id"]
    assert run(context, identity)["state"] == "completed"
    return identity


def publish(context, identity, *, key=None, ids=None, sha=None, csrf=True):
    token = context.client.get("/api/v1/auth/session").json()["csrf_token"]
    return context.client.post(
        f"/api/v1/reviews/{identity}/publication",
        headers={
            "Origin": context.settings.frontend_origin,
            "X-CSRF-Token": token if csrf else "wrong",
            "Idempotency-Key": key or str(uuid4()),
        },
        json={
            "expected_head_sha": sha or context.state["sha"],
            "approved_finding_ids": ids or ["mock-1"],
        },
    )


def test_durable_event_dispatch_worker_and_explicit_publication(pipeline):
    p = pipeline
    sign_in(p.client)
    discover(p.client)
    response = send(p)
    identity = response.json()["review_id"]
    with p.db.sessions() as db:
        assert db.get(ReviewDispatch, identity)
        pr_id = db.get(ReviewRecord, identity).pr_id
    assert not p.app.posts
    submitted = []
    assert dispatch_pending(p.db, p.settings, submitted.append) == 1
    assert submitted == [identity]
    assert run(p, identity)["state"] == "completed"
    snapshot = p.client.get(f"/api/v1/reviews/{identity}").json()
    assert snapshot["provider_mode"] == "mock"
    assert snapshot["can_publish"] is True
    assert snapshot["findings"][0]["line"] == 1
    assert "synthetic" in snapshot["summary"]
    assert p.client.get(f"/api/v1/prs/{pr_id}/reviews").json()["items"][0]["id"] == identity
    key = str(uuid4())
    assert publish(p, identity, key=key).json()["outcomes"][0]["status"] == "published"
    assert publish(p, identity, key=key).json()["outcomes"][0]["status"] == "already_published"
    assert publish(p, identity).json()["outcomes"][0]["status"] == "already_published"
    assert len(p.app.posts) == 1
    with p.db.sessions() as db:
        assert db.get(ReviewDispatch, identity) is None


def test_delivery_and_commit_deduplication_and_conflict(pipeline):
    p = pipeline
    delivery = str(uuid4())
    first = send(p, identity=delivery).json()["review_id"]
    assert send(p, identity=delivery).json()["duplicate"] is True
    assert send(p).json()["review_id"] == first
    assert send(p, event(p, sha="b" * 40), identity=delivery).status_code == 409
    with p.db.sessions() as db:
        assert db.scalar(select(func.count()).select_from(ReviewRecord)) == 1
        assert (
            db.scalar(select(UsageBudget).where(UsageBudget.scope == "review-repo:100")).count == 1
        )


def test_bad_signature_never_logs_out_browser_or_stores_payload(pipeline):
    p = pipeline
    sign_in(p.client)
    response = send(p, signature="sha256=" + "0" * 64)
    assert response.status_code == 401
    assert "set-cookie" not in response.headers
    assert p.client.get("/api/v1/auth/session").status_code == 200
    with p.db.sessions() as db:
        assert db.scalar(select(WebhookDelivery)) is None


@pytest.mark.parametrize("change", ["head", "number", "installation", "action"])
def test_invalid_event_rolls_back(pipeline, change):
    payload = event(pipeline)
    if change == "head":
        payload["pull_request"]["head"] = {"sha": "invalid"}
    elif change == "number":
        payload["number"] = 5
    elif change == "installation":
        payload["installation"] = []
    else:
        payload["action"] = []
    assert send(pipeline, payload).status_code == 400
    with pipeline.db.sessions() as db:
        assert db.scalar(select(ReviewRecord)) is None
        assert db.scalar(select(WebhookDelivery)) is None


def test_unconfigured_repository_ignored_and_large_event_rejected(pipeline):
    payload = event(pipeline)
    payload["repository"]["id"] = 101
    assert send(pipeline, payload).json()["queued"] is False
    assert send(pipeline, {"padding": "x" * 1_000_000}).status_code == 413


def test_dispatch_failure_keeps_durable_job_and_recovers(pipeline):
    p = pipeline
    identity = send(p).json()["review_id"]

    def unavailable(_identity):
        raise ConnectionError("synthetic failure")

    assert dispatch_pending(p.db, p.settings, unavailable) == 0
    with p.db.sessions() as db:
        item = db.get(ReviewDispatch, identity)
        assert item.attempts == 1
        item.available_at = now() - 1
        db.commit()
    sent = []
    assert dispatch_pending(p.db, p.settings, sent.append) == 1
    assert sent == [identity]


def test_dispatch_can_complete_inline_without_holding_database_lock(pipeline):
    identity = send(pipeline).json()["review_id"]
    assert dispatch_pending(pipeline.db, pipeline.settings, lambda key: run(pipeline, key)) == 1
    with pipeline.db.sessions() as db:
        assert db.get(ReviewRecord, identity).state == "completed"


def test_duplicate_worker_and_stale_commit_do_not_generate_results(pipeline):
    p = pipeline
    identity = send(p).json()["review_id"]
    p.state["sha"] = "b" * 40
    assert run(p, identity)["state"] == "failed"
    assert run(p, identity)["state"] == "not_claimed"
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).findings_json == "[]"


def test_worker_retry_backoff_and_attempt_limit(pipeline):
    p = pipeline
    identity = send(p).json()["review_id"]
    p.app.read_error = IntegrationError("upstream_unavailable", retryable=True)
    assert run(p, identity)["state"] == "pending"
    assert run(p, identity)["state"] == "not_claimed"
    for expected in ["pending", "failed"]:
        with p.db.sessions() as db:
            record = db.get(ReviewRecord, identity)
            record.updated_at = now() - 100
            db.commit()
        assert run(p, identity)["state"] == expected
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).worker_attempts == 3


def test_active_lease_rejects_duplicate_and_expired_lease_recovers(pipeline):
    p = pipeline
    identity = send(p).json()["review_id"]
    with p.db.sessions() as db:
        record = db.get(ReviewRecord, identity)
        record.state, record.lease_token, record.lease_until = (
            "in_progress",
            str(uuid4()),
            now() + 300,
        )
        db.commit()
    assert run(p, identity)["state"] == "not_claimed"
    with p.db.sessions() as db:
        db.get(ReviewRecord, identity).lease_until = now() - 1
        db.commit()
    assert run(p, identity)["state"] == "completed"


def test_permission_revocation_cross_user_and_csrf(pipeline):
    p = pipeline
    identity = completed(p)
    assert publish(p, identity, csrf=False).status_code == 403
    p.state["write"] = False
    assert p.client.get(f"/api/v1/reviews/{identity}").json()["can_publish"] is False
    assert publish(p, identity).status_code == 403
    p.state["member"] = False
    assert p.client.get(f"/api/v1/reviews/{identity}").status_code == 403
    p.state["member"], p.state["profile_id"] = True, 2
    sign_in(p.client)
    assert p.client.get(f"/api/v1/reviews/{identity}").status_code == 403
    assert not p.app.posts


def test_publication_rejects_changed_head_and_invalid_selection(pipeline):
    p = pipeline
    identity = completed(p)
    assert publish(p, identity, ids=["nonexistent"]).status_code == 400
    assert publish(p, identity, ids=["mock-1", "mock-1"]).status_code == 422
    p.state["app_sha"] = "b" * 40
    assert publish(p, identity).status_code == 409
    p.state["sha"] = "b" * 40
    assert p.client.get(f"/api/v1/reviews/{identity}").json()["can_publish"] is False
    assert publish(p, identity).status_code == 409
    assert not p.app.posts


def test_uncertain_publication_never_blindly_reposts_and_snapshot_reconciles(pipeline):
    p = pipeline
    identity = completed(p)
    p.app.error = IntegrationError("connection_lost_after_send", uncertain=True)
    assert publish(p, identity).json()["outcomes"][0]["status"] == "failed"
    p.app.error = None
    assert publish(p, identity).json()["outcomes"][0]["status"] == "failed"
    assert len(p.app.posts) == 1
    p.app.confirmed["mock-1"] = 9001
    snapshot = p.client.get(f"/api/v1/reviews/{identity}").json()
    assert snapshot["publication"][0]["status"] == "published"
    assert publish(p, identity).json()["outcomes"][0]["status"] == "already_published"
    assert len(p.app.posts) == 1


def test_definite_failure_can_retry_but_success_is_never_reposted(pipeline):
    p = pipeline
    identity = completed(p)
    p.app.error = IntegrationError("github_rejected")
    assert publish(p, identity).json()["outcomes"][0]["status"] == "failed"
    p.app.error = None
    assert publish(p, identity).json()["outcomes"][0]["status"] == "published"
    assert len(p.app.posts) == 2


def test_publication_lease_and_reused_key_conflict(pipeline):
    p = pipeline
    identity = completed(p)
    with p.db.sessions() as db:
        record = db.get(ReviewRecord, identity)
        findings = json.loads(record.findings_json)
        findings.append({**findings[0], "id": "second"})
        record.findings_json = json.dumps(findings)
        record.publication_until = now() + 100
        db.commit()
    assert publish(p, identity).status_code == 409
    with p.db.sessions() as db:
        db.get(ReviewRecord, identity).publication_until = 0
        db.commit()
    key = str(uuid4())
    assert publish(p, identity, key=key).status_code == 200
    assert publish(p, identity, key=key, ids=["second"]).status_code == 409


def test_limits_reject_without_extra_jobs_or_posts(pipeline):
    p = pipeline
    p.settings.max_review_jobs_repo_day = 1
    identity = completed(p)
    limited = send(p, event(p, sha="b" * 40))
    assert limited.status_code == 429
    assert int(limited.headers["retry-after"]) > 0
    p.settings.max_publications_repo_day = 1
    p.app.error = IntegrationError("rejected")
    assert publish(p, identity).status_code == 200
    assert publish(p, identity).status_code == 429
    assert len(p.app.posts) == 1
    p.settings.max_review_reads_user_hour = 1
    assert p.client.get(f"/api/v1/reviews/{identity}").status_code == 429


def test_installation_suspend_and_oauth_revocation(pipeline):
    p = pipeline
    sign_in(p.client)
    discover(p.client)
    identity = send(p).json()["review_id"]
    assert (
        send(
            p, {"action": "suspend", "installation": {"id": 55}}, event_type="installation"
        ).status_code
        == 202
    )
    assert run(p, identity)["state"] == "not_claimed"
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).state == "failed"
    assert (
        send(
            p, {"action": "revoked", "sender": {"id": 1}}, event_type="github_app_authorization"
        ).status_code
        == 202
    )
    assert p.client.get("/api/v1/auth/session").status_code == 401


def test_retention_is_dry_run_by_default_and_preserves_pending(pipeline):
    p = pipeline
    identity = completed(p)
    publish(p, identity)
    with p.db.sessions() as db:
        old = db.get(ReviewRecord, identity)
        old.created_at = now() - 20 * 86400
        pending = ReviewRecord(pr_id=old.pr_id, reviewed_sha="b" * 40, created_at=old.created_at)
        db.add(pending)
        db.commit()
        pending_id = pending.id
    assert cleanup(p.db, p.settings)["review_content"] == 1
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity)
    assert cleanup(p.db, p.settings, apply=True)["review_content"] == 1
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).purged_at is not None
        assert db.get(ReviewRecord, identity).findings_json == "[]"
        assert db.get(ReviewRecord, pending_id)
        assert db.scalar(select(PublicationReceipt)) is None
    assert cleanup(p.db, p.settings)["review_content"] == 0
    assert send(p).json()["review_id"] == identity
    assert publish(p, identity).status_code == 409


def test_readiness_exposes_no_connection_details(pipeline):
    assert pipeline.client.get("/api/v1/ready").json()["queue"] == "ready"
    pipeline.state["queue"] = False
    response = pipeline.client.get("/api/v1/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}


def test_partial_publication_preserves_confirmed_findings(pipeline):
    p = pipeline
    identity = completed(p)
    assert publish(p, identity).json()["outcomes"][0]["status"] == "published"
    with p.db.sessions() as db:
        record = db.get(ReviewRecord, identity)
        existing = json.loads(record.findings_json)[0]
        record.findings_json = json.dumps([existing, {**existing, "id": "second"}])
        db.commit()
    p.app.error = IntegrationError("rejected")
    outcomes = publish(p, identity, ids=["mock-1", "second"]).json()["outcomes"]
    assert [item["status"] for item in outcomes] == ["already_published", "failed"]
    assert p.app.posts[-1] == ["second"]
    p.app.error = None
    outcomes = publish(p, identity, ids=["mock-1", "second"]).json()["outcomes"]
    assert [item["status"] for item in outcomes] == ["already_published", "published"]
    assert p.app.posts[-1] == ["second"]


def test_worker_does_not_overwrite_lost_lease(pipeline):
    p = pipeline
    identity = send(p).json()["review_id"]

    class SlowProvider:
        mode = "mock"

        def review(self, files):
            with p.db.sessions() as db:
                record = db.get(ReviewRecord, identity)
                record.lease_token = str(uuid4())
                db.commit()
            return MockReviewer(p.settings).review(files)

    result = process_review(p.db, p.settings, p.app, SlowProvider(), identity)
    assert result["state"] == "lease_lost"
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).findings_json == "[]"


@pytest.mark.parametrize(
    "url",
    [
        "redis://remote.invalid/0",
        "redis://localhost/1",
        "redis://user:password@localhost/0",
        "redis://localhost:0/0",
        "redis://localhost/0?option=x",
    ],
)
def test_pipeline_rejects_external_or_unbounded_broker_options(pipeline, url):
    from pydantic import ValidationError

    values = pipeline.settings.model_dump() | {"broker_url": url}
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **values)


def test_pipeline_cors_accepts_only_trusted_browser_headers(pipeline):
    response = pipeline.client.options(
        "/api/v1/reviews/example/publication",
        headers={
            "Origin": pipeline.settings.frontend_origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "X-CSRF-Token,Idempotency-Key,Content-Type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-credentials"] == "true"
    assert (
        pipeline.client.options(
            "/api/v1/reviews/example/publication",
            headers={
                "Origin": "https://untrusted.invalid",
                "Access-Control-Request-Method": "POST",
            },
        ).status_code
        == 400
    )


def test_migration_matches_models_and_can_roll_back(pipeline):
    from sqlalchemy import inspect

    migration = Config("alembic.ini")
    with pipeline.db.engine.begin() as connection:
        migration.attributes["connection"] = connection
        command.check(migration)
        command.downgrade(migration, "0001")
        assert "reviews" not in inspect(connection).get_table_names()
        command.upgrade(migration, "head")
        command.check(migration)


def test_signed_replay_targets_only_configured_loopback_api(pipeline):
    from codesentinel_api.replay import replay

    def upstream(request):
        assert str(request.url) == "http://localhost:8000/api/v1/webhooks/github"
        signature = (
            "sha256="
            + hmac.new(
                pipeline.settings.webhook_secret.get_secret_value().encode(),
                request.content,
                hashlib.sha256,
            ).hexdigest()
        )
        assert request.headers["x-hub-signature-256"] == signature
        assert json.loads(request.content)["repository"]["id"] == 100
        return httpx.Response(202, json={"accepted": True, "review_id": "synthetic-review"})

    response = replay(
        pipeline.settings,
        repository_id=100,
        repository="fixture-org/repo",
        installation_id=55,
        number=4,
        sha="a" * 40,
        sender_id=1,
        transport=httpx.MockTransport(upstream),
    )
    assert response == {"accepted": True, "review_id": "synthetic-review"}


def test_production_task_configuration_and_synchronous_wrapper(pipeline, monkeypatch):
    import importlib
    import sys

    p = pipeline
    identity = send(p).json()["review_id"]
    for name, value in p.settings.model_dump().items():
        if value is None:
            continue
        if hasattr(value, "get_secret_value"):
            value = value.get_secret_value()
        if isinstance(value, (list, bool)):
            value = json.dumps(value)
        monkeypatch.setenv("CODESENTINEL_" + name.upper(), str(value))
    module = importlib.import_module("codesentinel_api.tasks")
    monkeypatch.setattr(module, "Database", lambda _url: p.db)
    monkeypatch.setattr(module, "InstallationAPI", lambda _config: p.app)
    try:
        config = module.celery_app.conf
        assert config.accept_content == ["json"]
        assert config.result_backend is None
        assert config.task_acks_late is True
        assert config.worker_prefetch_multiplier == 1
        assert config.task_time_limit < p.settings.worker_lease_seconds
        assert module.run_review.run(identity)["state"] == "completed"
        assert p.app.closed is True
    finally:
        module.celery_app.close()
        sys.modules.pop("codesentinel_api.tasks", None)


def test_cleanup_preserves_active_publication_lease(pipeline):
    p = pipeline
    identity = completed(p)
    with p.db.sessions() as db:
        record = db.get(ReviewRecord, identity)
        record.created_at = now() - 20 * 86400
        record.publication_until = now() + 100
        db.commit()
    assert cleanup(p.db, p.settings, apply=True)["review_content"] == 0
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).purged_at is None


def test_head_change_during_provider_discards_output(pipeline):
    p = pipeline
    identity = send(p).json()["review_id"]

    class ChangingHeadProvider:
        mode = "mock"

        def review(self, files):
            p.state["sha"] = "b" * 40
            return MockReviewer(p.settings).review(files)

    assert (
        process_review(p.db, p.settings, p.app, ChangingHeadProvider(), identity)["state"]
        == "failed"
    )
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).findings_json == "[]"


def test_exhausted_dispatch_becomes_visible_failure(pipeline):
    p = pipeline
    identity = send(p).json()["review_id"]
    with p.db.sessions() as db:
        db.get(ReviewDispatch, identity).attempts = p.settings.max_dispatch_attempts
        db.commit()
    sent = []
    assert dispatch_pending(p.db, p.settings, sent.append) == 0
    assert sent == []
    with p.db.sessions() as db:
        assert db.get(ReviewRecord, identity).state == "failed"
        assert db.get(ReviewDispatch, identity) is None
