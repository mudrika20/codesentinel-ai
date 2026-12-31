import os
from threading import Event
from types import SimpleNamespace
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from celery import Celery
from celery.contrib.testing.worker import start_worker
from psycopg import sql
from redis import Redis
from sqlalchemy import event, select
from sqlalchemy.schema import CreateSchema, DropSchema
from test_review_pipeline import FakeApp

from codesentinel_api.database import Database
from codesentinel_api.models import (
    Installation,
    PullRequestRecord,
    RepositoryRecord,
    ReviewDispatch,
    ReviewRecord,
)
from codesentinel_api.providers import MockReviewer
from codesentinel_api.quotas import claim_budget
from codesentinel_api.review_worker import dispatch_pending, process_review


@pytest.fixture
def postgres():
    url = os.environ.get("CODESENTINEL_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Explicit local PostgreSQL test URL is not configured.")
    db = Database(url)
    schema = "codesentinel_check_" + uuid4().hex
    with db.engine.begin() as connection:
        connection.execute(CreateSchema(schema))

    @event.listens_for(db.engine, "checkout")
    def select_schema(connection, _record, _proxy):
        with connection.cursor() as cursor:
            cursor.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))

    migration = Config("alembic.ini")
    try:
        with db.engine.begin() as connection:
            migration.attributes["connection"] = connection
            command.upgrade(migration, "head")
        yield db
    finally:
        with db.engine.begin() as connection:
            connection.execute(DropSchema(schema, cascade=True))
        db.engine.dispose()


def seed(db):
    with db.sessions() as session:
        installation = Installation(github_id=55, account_login="fixture-org")
        session.add(installation)
        session.flush()
        repository = RepositoryRecord(
            github_id=100, installation_id=installation.id, full_name="fixture-org/repo"
        )
        session.add(repository)
        session.flush()
        pr = PullRequestRecord(
            repository_id=repository.id,
            number=4,
            title="Synthetic integration",
            state="open",
            head_sha="a" * 40,
        )
        session.add(pr)
        session.flush()
        review = ReviewRecord(pr_id=pr.id, reviewed_sha=pr.head_sha)
        session.add(review)
        session.flush()
        session.add(ReviewDispatch(review_id=review.id))
        session.commit()
        return review.id


def test_postgres_migration_budget_and_skip_locked_dispatch(postgres):
    identity = seed(postgres)
    with postgres.sessions() as db:
        claim_budget(db, "integration-test", 1)
        db.commit()
    from codesentinel_api.errors import ApiError

    with postgres.sessions() as db, pytest.raises(ApiError) as failure:
        claim_budget(db, "integration-test", 1)
    assert failure.value.status == 429
    config = SimpleNamespace(max_dispatch_attempts=5, max_worker_attempts=3)
    sent = []
    assert dispatch_pending(postgres, config, sent.append) == 1
    assert sent == [identity]


def test_real_redis_celery_delivery_and_database_worker(postgres):
    broker = os.environ.get("CODESENTINEL_TEST_BROKER_URL")
    if not broker:
        pytest.skip("Explicit local Redis test URL is not configured.")
    with Redis.from_url(broker, socket_timeout=2) as redis:
        assert redis.ping()
    identity = seed(postgres)
    queue = "codesentinel-check-" + uuid4().hex
    config = SimpleNamespace(
        max_dispatch_attempts=5,
        max_worker_attempts=3,
        review_repository_ids=[100],
        worker_lease_seconds=300,
        max_findings=5,
    )
    api = FakeApp({"sha": "a" * 40})
    arrived = Event()
    outcomes = []
    celery = Celery("codesentinel-integration", broker=broker)
    celery.conf.update(
        task_serializer="json",
        accept_content=["json"],
        task_ignore_result=True,
        task_default_queue=queue,
        broker_connection_timeout=2,
    )

    @celery.task(name="codesentinel.integration_process")
    def consume(review_id):
        outcomes.append(process_review(postgres, config, api, MockReviewer(config), review_id))
        arrived.set()

    try:
        with start_worker(
            celery,
            pool="solo",
            concurrency=1,
            queues=[queue],
            perform_ping_check=False,
            loglevel="WARNING",
            shutdown_timeout=10,
        ):
            assert (
                dispatch_pending(
                    postgres, config, lambda key: consume.apply_async(args=[key], queue=queue)
                )
                == 1
            )
            assert arrived.wait(15)
            assert outcomes[0]["state"] == "completed"
            arrived.clear()
            consume.apply_async(args=[identity], queue=queue)
            assert arrived.wait(15)
            assert outcomes[-1]["state"] == "not_claimed"
        with postgres.sessions() as db:
            assert db.scalar(select(ReviewRecord)).state == "completed"
    finally:
        with celery.connection_for_write() as connection:
            connection.channel().queue_delete(queue)
        celery.close()
