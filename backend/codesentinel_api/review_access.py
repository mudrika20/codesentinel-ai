from dataclasses import dataclass

from codesentinel_api.auth import access_token
from codesentinel_api.errors import ApiError
from codesentinel_api.github import GitHubPull, GitHubRepository, RepositoryList
from codesentinel_api.models import (
    Installation,
    PullRequestRecord,
    RepositoryAccess,
    RepositoryRecord,
)
from codesentinel_api.quotas import claim_budget


@dataclass
class PullAccess:
    pr: PullRequestRecord
    repository: RepositoryRecord
    installation: Installation
    head_sha: str
    can_write: bool
    open: bool


def authorize_pull(request, db, actor, pr_id: str):
    pr = db.get(PullRequestRecord, pr_id)
    if pr is None:
        raise ApiError(403, "review_access_denied", "This pull request is not accessible.")
    grant = db.get(RepositoryAccess, (actor.user_id, pr.repository_id))
    if grant is None:
        raise ApiError(403, "review_access_denied", "Discover an authorized repository first.")
    repository = db.get(RepositoryRecord, pr.repository_id)
    installation = db.get(Installation, repository.installation_id)
    if not installation.active:
        raise ApiError(403, "installation_inactive", "Installation access is unavailable.")
    config = request.app.state.settings
    claim_budget(db, f"review-read:{actor.user_id}", config.max_review_reads_user_hour, hourly=True)
    db.commit()
    try:
        token = access_token(request, actor)
        membership, _ = request.app.state.github.get(
            token,
            f"/user/installations/{installation.github_id}/repositories",
            {"page": grant.discovery_page, "per_page": 30},
        )
        current = next(
            (
                item
                for item in RepositoryList.model_validate(membership).repositories
                if item.id == repository.github_id
            ),
            None,
        )
        if current is None:
            raise ApiError(
                403, "repository_access_changed", "Refresh your authorized repository list."
            )
        detail, _ = request.app.state.github.get(token, f"/repos/{current.full_name}")
        if GitHubRepository.model_validate(detail).id != repository.github_id:
            raise ApiError(403, "repository_access_changed", "Repository identity changed.")
        pull, _ = request.app.state.github.get(
            token, f"/repos/{current.full_name}/pulls/{pr.number}"
        )
        pull = GitHubPull.model_validate(pull)
        permissions = detail.get("permissions") or {}
        if not isinstance(permissions, dict) or pull.number != pr.number:
            raise ApiError(502, "github_invalid_response", "GitHub returned invalid access data.")
        can_write = any(permissions.get(name) is True for name in ("push", "maintain", "admin"))
    except ApiError as error:
        if error.status == 401:
            db.delete(actor)
            db.commit()
        raise
    repository.full_name = current.full_name
    pr.head_sha, pr.state = pull.head.sha, pull.state
    db.commit()
    return PullAccess(pr, repository, installation, pull.head.sha, can_write, pull.state == "open")
