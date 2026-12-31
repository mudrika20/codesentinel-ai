from datetime import UTC, datetime, timedelta

from sqlalchemy import update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from codesentinel_api.errors import ApiError
from codesentinel_api.models import UsageBudget


def claim_budget(db, scope: str, limit: int, *, hourly: bool = False, timestamp=None):
    moment = timestamp or datetime.now(UTC)
    period = moment.strftime("%Y-%m-%dT%H" if hourly else "%Y-%m-%d")
    insert = sqlite_insert if db.bind.dialect.name == "sqlite" else pg_insert
    db.execute(
        insert(UsageBudget)
        .values(scope=scope, period=period, count=0)
        .on_conflict_do_nothing(index_elements=["scope", "period"])
    )
    value = db.scalar(
        update(UsageBudget)
        .where(
            UsageBudget.scope == scope,
            UsageBudget.period == period,
            UsageBudget.count < limit,
        )
        .values(count=UsageBudget.count + 1)
        .returning(UsageBudget.count)
    )
    if value is None:
        reset = (
            moment.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            if hourly
            else (moment.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1))
        )
        raise ApiError(
            429,
            "quota_exhausted",
            "The configured usage limit was reached.",
            str(max(1, int((reset - moment).total_seconds()))),
        )
