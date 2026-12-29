import pytest
from fastapi.testclient import TestClient

from codesentinel_api.config import Settings
from codesentinel_api.main import create_app


def test_default_app_only_exposes_health():
    config = Settings(_env_file=None, environment="test", demo_enabled=False)
    with TestClient(create_app(config)) as client:
        assert client.get("/api/v1/health").json() == {"status": "ok", "mode": "development"}
        assert client.get("/api/v1/repositories").status_code == 404
        paths = client.get("/openapi.json").json()["paths"]
        assert set(paths) == {"/api/v1/health"}


def test_demo_repository_shape_and_label(demo_client):
    response = demo_client.get("/api/v1/repositories")
    assert response.status_code == 200
    assert response.json() == {
        "items": [{"id": "repo_demo", "full_name": "example/demo"}],
        "next_cursor": None,
    }
    assert response.headers["X-CodeSentinel-Mode"] == "demo"
    assert response.headers["Cache-Control"] == "no-store"


def test_demo_status_and_results_describe_the_same_completed_review(demo_client):
    status_response = demo_client.get("/api/v1/prs/pr_demo/status")
    results_response = demo_client.get("/api/v1/prs/pr_demo/results")
    assert status_response.status_code == results_response.status_code == 200
    status = status_response.json()
    results = results_response.json()
    assert status["state"] == "completed"
    assert status["review_id"] == results["review_id"] == "review_demo"
    assert status["reviewed_sha"] == results["reviewed_sha"] == "a" * 40
    assert status["updated_at"] == "2026-12-29T10:00:00Z"
    assert results["findings"] == [
        {
            "id": "finding_demo",
            "severity": "warning",
            "path": "src/example.ts",
            "line": 12,
            "message": "Handle the empty input case.",
        }
    ]
    assert status_response.headers["X-CodeSentinel-Mode"] == "demo"
    assert results_response.headers["X-CodeSentinel-Mode"] == "demo"
    assert demo_client.get("/api/v1/health").json()["mode"] == "demo"


@pytest.mark.parametrize("endpoint", ["status", "results"])
def test_unknown_pr_does_not_return_fake_success(demo_client, endpoint):
    response = demo_client.get(f"/api/v1/prs/not_a_real_pr/{endpoint}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Unknown demo pull request. Use pr_demo."}
    assert response.headers["X-CodeSentinel-Mode"] == "demo"


def test_cors_allows_only_the_configured_origin(demo_client):
    allowed = demo_client.get("/api/v1/repositories", headers={"Origin": "http://localhost:5173"})
    assert allowed.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"
    assert "X-CodeSentinel-Mode" in allowed.headers["Access-Control-Expose-Headers"]
    assert "Access-Control-Allow-Credentials" not in allowed.headers
    blocked = demo_client.get(
        "/api/v1/repositories", headers={"Origin": "https://unrelated.example"}
    )
    assert "Access-Control-Allow-Origin" not in blocked.headers


@pytest.mark.parametrize("method,expected_status", [("GET", 200), ("POST", 400)])
def test_cors_preflight_only_allows_reads(demo_client, method, expected_status):
    response = demo_client.options(
        "/api/v1/repositories",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": method,
        },
    )
    assert response.status_code == expected_status


def test_demo_has_no_write_operations(demo_client):
    assert demo_client.post("/api/v1/repositories").status_code == 405
    paths = demo_client.get("/openapi.json").json()["paths"]
    assert len(paths) == 4
    assert all(set(operations) == {"get"} for operations in paths.values())
