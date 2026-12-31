# Backend Phases 3-5: combined local increment

Status: **partial**. Mudrika's remaining backend implementation is local on backend/phases-3-4-5, based on main 933fa08. Frontend [PR #9](https://github.com/mudrika20/codesentinel-ai/pull/9) is merged with its frontend CI passing. No new backend PR has been opened; Mudrika's explicit approval is still required.

## Delivered code

- Phase 3: migration 0002; signed bounded webhooks; delivery/commit deduplication; durable dispatch records; Redis/Celery configuration; leased processing; mock findings; current-access-checked review history/snapshots; signed local event replay.
- Phase 4: grounded structured results; optional gated local inference; job/read/publication quotas; explicit commit-bound approval batches; per-finding receipts, request fingerprints and uncertain-write reconciliation. No automatic comment publication.
- Phase 5: readiness, safe errors/logging choices, dry-run content retention, recovery/rollback guidance, optional non-root Linux containers and bounded backend CI with ephemeral PostgreSQL/Redis checks.

Frontend files are unchanged. The merged offline review UI does not call these new routes; a live ReviewSource adapter and full browser acceptance remain pending. Shared contract documents record the local implementation and still require the backend PR/joint review before integration.

## Checks performed

From backend/: Ruff lint and formatting pass (40 Python files). The committed dependency lock passes an offline check with a project-local uv cache; backend/.env.example validates with pipeline/publication both disabled. git diff --check passes. Pytest currently reports **126 passed, 2 skipped** using a unique project-local basetemp and no cache provider. The skipped tests require explicit real PostgreSQL/Redis URLs. The original 66 checks remain included. Migration/model parity and downgrade/upgrade are checked on SQLite. Tests use synthetic GitHub/provider responses and do not write actual comments.

The detailed checks cover signed/invalid/oversized deliveries, duplicate commits/events, transactional rollback, dispatch failure/recovery, stale heads, worker retries/lease loss/recovery, current and cross-user access denial, CSRF/CORS, idempotency-key conflict, partial publication, uncertain outcomes/no blind repost, quotas, content-retention tombstones and readiness failures. Adapter checks exercise standard App JWT signing, scoped token request bodies, diff truncation/size refusal, output grounding, local/cloud metadata refusal, publication acknowledgement classification and comment-marker reconciliation.

Real service tests, Docker startup, actual GitHub access/comments, local model quality/inference, backup/restore, remote backend CI and public hosting are **not verified**. The application modes remain disabled by default. No paid services, cloud inference, paid runners, tunnel or deployment were enabled.

## Inspect the increment

Read the [simple explanation](../learning/BACKEND-PHASES-3-4-5.md), [statement/configuration map](../learning/BACKEND-REVIEW-SOURCE-MAP.md) and [setup/runbook](../BACKEND-REVIEW-SETUP.md). The runbook includes install/start/stop, migration, event replay, authenticated inspection/publication, service checks, cleanup and recovery commands.

Existing UI: http://localhost:5173/#review-demo remains explicitly synthetic. Existing API: http://localhost:8000/docs shows only enabled routes. After real local pipeline configuration/restart, the new routes appear there; readiness checks database/schema/queue only. A fixture-only backend test is not an integrated localhost increment for the whole project.

## Remaining acceptance

Configure the GitHub App, PostgreSQL and Redis; run the Linux worker/dispatcher; inspect saved mock reviews on an actual test PR. Jointly review the API/operational limits, connect the frontend's live adapter, then verify explicit publication and reload/retry/revocation cases on that test PR. Local AI additionally requires verified hardware/license/cloud-disabled setup. A zero-spend always-on public worker/inference hosting plan remains unresolved; no full phase or public release is declared complete.
