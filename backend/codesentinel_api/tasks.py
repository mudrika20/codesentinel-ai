from celery import Celery

from codesentinel_api.config import Settings
from codesentinel_api.database import Database
from codesentinel_api.installation_api import InstallationAPI
from codesentinel_api.providers import reviewer
from codesentinel_api.review_worker import process_review

settings = Settings()
if not settings.pipeline_enabled:
    raise RuntimeError("Configure and enable the review pipeline before starting a worker.")
celery_app = Celery("codesentinel", broker=settings.broker_url.get_secret_value())
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_backend=None,
    task_ignore_result=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_publish_retry=False,
    worker_prefetch_multiplier=1,
    task_soft_time_limit=120,
    task_time_limit=150,
    broker_connection_retry_on_startup=True,
    broker_connection_timeout=2,
    broker_transport_options={
        "visibility_timeout": 900,
        "socket_connect_timeout": 2,
        "socket_timeout": 2,
    },
)


@celery_app.task(name="codesentinel.process_review")
def run_review(review_id: str):
    if not settings.pipeline_enabled:
        return {"review_id": review_id, "state": "pipeline_disabled"}
    database = Database(settings.database_url.get_secret_value())
    app_api = None
    try:
        app_api = InstallationAPI(settings)
        return process_review(database, settings, app_api, reviewer(settings), review_id)
    except Exception:
        raise RuntimeError("Review processing could not update its durable state.") from None
    finally:
        if app_api is not None:
            app_api.close()
        database.engine.dispose()
