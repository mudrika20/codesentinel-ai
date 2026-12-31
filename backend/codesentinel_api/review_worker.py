import json
from uuid import uuid4

from sqlalchemy import delete, or_, select, update

from codesentinel_api.installation_api import IntegrationError, Target
from codesentinel_api.models import (
    Installation,
    PullRequestRecord,
    RepositoryRecord,
    ReviewDispatch,
    ReviewRecord,
    now,
)
from codesentinel_api.providers import validate_output


def process_review(database, config, app_api, provider, review_id: str):
    lease = str(uuid4())
    with database.sessions() as db:
        claimed = db.scalar(
            update(ReviewRecord)
            .where(
                ReviewRecord.id == review_id,
                or_(
                    (ReviewRecord.state == "pending")
                    & or_(
                        ReviewRecord.failure.is_(None),
                        ReviewRecord.updated_at + 10 * ReviewRecord.worker_attempts <= now(),
                    ),
                    (ReviewRecord.state == "in_progress") & (ReviewRecord.lease_until <= now()),
                ),
                ReviewRecord.worker_attempts < config.max_worker_attempts,
            )
            .values(
                state="in_progress",
                worker_attempts=ReviewRecord.worker_attempts + 1,
                lease_token=lease,
                lease_until=now() + config.worker_lease_seconds,
                updated_at=now(),
            )
            .returning(ReviewRecord.id)
        )
        db.commit()
        if not claimed:
            return {"review_id": review_id, "state": "not_claimed"}
        record = db.get(ReviewRecord, review_id)
        pr = db.get(PullRequestRecord, record.pr_id)
        repository = db.get(RepositoryRecord, pr.repository_id)
        installation = db.get(Installation, repository.installation_id)
        target = Target(
            installation.github_id, repository.github_id, repository.full_name, pr.number
        )
        reviewed_sha, attempts = record.reviewed_sha, record.worker_attempts
        eligible = installation.active and repository.github_id in config.review_repository_ids
    state, failure, output = "completed", None, None
    retry = False
    try:
        if not eligible:
            raise IntegrationError("installation_or_repository_unavailable")
        token = app_api.token(target)
        current = app_api.pull(target, token)
        if current.head.sha != reviewed_sha or current.state != "open":
            raise IntegrationError("review_commit_changed")
        files = app_api.files(target, token)
        if app_api.pull(target, token).head.sha != reviewed_sha:
            raise IntegrationError("review_commit_changed")
        output = validate_output(provider.review(files), files, config.max_findings)
        if app_api.pull(target, token).head.sha != reviewed_sha:
            raise IntegrationError("review_commit_changed")
    except IntegrationError as error:
        output = None
        retry = error.retryable and attempts < config.max_worker_attempts
        state = "pending" if retry else "failed"
        failure = "Review could not complete: " + error.code + ". No comments were created."
    except Exception:
        output = None
        state, failure = "failed", "Review output could not be validated. No comments were created."
    with database.sessions() as db:
        values = {
            "state": state,
            "failure": failure,
            "updated_at": now(),
            "lease_token": None,
            "lease_until": 0,
        }
        if output is not None:
            values.update(
                summary=output.summary,
                findings_json=json.dumps([item.model_dump() for item in output.findings]),
                provider_mode=provider.mode,
            )
        result = db.execute(
            update(ReviewRecord)
            .where(
                ReviewRecord.id == review_id,
                ReviewRecord.state == "in_progress",
                ReviewRecord.lease_token == lease,
                ReviewRecord.lease_until > now(),
            )
            .values(**values)
        )
        if result.rowcount:
            if retry:
                db.execute(
                    update(ReviewDispatch)
                    .where(ReviewDispatch.review_id == review_id)
                    .values(available_at=now() + 10 * attempts)
                )
            else:
                db.execute(delete(ReviewDispatch).where(ReviewDispatch.review_id == review_id))
        db.commit()
    return {"review_id": review_id, "state": state if result.rowcount else "lease_lost"}


def dispatch_pending(database, config, submit):
    dispatched = 0
    for _ in range(10):
        identity = None
        with database.sessions() as db:
            item = db.scalar(
                select(ReviewDispatch)
                .where(ReviewDispatch.available_at <= now())
                .order_by(ReviewDispatch.available_at)
                .limit(1)
                .with_for_update(skip_locked=True)
            )
            if item is None:
                break
            record = db.get(ReviewRecord, item.review_id)
            if record is None or record.state in {"completed", "failed"}:
                db.delete(item)
            elif record.state == "in_progress" and record.lease_until > now():
                item.available_at = record.lease_until
            elif (
                item.attempts >= config.max_dispatch_attempts
                or record.worker_attempts >= config.max_worker_attempts
            ):
                record.state, record.failure = (
                    "failed",
                    "Review retry limit reached. No comments were created.",
                )
                record.updated_at = now()
                db.delete(item)
            else:
                item.attempts += 1
                item.available_at = now() + min(300, 10 * 2 ** min(item.attempts, 5))
                identity = item.review_id
            db.commit()
        if identity is not None:
            try:
                submit(identity)
                dispatched += 1
            except Exception:
                pass
    return dispatched
