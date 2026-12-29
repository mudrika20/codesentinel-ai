from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Response

from codesentinel_api.schemas import (
    Finding,
    Repository,
    RepositoryPage,
    ReviewResults,
    ReviewStatus,
)

DEMO_HEADERS = {"X-CodeSentinel-Mode": "demo", "Cache-Control": "no-store"}
DEMO_REVIEW_ID = "review_demo"
DEMO_SHA = "a" * 40


def mark_demo_response(response: Response) -> None:
    response.headers.update(DEMO_HEADERS)


router = APIRouter(
    prefix="/api/v1",
    tags=["Synthetic demo data"],
    dependencies=[Depends(mark_demo_response)],
)


def require_demo_pr(pr_id: str) -> None:
    if pr_id != "pr_demo":
        raise HTTPException(
            status_code=404,
            detail="Unknown demo pull request. Use pr_demo.",
            headers=DEMO_HEADERS,
        )


@router.get("/repositories", response_model=RepositoryPage)
def list_repositories() -> RepositoryPage:
    return RepositoryPage(items=[Repository(id="repo_demo", full_name="example/demo")])


@router.get("/prs/{pr_id}/status", response_model=ReviewStatus)
def get_review_status(pr_id: str) -> ReviewStatus:
    require_demo_pr(pr_id)
    return ReviewStatus(
        review_id=DEMO_REVIEW_ID,
        state="completed",
        reviewed_sha=DEMO_SHA,
        updated_at=datetime(2026, 12, 29, 10, 0, tzinfo=UTC),
    )


@router.get("/prs/{pr_id}/results", response_model=ReviewResults)
def get_review_results(pr_id: str) -> ReviewResults:
    require_demo_pr(pr_id)
    return ReviewResults(
        review_id=DEMO_REVIEW_ID,
        reviewed_sha=DEMO_SHA,
        findings=[
            Finding(
                id="finding_demo",
                severity="warning",
                path="src/example.ts",
                line=12,
                message="Handle the empty input case.",
            )
        ],
    )
