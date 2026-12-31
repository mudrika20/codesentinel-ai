import argparse
import time

from codesentinel_api.config import Settings
from codesentinel_api.database import Database
from codesentinel_api.review_worker import dispatch_pending


def main():
    parser = argparse.ArgumentParser(description="Deliver durable review jobs to the local queue.")
    parser.add_argument("--once", action="store_true")
    options = parser.parse_args()
    settings = Settings()
    if not settings.pipeline_enabled:
        raise SystemExit("Enable/configure the pipeline before dispatching jobs.")
    from codesentinel_api.tasks import run_review

    database = Database(settings.database_url.get_secret_value())
    try:
        while True:
            try:
                count = dispatch_pending(
                    database,
                    settings,
                    lambda identity: run_review.apply_async(args=[identity], task_id=identity),
                )
                print(f"Review dispatch pass complete: {count} submitted.")
            except Exception:
                print("Review dispatch is unavailable; durable jobs remain in the database.")
            if options.once:
                break
            time.sleep(5)
    finally:
        database.engine.dispose()


if __name__ == "__main__":
    main()
