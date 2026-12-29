# Planned architecture

The three user-provided diagrams are the architecture reference. Their source image files are not yet stored in this repository.

- React dashboard talks to FastAPI over HTTPS.
- GitHub OAuth identifies the user; the backend manages the session.
- A separate GitHub App grants installation-scoped access to selected repositories.
- FastAPI validates webhooks and persists pull request events and review jobs in PostgreSQL.
- Redis brokers jobs to Celery. The worker fetches code/diffs with a short-lived installation token, calls the chosen AI provider, and persists results.
- The dashboard reads status/results from FastAPI. Publish only approved comments to the original pull request.

Target records: users, sessions, installations, repositories, pull requests, webhook deliveries, review jobs, review results and published comments.

Implementation requirements: webhook signature validation; delivery deduplication; authorization scoped to the current user and installation; retry-safe enqueueing and comment publication; stale-review handling when PR commits change; bounded retries, review size, provider calls and retention. Persist durable job status in PostgreSQL rather than relying on Redis alone.

GitHub App permissions: Contents read, Pull requests read/write, Metadata read. Events: pull_request opened, synchronize and reopened, plus installation lifecycle events as needed. Do not request repository administration or workflow-write access for the review App.

Hosting and AI provider selection remain unresolved under the zero-spend requirement. See FREE-TIER.md.
