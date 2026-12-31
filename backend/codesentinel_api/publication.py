import json
from uuid import uuid4

from sqlalchemy import select, update

from codesentinel_api.errors import ApiError
from codesentinel_api.installation_api import IntegrationError, Target
from codesentinel_api.models import PublicationReceipt, PublicationRequest, ReviewRecord, now
from codesentinel_api.quotas import claim_budget
from codesentinel_api.review_schemas import PublicationOutcome, PublishReviewResult, ReviewFinding
from codesentinel_api.security import digest


def findings_for(record):
    try:
        data = json.loads(record.findings_json)
        return [ReviewFinding.model_validate(item) for item in data]
    except (ValueError, TypeError):
        raise ApiError(
            500, "stored_review_invalid", "Saved review data could not be validated."
        ) from None


def outcome(receipt, *, replay=False):
    return PublicationOutcome(
        finding_id=receipt.finding_id,
        status=("already_published" if replay else "published")
        if receipt.state == "published"
        else "failed",
        message=receipt.message,
    )


def refresh_receipts(db, config, app_api, access, record):
    if not config.github_app_slug or record.publication_until > now():
        return
    receipts = {
        item.finding_id: item
        for item in db.scalars(
            select(PublicationReceipt).where(
                PublicationReceipt.review_id == record.id,
                PublicationReceipt.state.in_(["reserved", "uncertain"]),
            )
        ).all()
    }
    if not receipts:
        return
    findings = [item for item in findings_for(record) if item.id in receipts]
    target = Target(
        access.installation.github_id,
        access.repository.github_id,
        access.repository.full_name,
        access.pr.number,
    )
    try:
        token = app_api.token(target)
        confirmed = app_api.reconcile(target, token, record.id, record.reviewed_sha, findings)
    except IntegrationError:
        return
    for identity, external_id in confirmed.items():
        if identity in receipts:
            receipts[identity].state, receipts[identity].external_id = "published", external_id
            receipts[
                identity
            ].message = "Existing GitHub comment confirmed. No duplicate was posted."
    db.commit()


def publish_findings(db, config, app_api, actor, access, record, body, request_key):
    if not config.publication_enabled:
        raise ApiError(503, "publication_disabled", "Comment publication is not enabled.")
    if not access.can_write or access.repository.github_id not in config.review_repository_ids:
        raise ApiError(
            403, "publication_denied", "Write access to an allowed repository is required."
        )
    if (
        record.state != "completed"
        or not access.open
        or record.reviewed_sha != access.head_sha
        or body.expected_head_sha != access.head_sha
    ):
        raise ApiError(409, "stale_review", "Load a review for the current open PR commit.")
    findings = {item.id: item for item in findings_for(record)}
    if any(identity not in findings for identity in body.approved_finding_ids):
        raise ApiError(400, "invalid_findings", "Select only findings from this review.")
    fingerprint = digest(
        json.dumps([record.id, body.expected_head_sha, sorted(body.approved_finding_ids)])
    )
    key_hash = digest(request_key)
    lease = str(uuid4())
    claimed = db.scalar(
        update(ReviewRecord)
        .where(
            ReviewRecord.id == record.id,
            ReviewRecord.publication_until <= now(),
            ReviewRecord.state == "completed",
            ReviewRecord.purged_at.is_(None),
        )
        .values(publication_token=lease, publication_until=now() + 180)
        .returning(ReviewRecord.id)
    )
    db.commit()
    if not claimed:
        raise ApiError(
            409, "publication_busy", "Another publication is being checked. Refresh shortly."
        )
    target = Target(
        access.installation.github_id,
        access.repository.github_id,
        access.repository.full_name,
        access.pr.number,
    )
    try:
        previous = db.get(PublicationRequest, (actor.user_id, key_hash))
        if previous and (previous.fingerprint != fingerprint or previous.review_id != record.id):
            raise ApiError(
                409, "idempotency_conflict", "That request key belongs to a different selection."
            )
        if previous is None:
            db.add(
                PublicationRequest(
                    user_id=actor.user_id,
                    key_hash=key_hash,
                    review_id=record.id,
                    fingerprint=fingerprint,
                )
            )
        db.commit()
        receipts = {
            item.finding_id: item
            for item in db.scalars(
                select(PublicationReceipt).where(PublicationReceipt.review_id == record.id)
            ).all()
        }
        selected = [findings[identity] for identity in body.approved_finding_ids]
        unresolved = [
            item
            for item in selected
            if item.id in receipts and receipts[item.id].state in {"reserved", "uncertain"}
        ]
        needed = [
            item
            for item in selected
            if item.id not in receipts or receipts[item.id].state == "failed"
        ]
        already = {
            item.id
            for item in selected
            if item.id in receipts and receipts[item.id].state == "published"
        }
        if unresolved or needed:
            token = app_api.token(target, write=True)
            if unresolved:
                confirmed = app_api.reconcile(
                    target, token, record.id, record.reviewed_sha, unresolved
                )
                for identity, external_id in confirmed.items():
                    receipts[identity].state, receipts[identity].external_id = (
                        "published",
                        external_id,
                    )
                    receipts[
                        identity
                    ].message = "Existing GitHub comment confirmed. No duplicate was posted."
                    already.add(identity)
                db.commit()
            if needed:
                current = app_api.pull(target, token)
                if current.head.sha != record.reviewed_sha or current.state != "open":
                    raise ApiError(409, "stale_review", "The PR changed before publication.")
                owned = db.scalar(
                    update(ReviewRecord)
                    .where(
                        ReviewRecord.id == record.id,
                        ReviewRecord.state == "completed",
                        ReviewRecord.purged_at.is_(None),
                        ReviewRecord.publication_token == lease,
                        ReviewRecord.publication_until > now(),
                    )
                    .values(publication_until=now() + 180)
                    .returning(ReviewRecord.id)
                )
                if not owned:
                    raise ApiError(
                        409,
                        "publication_busy",
                        "The publication lease expired. Refresh before retrying.",
                    )
                claim_budget(
                    db,
                    f"publish-repo:{access.repository.github_id}",
                    config.max_publications_repo_day,
                )
                claim_budget(db, f"publish-user:{actor.user_id}", config.max_publications_user_day)
                for item in needed:
                    receipt = receipts.get(item.id)
                    if receipt is None:
                        receipt = PublicationReceipt(
                            review_id=record.id,
                            finding_id=item.id,
                            approved_by=actor.user_id,
                            state="reserved",
                        )
                        db.add(receipt)
                        receipts[item.id] = receipt
                    receipt.state = "reserved"
                    receipt.message = (
                        "Publication has not been confirmed. Refresh before any retry."
                    )
                    receipt.updated_at = now()
                db.commit()
                try:
                    reference = app_api.publish(
                        target, token, record.id, record.reviewed_sha, needed, record.provider_mode
                    )
                    for item in needed:
                        receipts[item.id].state, receipts[item.id].external_id = (
                            "published",
                            reference,
                        )
                        receipts[
                            item.id
                        ].message = "GitHub confirmed the approved comment publication."
                except IntegrationError as error:
                    for item in needed:
                        receipts[item.id].state = "uncertain" if error.uncertain else "failed"
                        receipts[item.id].message = (
                            "Publication could not be confirmed; automatic reposting is blocked."
                            if error.uncertain
                            else "GitHub rejected publication. No success is claimed."
                        )
                db.commit()
        return PublishReviewResult(
            review_id=record.id,
            reviewed_sha=record.reviewed_sha,
            outcomes=[outcome(receipts[item.id], replay=item.id in already) for item in selected],
        )
    except IntegrationError:
        db.rollback()
        raise ApiError(
            502, "publication_check_unavailable", "GitHub publication checks are unavailable."
        ) from None
    except Exception:
        db.rollback()
        raise
    finally:
        db.execute(
            update(ReviewRecord)
            .where(ReviewRecord.id == record.id, ReviewRecord.publication_token == lease)
            .values(publication_token=None, publication_until=0)
        )
        db.commit()
