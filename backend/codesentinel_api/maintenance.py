import argparse
from datetime import UTC, datetime

from sqlalchemy import delete, func, select, update

from codesentinel_api.config import Settings
from codesentinel_api.database import Database
from codesentinel_api.models import (
    OAuthAttempt,
    PublicationReceipt,
    PublicationRequest,
    ReviewRecord,
    UsageBudget,
    UserSession,
    WebhookDelivery,
    now,
)


def cleanup(database, config, *, apply=False):
    cutoff = now() - config.retention_days * 86400
    period_cutoff = datetime.fromtimestamp(cutoff, UTC).strftime("%Y-%m-%d")
    rules = [
        (OAuthAttempt, OAuthAttempt.expires_at <= now()),
        (UserSession, UserSession.expires_at <= now()),
        (WebhookDelivery, WebhookDelivery.created_at < cutoff),
        (UsageBudget, UsageBudget.period < period_cutoff),
    ]
    counts = {}
    with database.sessions() as db:
        for model, predicate in rules:
            counts[model.__tablename__] = db.scalar(
                select(func.count()).select_from(model).where(predicate)
            )
            if apply:
                db.execute(delete(model).where(predicate))
        expired = (
            (ReviewRecord.created_at < cutoff)
            & ReviewRecord.state.in_(["completed", "failed"])
            & ReviewRecord.purged_at.is_(None)
            & (ReviewRecord.publication_until <= now())
        )
        counts["review_content"] = db.scalar(
            select(func.count()).select_from(ReviewRecord).where(expired)
        )
        if apply:
            identities = db.scalars(
                select(ReviewRecord.id).where(expired).limit(1000).with_for_update(skip_locked=True)
            ).all()
            counts["review_content"] = len(identities)
            db.execute(
                delete(PublicationReceipt).where(PublicationReceipt.review_id.in_(identities))
            )
            db.execute(
                delete(PublicationRequest).where(PublicationRequest.review_id.in_(identities))
            )
            db.execute(
                update(ReviewRecord)
                .where(ReviewRecord.id.in_(identities))
                .values(
                    state="failed",
                    findings_json="[]",
                    summary="",
                    purged_at=now(),
                    updated_at=now(),
                    failure="Review content expired under retention; this commit remains recorded.",
                )
            )
        if apply:
            db.commit()
    return counts


def main():
    parser = argparse.ArgumentParser(description="Inspect expired/old records; deletion is opt-in.")
    parser.add_argument("--apply", action="store_true")
    options = parser.parse_args()
    config = Settings()
    if config.database_url is None:
        raise SystemExit("Configure the local database before inspecting retention.")
    database = Database(config.database_url.get_secret_value())
    try:
        print({"applied": options.apply, "counts": cleanup(database, config, apply=options.apply)})
    finally:
        database.engine.dispose()


if __name__ == "__main__":
    main()
