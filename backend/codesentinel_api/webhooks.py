import hashlib
import hmac
import json
from uuid import UUID

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from codesentinel_api.auth import DB
from codesentinel_api.errors import ApiError
from codesentinel_api.github import GitHubRepository, GitHubUser, Head
from codesentinel_api.models import (
    Installation,
    PullRequestRecord,
    RepositoryRecord,
    ReviewDispatch,
    ReviewRecord,
    User,
    UserSession,
    WebhookDelivery,
    now,
)
from codesentinel_api.quotas import claim_budget

router = APIRouter(prefix="/api/v1/webhooks", tags=["Verified GitHub events"])


class EventPull(BaseModel):
    number: int = Field(gt=0)
    title: str = Field(max_length=2000)
    state: str
    head: Head


class PullEvent(BaseModel):
    action: str
    number: int = Field(gt=0)
    repository: GitHubRepository
    installation: dict
    pull_request: EventPull
    sender: GitHubUser


def record_pull(db, config, event: PullEvent):
    sha = event.pull_request.head.sha
    if len(sha) != 40 or any(letter not in "0123456789abcdef" for letter in sha):
        raise ApiError(400, "invalid_event", "A valid PR commit is required.")
    installation_id = event.installation.get("id")
    if (
        not isinstance(installation_id, int)
        or installation_id <= 0
        or event.number != event.pull_request.number
    ):
        raise ApiError(400, "invalid_event", "GitHub event identity is invalid.")
    installation = db.scalar(select(Installation).where(Installation.github_id == installation_id))
    if installation is None:
        installation = Installation(
            github_id=installation_id, account_login=event.repository.full_name.split("/")[0]
        )
        db.add(installation)
        db.flush()
    if not installation.active:
        raise ApiError(403, "installation_inactive", "The installation is not active.")
    repository = db.scalar(
        select(RepositoryRecord).where(RepositoryRecord.github_id == event.repository.id)
    )
    if repository is None:
        repository = RepositoryRecord(
            github_id=event.repository.id,
            full_name=event.repository.full_name,
            installation_id=installation.id,
        )
        db.add(repository)
        db.flush()
    repository.full_name, repository.installation_id = event.repository.full_name, installation.id
    pr = db.scalar(
        select(PullRequestRecord).where(
            PullRequestRecord.repository_id == repository.id,
            PullRequestRecord.number == event.number,
        )
    )
    if pr is None:
        pr = PullRequestRecord(
            repository_id=repository.id,
            number=event.number,
            title=event.pull_request.title,
            state="open",
            head_sha=sha,
        )
        db.add(pr)
        db.flush()
    pr.head_sha, pr.title = sha, event.pull_request.title
    pr.state = "open"
    existing = db.scalar(
        select(ReviewRecord).where(ReviewRecord.pr_id == pr.id, ReviewRecord.reviewed_sha == sha)
    )
    if existing:
        return existing
    claim_budget(db, f"review-repo:{repository.github_id}", config.max_review_jobs_repo_day)
    claim_budget(db, f"review-user:{event.sender.id}", config.max_review_jobs_user_day)
    review = ReviewRecord(
        pr_id=pr.id,
        reviewed_sha=sha,
        provider_mode="mock" if config.review_provider == "mock" else "live",
    )
    db.add(review)
    db.flush()
    db.add(ReviewDispatch(review_id=review.id))
    return review


def installation_event(db, payload):
    if not isinstance(payload.get("installation"), dict):
        raise ApiError(400, "invalid_event", "Installation identity is required.")
    identity = payload["installation"].get("id")
    if type(identity) is not int or identity <= 0:
        raise ApiError(400, "invalid_event", "A positive installation identity is required.")
    installation = db.scalar(select(Installation).where(Installation.github_id == identity))
    if not installation:
        return
    action = payload.get("action")
    if action in {"deleted", "suspend"}:
        installation.active = False
        repo_ids = select(RepositoryRecord.id).where(
            RepositoryRecord.installation_id == installation.id
        )
        pr_ids = select(PullRequestRecord.id).where(PullRequestRecord.repository_id.in_(repo_ids))
        db.execute(
            update(ReviewRecord)
            .where(
                ReviewRecord.pr_id.in_(pr_ids), ReviewRecord.state.in_(["pending", "in_progress"])
            )
            .values(state="failed", failure="Installation access was removed.", updated_at=now())
        )
    elif action in {"created", "unsuspend"}:
        installation.active = True


@router.post("/github", status_code=202)
async def receive(request: Request, db: DB):
    config = request.app.state.settings
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > 1_000_000:
            raise ApiError(413, "event_too_large", "The webhook payload is too large.")
    expected = (
        "sha256="
        + hmac.new(
            config.webhook_secret.get_secret_value().encode(), body, hashlib.sha256
        ).hexdigest()
    )
    signature = request.headers.get("x-hub-signature-256", "")
    if not hmac.compare_digest(signature.encode(), expected.encode()):
        raise ApiError(401, "invalid_signature", "The webhook signature could not be verified.")
    delivery_id = request.headers.get("x-github-delivery", "")
    try:
        UUID(delivery_id)
    except (ValueError, AttributeError):
        raise ApiError(400, "invalid_delivery", "A GitHub delivery ID is required.") from None
    event_type = request.headers.get("x-github-event", "")
    if not event_type or len(event_type) > 50:
        raise ApiError(400, "invalid_event", "A valid GitHub event type is required.")
    fingerprint = hashlib.sha256(event_type.encode() + b":" + body).hexdigest()
    return await run_in_threadpool(
        accept_delivery, db, config, delivery_id, event_type, fingerprint, body
    )


def accept_delivery(db, config, delivery_id, event_type, fingerprint, body):
    previous = db.get(WebhookDelivery, delivery_id)
    if previous:
        if previous.payload_hash != fingerprint:
            raise ApiError(
                409, "delivery_conflict", "The delivery ID was reused with different data."
            )
        return {"accepted": True, "duplicate": True, "review_id": previous.review_id}
    try:
        payload = json.loads(body)
        if not isinstance(payload, dict):
            raise ValueError
    except ValueError:
        raise ApiError(400, "invalid_event", "The webhook payload is invalid.") from None
    if event_type in {
        "pull_request",
        "installation",
        "github_app_authorization",
    } and not isinstance(payload.get("action"), str):
        raise ApiError(400, "invalid_event", "The event action must be text.")
    delivery = WebhookDelivery(id=delivery_id, event=event_type[:50], payload_hash=fingerprint)
    try:
        db.add(delivery)
        db.flush()
        if event_type == "pull_request" and payload.get("action") in {
            "opened",
            "synchronize",
            "reopened",
        }:
            try:
                event = PullEvent.model_validate(payload)
            except ValidationError:
                raise ApiError(400, "invalid_event", "The PR event is invalid.") from None
            if (
                event.repository.id in config.review_repository_ids
                and event.pull_request.state == "open"
            ):
                delivery.review_id = record_pull(db, config, event).id
        elif event_type == "installation":
            installation_event(db, payload)
        elif event_type == "github_app_authorization" and payload.get("action") == "revoked":
            if not isinstance(payload.get("sender"), dict):
                raise ApiError(400, "invalid_event", "The authorization identity is required.")
            github_id = payload.get("sender", {}).get("id")
            if type(github_id) is not int or github_id <= 0:
                raise ApiError(400, "invalid_event", "A positive user identity is required.")
            db.execute(
                delete(UserSession).where(
                    UserSession.user_id.in_(select(User.id).where(User.github_id == github_id))
                )
            )
        db.commit()
    except IntegrityError:
        db.rollback()
        previous = db.get(WebhookDelivery, delivery_id)
        if previous and previous.payload_hash == fingerprint:
            return {"accepted": True, "duplicate": True, "review_id": previous.review_id}
        raise ApiError(409, "event_race", "Retry the same delivery.") from None
    return {
        "accepted": True,
        "duplicate": False,
        "review_id": delivery.review_id,
        "queued": delivery.review_id is not None,
    }
