import secrets
from datetime import UTC, datetime

from fastapi import APIRouter, Request
from sqlalchemy import select

from codesentinel_api.auth import DB, Actor
from codesentinel_api.errors import ApiError
from codesentinel_api.models import PublicationReceipt, ReviewRecord
from codesentinel_api.pagination import next_cursor, read_cursor
from codesentinel_api.publication import findings_for, outcome, publish_findings, refresh_receipts
from codesentinel_api.review_access import authorize_pull
from codesentinel_api.review_schemas import (
    PublishReviewInput,
    PublishReviewResult,
    ReviewPage,
    ReviewView,
)

router = APIRouter(prefix="/api/v1", tags=["Reviews and explicit publication"])


def view(db, config, record, access):
    receipts = db.scalars(
        select(PublicationReceipt).where(PublicationReceipt.review_id == record.id)
    ).all()
    return ReviewView(
        id=record.id,
        pr_id=record.pr_id,
        state=record.state,
        reviewed_sha=record.reviewed_sha,
        head_sha=access.head_sha,
        provider_mode=record.provider_mode,
        created_at=datetime.fromtimestamp(record.created_at, UTC),
        updated_at=datetime.fromtimestamp(record.updated_at, UTC),
        summary=record.summary,
        failure=record.failure,
        findings=findings_for(record),
        publication=[outcome(item) for item in receipts],
        can_publish=config.publication_enabled
        and access.can_write
        and access.open
        and access.repository.github_id in config.review_repository_ids
        and record.state == "completed"
        and record.reviewed_sha == access.head_sha,
    )


@router.get("/prs/{pr_id}/reviews", response_model=ReviewPage)
def history(request: Request, actor: Actor, db: DB, pr_id: str, cursor: str | None = None):
    access = authorize_pull(request, db, actor, pr_id)
    page = read_cursor(cursor, pr_id)
    records = db.scalars(
        select(ReviewRecord)
        .where(ReviewRecord.pr_id == pr_id)
        .order_by(ReviewRecord.created_at.desc(), ReviewRecord.id.desc())
        .offset((page - 1) * 10)
        .limit(11)
    ).all()
    return ReviewPage(
        items=[view(db, request.app.state.settings, item, access) for item in records[:10]],
        next_cursor=next_cursor(page, len(records) > 10, pr_id),
    )


def get_record(db, identity):
    record = db.get(ReviewRecord, identity)
    if record is None:
        raise ApiError(404, "review_not_found", "This review is unavailable.")
    return record


@router.get("/reviews/{review_id}", response_model=ReviewView)
def snapshot(request: Request, actor: Actor, db: DB, review_id: str):
    record = get_record(db, review_id)
    access = authorize_pull(request, db, actor, record.pr_id)
    refresh_receipts(
        db, request.app.state.settings, request.app.state.installation_api, access, record
    )
    return view(db, request.app.state.settings, record, access)


@router.post("/reviews/{review_id}/publication", response_model=PublishReviewResult)
def publish(request: Request, actor: Actor, db: DB, review_id: str, body: PublishReviewInput):
    config = request.app.state.settings
    csrf = request.headers.get("x-csrf-token", "")
    if request.headers.get("origin") not in {
        config.frontend_origin,
        config.backend_origin,
    } or not secrets.compare_digest(csrf.encode(), actor.csrf_token.encode()):
        raise ApiError(403, "csrf_failed", "A trusted origin and CSRF token are required.")
    key = request.headers.get("idempotency-key", "")
    if not 16 <= len(key) <= 128 or any(
        letter not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
        for letter in key
    ):
        raise ApiError(400, "invalid_request_key", "Supply a valid idempotency key.")
    record = get_record(db, review_id)
    access = authorize_pull(request, db, actor, record.pr_id)
    return publish_findings(
        db, config, request.app.state.installation_api, actor, access, record, body, key
    )
