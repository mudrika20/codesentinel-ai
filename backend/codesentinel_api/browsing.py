from fastapi import APIRouter, Request
from sqlalchemy import select

from codesentinel_api.auth import DB, Actor, access_token
from codesentinel_api.errors import ApiError
from codesentinel_api.github import GitHubPull, InstallationList, RepositoryList
from codesentinel_api.live_schemas import (
    InstallationPage,
    InstallationSummary,
    PullPage,
    PullSummary,
)
from codesentinel_api.models import (
    Installation,
    InstallationAccess,
    PullRequestRecord,
    RepositoryAccess,
    RepositoryRecord,
)
from codesentinel_api.pagination import PAGE_SIZE, next_cursor, read_cursor
from codesentinel_api.schemas import Repository, RepositoryPage

router = APIRouter(prefix="/api/v1", tags=["Authorized GitHub browsing"])


def read_github(request: Request, db: DB, actor, path: str, page: int):
    params = {"page": page, "per_page": PAGE_SIZE}
    if path.endswith("/pulls"):
        params.update(state="open", sort="updated", direction="desc")
    try:
        return request.app.state.github.get(
            access_token(request, actor),
            path,
            params,
        )
    except ApiError as error:
        if error.status == 401:
            db.delete(actor)
            db.commit()
        raise


@router.get("/installations", response_model=InstallationPage)
def installations(request: Request, actor: Actor, db: DB, cursor: str | None = None):
    page = read_cursor(cursor, "installations")
    data, more = read_github(request, db, actor, "/user/installations", page)
    items = []
    for item in InstallationList.model_validate(data).installations:
        if item.app_id != request.app.state.settings.github_app_id or item.suspended_at:
            continue
        record = db.scalar(select(Installation).where(Installation.github_id == item.id))
        if record is None:
            record = Installation(github_id=item.id, account_login=item.account.login)
            db.add(record)
            db.flush()
        record.account_login = item.account.login
        if db.get(InstallationAccess, (actor.user_id, record.id)) is None:
            db.add(InstallationAccess(user_id=actor.user_id, installation_id=record.id))
        items.append(InstallationSummary(id=record.id, account_login=record.account_login))
    db.commit()
    return InstallationPage(items=items, next_cursor=next_cursor(page, more, "installations"))


@router.get("/repositories", response_model=RepositoryPage)
def repositories(
    request: Request,
    actor: Actor,
    db: DB,
    installation_id: str,
    cursor: str | None = None,
):
    grant = db.get(InstallationAccess, (actor.user_id, installation_id))
    if grant is None:
        raise ApiError(
            403, "installation_access_denied", "Discover an authorized installation first."
        )
    installation = db.get(Installation, installation_id)
    page = read_cursor(cursor, installation_id)
    data, more = read_github(
        request,
        db,
        actor,
        f"/user/installations/{installation.github_id}/repositories",
        page,
    )
    items = []
    for item in RepositoryList.model_validate(data).repositories:
        record = db.scalar(select(RepositoryRecord).where(RepositoryRecord.github_id == item.id))
        if record is None:
            record = RepositoryRecord(
                github_id=item.id, installation_id=installation.id, full_name=item.full_name
            )
            db.add(record)
            db.flush()
        record.full_name, record.installation_id = item.full_name, installation.id
        access = db.get(RepositoryAccess, (actor.user_id, record.id))
        if access is None:
            access = RepositoryAccess(
                user_id=actor.user_id, repository_id=record.id, discovery_page=page
            )
            db.add(access)
        access.discovery_page = page
        items.append(Repository(id=record.id, full_name=record.full_name))
    db.commit()
    return RepositoryPage(items=items, next_cursor=next_cursor(page, more, installation_id))


@router.get("/repositories/{repository_id}/pulls", response_model=PullPage)
def pulls(request: Request, actor: Actor, db: DB, repository_id: str, cursor: str | None = None):
    access = db.get(RepositoryAccess, (actor.user_id, repository_id))
    if access is None:
        raise ApiError(403, "repository_access_denied", "Discover an authorized repository first.")
    repository = db.get(RepositoryRecord, repository_id)
    installation = db.get(Installation, repository.installation_id)
    membership_data, _ = read_github(
        request,
        db,
        actor,
        f"/user/installations/{installation.github_id}/repositories",
        access.discovery_page,
    )
    current = next(
        (
            item
            for item in RepositoryList.model_validate(membership_data).repositories
            if item.id == repository.github_id
        ),
        None,
    )
    if current is None:
        raise ApiError(403, "repository_access_changed", "Refresh your repository list.")
    repository.full_name = current.full_name
    page = read_cursor(cursor, repository_id)
    data, more = read_github(request, db, actor, f"/repos/{current.full_name}/pulls", page)
    if not isinstance(data, list):
        raise ApiError(502, "github_invalid_response", "GitHub returned invalid PR data.")
    items = []
    for raw in data:
        item = GitHubPull.model_validate(raw)
        record = db.scalar(
            select(PullRequestRecord).where(
                PullRequestRecord.repository_id == repository.id,
                PullRequestRecord.number == item.number,
            )
        )
        if record is None:
            record = PullRequestRecord(
                repository_id=repository.id,
                number=item.number,
                title=item.title,
                state=item.state,
                head_sha=item.head.sha,
            )
            db.add(record)
            db.flush()
        record.title, record.state, record.head_sha = item.title, item.state, item.head.sha
        items.append(
            PullSummary(
                id=record.id,
                number=record.number,
                title=record.title,
                state=record.state,
                head_sha=record.head_sha,
            )
        )
    db.commit()
    return PullPage(items=items, next_cursor=next_cursor(page, more, repository_id))
