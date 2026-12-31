# Mudrika's backend: understand the remaining phases

Read this page first; the [source map](BACKEND-REVIEW-SOURCE-MAP.md) is the optional statement-by-statement reference. The [setup guide](../BACKEND-REVIEW-SETUP.md) contains exact commands. All explanations are in English.

## What changed, in everyday terms

The frontend is the dashboard you see. The backend receives requests, checks access, remembers information and performs the work. Previously the backend could sign users in and list repositories/PRs. This increment supplies the services that can review a PR and, after explicit user approval, post selected findings.

These are local code changes. The current browser review demo remains synthetic because the live frontend adapter is not wired. Real database/queue/GitHub/model setup is still needed. Do not read "code implemented" as "the complete application is live."

| Phase | Backend responsibility | What is actually available now |
| --- | --- | --- |
| 3 | Receive an event, queue work, save review progress/results | Implemented and tested with simulated GitHub; real PostgreSQL/Redis worker acceptance pending |
| 4 | Validate findings and publish explicitly approved comments safely | Implemented and tested with simulated responses; no actual comment/model inference verified |
| 5 | Limits, diagnostics, cleanup, repeatable startup and automated checks | Local checks pass; CI/container/service/hosting acceptance remains pending |

## Follow one review from start to finish

1. **GitHub sends an event.** POST /api/v1/webhooks/github receives it. A signature is a standard way to verify that the sender knows the configured webhook secret. The backend verifies it before accepting the JSON. It never runs the code in the event.
2. **The database remembers the work.** The handler saves delivery identity, PR/commit identity, quota counters and a pending review plus dispatch record in one transaction. A transaction commits all those changes together or rolls them back together. HTTP 202 means accepted into durable storage, not finished.
3. **The dispatcher sends the review ID to Redis.** Redis is the queue; the database remains the durable source of truth. If Redis is temporarily unavailable, the saved dispatch record remains for a bounded retry. Source code and credentials are not queue arguments.
4. **The worker claims the review.** Celery runs the background function. A database lease gives one attempt temporary ownership. Duplicate messages cannot claim completed work, and an expired claim can be recovered within attempt limits.
5. **The worker fetches allowed changes.** An installation token is restricted to one allowed repository. The worker checks the current PR commit before/after fetching the diff and after analysis, caps file/input size and refuses missing/truncated diffs. It neither clones/runs a repository nor installs its dependencies.
6. **The reviewer produces findings.** Mock mode always announces synthetic findings. Optional local mode sends bounded input to a confirmed local Ollama server and requires structured JSON. Every finding must point to an added line actually present in the fetched diff. A malformed or ungrounded response fails; it cannot publish itself.
7. **The database saves the outcome.** Only the attempt still holding the lease may update the review. The state becomes completed, pending for a bounded retry, or failed with a safe explanation. A completed empty finding list is valid and differs from a failed review.
8. **An authenticated user reads results.** History identifies reviews by immutable review ID and commit. Every read rechecks user access with GitHub; knowing an ID alone grants nothing. Responses do not contain GitHub tokens.
9. **The user explicitly approves selected findings.** A POST includes the expected commit, selected finding IDs, the browser session/CSRF proof and an idempotency key. The backend checks current write access, enabled publication, allowed repository and current PR head again. A key labels a retry; it is not a password or permission.
10. **GitHub acknowledges a batch.** Before the remote call, the database reserves each selected finding. A confirmed acknowledgement becomes published. Repeating it returns already_published. If the connection breaks after sending, the result stays unconfirmed and automatic reposting is blocked. A subsequent snapshot can confirm App-authored markers on existing comments.

GitHub and the database cannot make one shared transaction. The code checks and binds the commit, but cannot prevent every PR head change during a remote request. A reserved request whose outcome cannot be proven may need operator investigation. Preventing a duplicate is preferred to pretending an uncertain request succeeded.

## Which files do which jobs

| File under backend/ | Purpose and data flow |
| --- | --- |
| codesentinel_api/config.py | Validates opt-in flags, secrets, local destinations and resource caps before enabling services |
| codesentinel_api/models.py | Defines the new saved record types and active installation flag |
| migrations/versions/0002_review_pipeline.py | Creates their actual database tables; model imports alone do not create them |
| codesentinel_api/webhooks.py | Receives/validates events, deduplicates deliveries/commits, saves pending work, handles suspension/revocation |
| codesentinel_api/quotas.py | Atomically reserves daily/hourly budgets so competing requests cannot both claim the last unit |
| codesentinel_api/installation_api.py | Sends bounded fixed-host App API requests, fetches diffs, creates/reconciles comment batches |
| codesentinel_api/providers.py | Mock and optional local inference, with structured-output and changed-line validation |
| codesentinel_api/review_worker.py | Claim/process/finalize one review and recover dispatch attempts; no browser code here |
| codesentinel_api/tasks.py | Celery transport/serialization/time-limit settings and the production task wrapper |
| codesentinel_api/dispatcher.py | Small command-line process that periodically forwards durable review IDs to Redis |
| codesentinel_api/review_access.py | Rechecks signed-in user's discovery grant and current GitHub access before private review operations |
| codesentinel_api/review_schemas.py | Defines and validates browser/reviewer JSON field names, shapes and bounds |
| codesentinel_api/review_routes.py | Authenticated history, snapshot and explicit publication endpoints |
| codesentinel_api/publication.py | Serializes approval attempts, remembers per-finding outcomes, blocks duplicate/uncertain reposts |
| codesentinel_api/replay.py | Signs one constructed local event for a dedicated test PR; never creates a PR or comments itself |
| codesentinel_api/maintenance.py | Dry-run/opt-in retention cleanup; clears old content but preserves commit identity |
| codesentinel_api/main.py | Registers new routes only in pipeline mode, closes owned clients, adds safe readiness and CORS headers |
| codesentinel_api/database.py | Bounds PostgreSQL connection, statement and lock waits |
| tests/test_review_pipeline.py | End-to-end local API/service logic with isolated test DB and simulated GitHub |
| tests/test_review_adapters.py | Actual HTTP request serialization/validation using synthetic transports, plus standard JWT signing interoperability |
| tests/test_services.py | Optional real PostgreSQL/Redis/Celery transport checks, skipped without explicit test service URLs |
| pyproject.toml / uv.lock | Declares Celery/PyJWT and commits exact resolved dependency versions and artifact hashes |
| .env.example | Documents safe default flags and bounded settings without real credentials |
| Dockerfile / .dockerignore | Reproducible Linux backend image with non-root user and allowlisted copied files |

At the repository root, compose.app.yaml is an optional application overlay, and .github/workflows/backend.yml prepares automated public-repository checks. No frontend source is edited. README/API-contract/status documentation now distinguishes local backend implementation from pending integration.

## Read the database fields

Existing User, Repository and PR records remain. New SQLAlchemy classes map Python attributes to SQL columns. `Mapped[str]` describes a Python string attribute; `mapped_column(...)` specifies SQL type, relationships, defaults and constraints. `ForeignKey` connects records, `primary_key` identifies them, `unique` prevents duplicates and `index` speeds repeated lookups.

| Record | Meaning of every added field |
| --- | --- |
| Installation.active | Boolean access-lifecycle flag; existing installations default true, signed suspension/deletion sets false |
| ReviewRecord | id: opaque UUID; pr_id: owning local PR; reviewed_sha: immutable reviewed commit; state: lifecycle; provider_mode: mock/live; created_at/updated_at: epoch UTC times; summary/failure: bounded validated result/safe error; findings_json: serialized validated findings; worker_attempts: bounded claim counter; lease_token/lease_until: worker ownership/expiry; publication_token/publication_until: publication ownership/expiry; purged_at: content-retention timestamp |
| ReviewDispatch | review_id: unique queued review; available_at: earliest dispatch/recovery time; attempts: bounded broker submission counter |
| WebhookDelivery | id: upstream UUID; event: event type; payload_hash: event/body fingerprint; review_id: associated review or null for ignored events; created_at: retention time. Raw webhook JSON is not saved |
| UsageBudget | scope: operation plus user/repository identity; period: UTC date or hour; count: atomically reserved usage |
| PublicationRequest | user_id/key_hash: composite retry identity; review_id/fingerprint: exact review/commit/selection binding; created_at: audit timestamp. The raw request key is not stored |
| PublicationReceipt | review_id/finding_id: composite duplicate guard; approved_by: authorizing local user; state: reserved/uncertain/failed/published; external_id: GitHub acknowledgement reference; message: safe outcome text; updated_at: audit time |

Receipt uniqueness is per saved review/finding, not per browser tab. After retention clears findings, the minimal review identity stays as an expired record: a replay cannot create a new publishable review for the same PR/commit. This does retain identity metadata; full account deletion is not supplied by this cleanup command.

## Read the important Python syntax

- `def` defines a function; `async def receive` supports reading a streamed HTTP body. Blocking database work is handed to a thread pool afterward.
- `with ...` ensures a resource is closed; `try/finally` releases clients/leases on success or failure. Closing an uncommitted database session rolls back pending changes.
- `Annotated[..., Depends(...)]` asks FastAPI to load the authenticated actor/database dependency before a handler runs.
- `@router.get/post` registers a URL. The route path describes the local resource; it does not grant permission.
- `Field(ge=..., le=..., max_length=...)` constrains valid values. `Literal[...]` limits a field to named options. Validators check relationships between fields too.
- `select(...).where(...)` reads matching records. `update(...).where(...).returning(...)` performs a conditional change and reports whether ownership/quota was actually acquired. Checking in Python and writing later would leave a race.
- `db.flush()` gives new records IDs inside the current transaction. `db.commit()` makes the transaction durable. `db.rollback()` discards changes that have not committed.
- `on_conflict_do_nothing` safely initializes one quota row without duplicating it. A subsequent conditional UPDATE reserves only while the counter is below the limit.
- `raise ApiError(...)` reports a safe application status/code/message. `raise ... from None` prevents sensitive lower-level exception chains from being exposed by the intended error path.
- `model_validate` checks untrusted input; `model_dump` serializes accepted output. Escaping/JSON validation does not make model advice trustworthy: approval is still explicit.
- `secrets.compare_digest` and the standard HMAC/JWT/Fernet libraries implement established verification/signing/encryption operations. No new cryptographic algorithm is developed here.

The [source map](BACKEND-REVIEW-SOURCE-MAP.md) ties every changed Python statement and configuration section to file/line references, including literal defaults, branches, data assignments and checks. Continuation/closing punctuation is grouped with its owning statement. It is a snapshot: references may move after future edits.

## Configuration and security decisions

Pipeline and publication are separate false-by-default flags. Even when reviews are enabled, posting remains off until explicitly enabled. The repository ID allowlist prevents receiving reviews for every repository on an installation. The App PEM stays in a local file/Compose secret; OAuth secrets remain backend-only. Redis is restricted to loopback (or the explicit redis container service), database 0 and no credential/query URL options. No public deployment configuration is accepted by the current loopback-origin settings.

Default limits are 20 files, 30,000 input characters, 5 findings, 3 worker attempts, 5 dispatch attempts, 300-second worker lease and 7-day content retention. Publication accepts up to five findings per batch. The optional local model uses at most 1,024 output tokens and refuses oversized/malformed output. Daily/hourly quotas are reserved server-side and return 429 when exhausted. Configuration bounds prevent changing a number to an unlimited value.

No reviewed code is executed. Diff text/model responses never become Python, shell commands, browser HTML or model tools. GitHub comment text is escaped and suggestions are indented as code; the authoring App/mode is identified. Diffs, secrets and model responses are not intentionally logged or stored in Redis. Stored findings can quote private source and therefore need the same access controls and retention as repository data. Operators must also keep external service/proxy/debug logs private and disabled where they would capture these values.

## What validation proves

The delivery report records actual commands and results. Local tests verify business logic, request shapes, migrations on SQLite, duplicate/lost-lease/stale-commit handling, quota refusal, access denial, explicit publication and uncertainty recovery. Mock transports call the actual adapters but cannot prove GitHub accepts a real App setup. The service tests will verify real PostgreSQL SQL and Redis/Celery delivery only when configured.

No real PostgreSQL/Redis worker, GitHub OAuth/App webhook/comment, local model inference, container startup, backup restore, hosted backend CI or public deployment is claimed. The next practical steps are to configure local services/App access, jointly review the backend contract, implement the live frontend adapter and run the complete journey on an authorized test PR. Keep the separate offline UI available while those checks are pending.
