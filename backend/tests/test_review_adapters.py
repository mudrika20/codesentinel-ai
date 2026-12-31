import json
from types import SimpleNamespace

import httpx2 as httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from pydantic import ValidationError

from codesentinel_api.config import Settings
from codesentinel_api.installation_api import (
    ChangedFile,
    InstallationAPI,
    IntegrationError,
    Target,
    added_lines,
    comment_body,
    marker,
)
from codesentinel_api.models import now
from codesentinel_api.providers import LocalReviewer, MockReviewer, validate_output
from codesentinel_api.review_schemas import ReviewerOutput, ReviewFinding

TARGET = Target(55, 100, "fixture-org/repo", 4)
FILES = [ChangedFile(filename="example.py", patch="@@ -1,2 +1,2 @@\n unchanged\n-old\n+new")]


@pytest.fixture(scope="module")
def app_key():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    ), key.public_key()


def configuration(**changes):
    values = dict(
        github_app_id=123,
        github_app_slug="fixture-app",
        max_review_files=20,
        max_diff_characters=30000,
        max_findings=5,
        local_model="installed-test-model",
        local_model_origin="http://127.0.0.1:11434",
    )
    return SimpleNamespace(**(values | changes))


def finding(**changes):
    return ReviewFinding.model_validate(
        dict(
            id="test-1",
            severity="info",
            path="example.py",
            line=2,
            message="Inspect this changed line.",
        )
        | changes
    )


def test_installation_token_has_short_lifetime_and_repository_permissions(app_key):
    private_key, public_key = app_key
    calls = []

    def upstream(request):
        claims = jwt.decode(
            request.headers["authorization"].removeprefix("Bearer "),
            public_key,
            algorithms=["RS256"],
            issuer="123",
        )
        assert claims["exp"] - claims["iat"] == 600
        assert claims["exp"] <= now() + 540
        calls.append(json.loads(request.content))
        assert request.url.path == "/app/installations/55/access_tokens"
        return httpx.Response(201, json={"token": "synthetic-variable-length-token"})

    api = InstallationAPI(
        configuration(), private_key=private_key, transport=httpx.MockTransport(upstream)
    )
    try:
        assert api.token(TARGET) == "synthetic-variable-length-token"
        api.token(TARGET, write=True)
        assert calls == [
            {"repository_ids": [100], "permissions": {"contents": "read", "pull_requests": "read"}},
            {
                "repository_ids": [100],
                "permissions": {"contents": "read", "pull_requests": "write"},
            },
        ]
    finally:
        api.close()


@pytest.mark.parametrize("case", ["too_many", "missing_patch", "truncated", "too_large", "more"])
def test_diff_limits_fail_closed(app_key, case):
    item = {"filename": "example.py", "patch": "+new", "additions": 1, "deletions": 0}
    data, headers = [item], {}
    settings = configuration()
    if case == "too_many":
        data *= 21
    elif case == "missing_patch":
        item.pop("patch")
    elif case == "truncated":
        item["additions"] = 2
    elif case == "too_large":
        settings.max_diff_characters = 1
    else:
        headers["link"] = '<https://api.github.com/ignored>; rel="next"'
    api = InstallationAPI(
        settings,
        private_key=app_key[0],
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=data, headers=headers)),
    )
    try:
        with pytest.raises(IntegrationError):
            api.files(TARGET, "synthetic-token")
    finally:
        api.close()


def test_added_lines_and_provider_grounding():
    assert added_lines(FILES[0].patch) == {2}
    output = MockReviewer(configuration()).review(FILES)
    assert output.findings[0].line == 2
    assert "synthetic" in output.summary
    with pytest.raises(IntegrationError):
        validate_output({"summary": "test", "findings": [finding(line=1)]}, FILES, 5)
    with pytest.raises(ValidationError):
        ReviewerOutput(summary="test", findings=[finding(), finding()])


@pytest.mark.parametrize(
    "mode", ["valid", "invalid_json", "ungrounded", "cloud", "timeout", "oversized"]
)
def test_local_model_has_no_cloud_or_mock_fallback(mode):
    calls = []

    def upstream(request):
        calls.append(request)
        assert request.url.host == "127.0.0.1"
        if request.url.path == "/api/show":
            metadata = {"model_info": {"general.architecture": "fixture"}}
            if mode == "cloud":
                metadata["remote_host"] = "https://cloud.invalid"
            return httpx.Response(200, json=metadata)
        if mode == "timeout":
            raise httpx.ReadTimeout("synthetic")
        if mode == "oversized":
            return httpx.Response(200, content="x" * 70000)
        output = {
            "summary": "local fixture",
            "findings": [finding(line=1 if mode == "ungrounded" else 2).model_dump()],
        }
        body = "invalid" if mode == "invalid_json" else json.dumps(output)
        return httpx.Response(200, json={"message": {"content": body}})

    provider = LocalReviewer(configuration(), transport=httpx.MockTransport(upstream))
    if mode == "valid":
        assert provider.review(FILES).findings[0].id == "test-1"
        sent = json.loads(calls[-1].content)
        assert sent["stream"] is False
        assert sent["options"]["num_predict"] == 1024
        assert "tools" not in sent
    else:
        with pytest.raises(IntegrationError):
            provider.review(FILES)
        if mode == "cloud":
            assert len(calls) == 1


def test_comment_content_is_labelled_and_escaped():
    body = comment_body(
        "review-id", finding(message="<script>@everyone **bold**", suggestion="`````\nraw"), "mock"
    )
    assert "synthetic finding" in body
    assert "\\<script\\>" in body
    assert "    `````" in body
    assert marker("review-id", "test-1") in body


@pytest.mark.parametrize("ack", [201, 500, 422, "malformed", "timeout"])
def test_batch_publication_validates_acknowledgement_and_uncertainty(app_key, ack):
    calls = []

    def upstream(request):
        calls.append(json.loads(request.content))
        if ack == "timeout":
            raise httpx.ReadTimeout("synthetic")
        return httpx.Response(
            201 if ack == "malformed" else ack, json={} if ack == "malformed" else {"id": 7}
        )

    api = InstallationAPI(
        configuration(), private_key=app_key[0], transport=httpx.MockTransport(upstream)
    )
    try:
        if ack == 201:
            assert api.publish(TARGET, "synthetic", "review-id", "a" * 40, [finding()], "mock") == 7
        else:
            with pytest.raises(IntegrationError) as error:
                api.publish(TARGET, "synthetic", "review-id", "a" * 40, [finding()], "mock")
            assert error.value.uncertain == (ack != 422)
        assert calls[0]["event"] == "COMMENT"
        assert calls[0]["commit_id"] == "a" * 40
        assert calls[0]["comments"][0]["side"] == "RIGHT"
    finally:
        api.close()


def test_reconciliation_ignores_spoofed_markers_and_other_commits(app_key):
    valid = {
        "id": 8,
        "body": marker("review-id", "test-1"),
        "path": "example.py",
        "original_line": 2,
        "original_commit_id": "a" * 40,
        "user": {"type": "Bot", "login": "fixture-app[bot]"},
        "performed_via_github_app": {"id": 123},
    }
    values = [
        {**valid, "id": 4, "user": {"type": "User", "login": "fixture-app[bot]"}},
        {**valid, "id": 5, "original_commit_id": "b" * 40},
        {**valid, "id": 6, "performed_via_github_app": {"id": 999}},
        valid,
    ]
    api = InstallationAPI(
        configuration(),
        private_key=app_key[0],
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=values)),
    )
    try:
        assert api.reconcile(TARGET, "synthetic", "review-id", "a" * 40, [finding()]) == {
            "test-1": 8
        }
    finally:
        api.close()


@pytest.mark.parametrize(
    "changes",
    [
        {"pipeline_enabled": True},
        {"publication_enabled": True},
        {"review_provider": "cloud"},
        {"max_findings": 0},
    ],
)
def test_unsafe_or_incomplete_configuration_is_rejected(changes):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **changes)
