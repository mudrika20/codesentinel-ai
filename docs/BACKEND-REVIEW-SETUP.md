# Remaining backend phases: local setup

Owner: Mudrika. This is the local backend implementation for Phases 3, 4 and 5, not a declaration that the integrated phases or public deployment are complete. The merged frontend PR #9 supplies an offline review workspace; its live ReviewSource adapter is still unavailable. Backend changes alone do not make those offline buttons contact GitHub.

Read the [plain-language walkthrough](learning/BACKEND-PHASES-3-4-5.md) first. The existing Phase 1 demo and Phase 2 browsing remain available with their existing flags. All new processing and comment writes are off by default. No paid API, cloud account, model download or deployment is enabled by these changes.

## What you can inspect immediately

1. Keep the existing frontend running at http://localhost:5173/#review-demo to inspect the synthetic review UI. That screen remains an offline frontend demonstration.
2. The default/demo backend still runs at http://localhost:8000/docs. New pipeline routes appear there only after the configuration below is valid and the API is restarted.
3. Run the local tests to exercise the backend lifecycle with an isolated SQLite database and simulated GitHub responses. Tests do not post actual comments. PostgreSQL and Redis service tests skip unless explicitly configured.

From the repository root in PowerShell:

```powershell
cd backend
..\.tools-venv\Scripts\uv.exe sync --locked
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
$reviewTestTemp = Join-Path '.venv' ('test-temp-' + [guid]::NewGuid().ToString('N'))
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp=$reviewTestTemp
```

The unique project-local temporary directory avoids restricted Windows system temp folders. Do not reuse a temporary directory containing wanted files: pytest owns its chosen basetemp. Linux/macOS can use `uv run --locked pytest -q` from backend/. Never set a real application's database URL as the test service URL.

## Prerequisites for a real local pipeline

Complete [Phase 2 setup](PHASE-2-SETUP.md): PostgreSQL, a GitHub App with user OAuth, and a dedicated test repository/PR. Subscribe the App to pull_request, installation and github_app_authorization events. Request Contents read, Pull requests read/write and Metadata read. Install it on selected test repositories only.

The App private key is separate from its OAuth client secret. Store the downloaded PEM outside Git, restrict its local access, and point configuration to its absolute path. Never paste either credential into chat, source code, a PR or terminal output. A PAT is not used by the worker.

Use the root compose.yaml for local PostgreSQL/Redis. Docker, PostgreSQL, Redis and a GitHub App have not been verified on this workstation. Celery does not officially support Windows; use Linux/WSL2 or the optional Linux container configuration below. Running unit tests on Windows is supported; it does not verify a real Celery worker.

In ignored backend/.env, retain valid Phase 2 settings and explicitly configure:

| Setting | Required value or purpose |
| --- | --- |
| CODESENTINEL_DEMO_ENABLED | false when live mode is enabled |
| CODESENTINEL_LIVE_ENABLED | true, with all Phase 2 database/OAuth/encryption settings |
| CODESENTINEL_PIPELINE_ENABLED | true |
| CODESENTINEL_WEBHOOK_SECRET | A newly generated random secret of at least 32 characters; configure the same secret in the App |
| CODESENTINEL_GITHUB_PRIVATE_KEY_FILE | Absolute local path to the App PEM |
| CODESENTINEL_REVIEW_REPOSITORY_IDS | JSON list of stable numeric IDs for dedicated test repositories, for example [123456789] |
| CODESENTINEL_GITHUB_APP_SLUG | Exact App URL slug; needed before publication is enabled |
| CODESENTINEL_BROKER_URL | redis://localhost:6379/0 for host processes |
| CODESENTINEL_REVIEW_PROVIDER | mock initially; findings explicitly say no AI analysis was performed |
| CODESENTINEL_PUBLICATION_ENABLED | false initially; enable only for an authorized test PR after inspecting the generated findings |

The example numeric ID is a placeholder, not an allowlisted real repository. Generate the webhook secret locally, store it directly in the ignored file and App settings, and do not print it into captured logs. Keep frontend/backend browser origins on exactly the same hostname and scheme, normally localhost.

## Start host processes on Linux or WSL2

From the repository root, start infrastructure with `docker compose up -d`. From backend/, install with `uv sync --locked`, then run these in separate terminals that read the same backend/.env:

```sh
uv run --locked alembic upgrade head
uv run --locked python -m codesentinel_api
uv run --locked celery -A codesentinel_api.tasks:celery_app worker --concurrency=1 --loglevel=WARNING --without-gossip --without-mingle
uv run --locked python -m codesentinel_api.dispatcher
```

Run the migration once before starting the three long-running processes. The API accepts requests; the dispatcher forwards saved IDs to Redis; the worker fetches permitted diffs and stores results. Concurrency 1 and prefetch 1 keep local resource use bounded. Do not enable access logs on OAuth callbacks; they include one-use authorization parameters. Stop each foreground process with Ctrl+C. Stop infrastructure with `docker compose stop`; do not remove database volumes as a routine stop operation.

GET /api/v1/health proves the API process is serving requests. With pipeline enabled, GET /api/v1/ready checks database connectivity, schema revision 0002 and Redis PING. It does not prove a worker, model, GitHub credentials or browser integration is functioning. A 503 never reports credentials or connection strings.

## Optional Linux containers

compose.app.yaml adds API, dispatcher and a single-concurrency Linux worker to the original infrastructure. It does not change the default compose.yaml. Before using the overlay:

1. Set the same Phase 2 and pipeline settings in backend/.env; use the internal hostname postgres in its database URL for these containers. Host-run processes instead use localhost. Use mock mode for this container increment; localhost inside a worker container is not the host's Ollama server.
2. Set CODESENTINEL_APP_KEY_FILE in the shell/root ignored .env to the absolute host PEM path. Compose mounts it as a read-only secret; the image never copies backend/.env or key files. The backend Docker build context is an allowlist.
3. Validate, build, migrate and start:

```sh
docker compose -f compose.yaml -f compose.app.yaml config --quiet
docker compose -f compose.yaml -f compose.app.yaml build
docker compose -f compose.yaml -f compose.app.yaml up -d postgres redis
docker compose -f compose.yaml -f compose.app.yaml run --rm api alembic upgrade head
docker compose -f compose.yaml -f compose.app.yaml up -d api worker dispatcher
```

Only the API is published, on 127.0.0.1:8000. Stop an existing host API first to avoid a port conflict. The image runs as user 10001, installs the committed lockfile and disables API access logs. It requires a Docker-compatible runtime; this path is prepared, not locally verified. Image tags are major-version tags, not immutable deployment digests; pin reviewed digests before an eventual hosted release. No automatic migrations run during normal container startup.

## Replay one signed event

From backend/, after enabling the pipeline, use actual IDs and the current 40-character PR head SHA from your dedicated test PR:

```sh
uv run --locked python -m codesentinel_api.replay --repository-id 123456789 --repository owner/test-repo --installation-id 12345 --number 1 --sha aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --sender-id 12345
```

All values above are placeholders. The command only signs/posts a constructed event to the configured loopback API and prints the accepted review ID. It does not create a GitHub PR, modify its code or publish comments. The worker checks actual App access and the actual current head; invented identities fail rather than producing a real-looking success. Replaying the same PR/commit returns the same saved review, even with a new delivery ID.

GitHub itself cannot reach localhost. Real incoming webhooks need an authorized public forwarding endpoint. None is provisioned, and no paid tunnel is enabled. Local signed replay can test the same handler without a public endpoint.

## Inspect and explicitly publish

1. Sign in using the Phase 2 browser flow. Discover the installation, repository and PR to establish user-specific access grants.
2. GET /api/v1/prs/{local_pr_id}/reviews and GET /api/v1/reviews/{review_id}, using the signed-in browser session. IDs are returned by the existing browsing/review APIs; numeric GitHub IDs are not replacements.
3. Inspect provider_mode, reviewed_sha, current head_sha and the findings. can_publish is false for stale/closed PRs, missing write rights, a disabled publication flag or an unapproved repository.
4. Only after enabling publication for the dedicated test repository, POST /api/v1/reviews/{review_id}/publication with `{expected_head_sha,approved_finding_ids}`. Supply browser credentials, exact trusted Origin, session X-CSRF-Token, Content-Type application/json and a fresh Idempotency-Key of 16-128 letters/digits/hyphens. Approve at most five findings per request. Reuse the same key for the same selection on a retry.
5. Check each returned outcome and inspect the actual test PR. Approval alone is not proof of publication. Unknown outcomes remain failed/unconfirmed until a later snapshot confirms App-authored comment markers; the backend does not blindly repost.

The merged frontend has not yet connected its live ReviewSource to these routes. Use an authenticated local API client or browser requests while that integration remains pending. Never send GitHub tokens to the frontend or bypass session/CSRF checks to make a demo work.

## Optional local inference: stays gated

No model is selected, downloaded or verified. Mock mode requires no inference service. An optional Ollama adapter accepts only a loopback origin, inspects local model metadata before sending a diff, rejects remote model metadata, uses structured output and validates every finding against an added line. It never uses a cloud API or switches providers after a failure.

Before choosing local mode, the operator must verify the model license and local hardware, disable Ollama cloud features with OLLAMA_NO_CLOUD=1 (or its server.json setting), restart Ollama and confirm the server reports cloud disabled. Local API addresses alone do not guarantee local inference: Ollama can route cloud models through its local API. Explicitly set CODESENTINEL_LOCAL_INFERENCE_CONFIRMED=true only after those checks, select the installed model with CODESENTINEL_LOCAL_MODEL, and then set CODESENTINEL_REVIEW_PROVIDER=local. Names containing cloud/URLs are rejected too. Do not connect a proxy that forwards inference elsewhere.

The adapter does not install/pull models, provide tool execution or execute reviewed code. Output limit is 1,024 generated tokens; response size is 65,536 bytes; default input is 30,000 diff characters across at most 20 files. Hardware suitability, quality, licenses and actual inference remain unverified. Keep mock mode until those checks pass; no free cloud quota is assumed.

## Reliability, retention and recovery

- One database transaction records the delivery, reviewed commit, quotas and dispatch row. Redis is contacted later. An accepted review is durable; outages cannot cause a silently successful unsaved job.
- Dispatch retries are bounded (default five) with backoff. Worker attempts are bounded (default three), claimed using an expiring database lease. Duplicate queue messages cannot claim a completed job. Jobs that exhaust retries become visibly failed; they are not retried forever.
- Restart API/dispatcher/worker after an outage. The dispatcher rediscovers pending jobs and expired leases. A failed terminal commit is retained and not silently rerun; an operator must investigate rather than resetting database fields or repeatedly posting comments.
- Publication uses current access checks, a commit-bound batch, a lease, request fingerprints and per-finding receipts. Reservation is saved before GitHub is called. A crash after reservation may require manual confirmation; absence in a bounded comment scan is not proof that posting failed.
- GitHub and PostgreSQL cannot share a transaction. The backend checks the head immediately before posting and binds commit_id; a PR may still change between that check and GitHub processing the write. No global atomic head/permission guarantee or exactly-once remote transaction is claimed.
- Default budgets: 10 jobs/repository/day, 5 jobs/sender/day, 120 review reads/user/hour, 20 publication batches/repository/day and 10/user/day. Dates/hours are UTC. A refused budget returns 429 with Retry-After; reservations may consume a budget even when an external operation fails. The sender budget is the signed webhook sender's GitHub identity, which may be an automation account.
- Cleanup defaults to a dry run: `uv run --locked python -m codesentinel_api.maintenance`. Only `--apply` deletes expired sessions/OAuth attempts, old delivery metadata/usage counters, and clears terminal review content after seven days. Pending/running or publication-leased reviews are preserved. Minimal PR/commit review identities remain as tombstones to prevent replay after cleanup; old findings/approval receipts are removed and the review becomes expired/failed. An apply pass locks and purges at most 1,000 terminal review contents; repeat it for a larger backlog. This is content retention, not complete account/repository erasure. No cleanup has been run against a real database.

Before a real migration, make a private PostgreSQL backup using your local database tooling and secure credential configuration; never capture credentials/dumps in chat, Git or CI artifacts. Verify restoring into a separate empty local database before trusting the backup. Stop worker/dispatcher/publication writes for rollback. Revision 0002 downgrade to 0001 drops review/receipt/queue metadata and therefore loses those records; prefer restoring a tested backup if data must be preserved. Backup/restore and PostgreSQL rollback remain unverified locally.

## Service integration and CI

The backend workflow uses a standard public-repository Ubuntu runner, pinned checkout/setup-python commits, Python 3.13 and uv 0.14.0. It installs the locked dependencies and runs Ruff plus pytest against ephemeral PostgreSQL/Redis service containers. It uses read-only repository permissions and creates no artifacts or dependency caches. Larger/paid runners and private-repository execution are not enabled. Standard public-repository runner compute is free under [GitHub's current Actions billing policy](https://docs.github.com/en/billing/concepts/product-billing/github-actions); storage/larger runners have separate rules. Workflow execution has not yet been verified remotely because the backend branch has not been published.

Local service checks opt in with CODESENTINEL_TEST_DATABASE_URL and CODESENTINEL_TEST_BROKER_URL. Use a disposable local database account that can create a schema, never production credentials. Tests create/drop only their uniquely named codesentinel_check_<uuid> schema, use a unique Redis queue and never flush the Redis database. The broker test runs a real Celery test worker and the database processing function with synthetic GitHub responses; it is not real GitHub acceptance or a test of every production worker startup setting.

Official references checked during implementation: [GitHub signature verification](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries), [installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), [PR review creation](https://docs.github.com/en/rest/pulls/reviews#create-a-review-for-a-pull-request), [Celery task reliability](https://docs.celeryq.dev/en/stable/userguide/tasks.html), [Celery Windows support](https://docs.celeryq.dev/en/stable/faq.html#does-celery-support-windows), [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [Ollama cloud-disable settings](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features).
