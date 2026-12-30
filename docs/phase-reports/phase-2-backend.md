# Phase 2 backend increment - live integration pending

**Status:** implementation and offline tests are ready for code review. Real PostgreSQL, a registered GitHub App, live OAuth/installation access and frontend acceptance are not configured/verified. Phase 2 is not complete. Mudrika initially approved local implementation and has now explicitly authorized publishing a PR for Shivendra's review.

Branch: backend/phase-2-github-access, based on merged Phase 1 main d04c487. The backend code preserves off-by-default live mode and independent Phase 1 demo mode. No frontend implementation files were modified.

## What changed

- Added eight database models/tables and explicit Alembic migration 0001.
- Added GitHub App user OAuth with state/browser binding, PKCE and one-use attempt consumption.
- Added encrypted server-side access-token storage, hashed browser sessions, expiry/rotation, session lookup and CSRF-protected logout.
- Added authenticated installation/repository/open-PR browsing, resource-scoped pagination, current membership rechecks and persisted authorized summaries.
- Added safe rate-limit/upstream/database errors, no-store responses, credentialed trusted-origin CORS and an access-log-disabled server entrypoint.
- Added setup, API proposal and learning documentation; no real credentials were requested in chat, generated into tracked files or used in tests.

## Validation

- 66 tests passed without warnings, including all 26 existing Phase 1 cases.
- Migrations upgraded/downgraded and matched model metadata in SQLite tests. File-backed test data survived closing/reopening the database; sessions survived application recreation against the same database.
- PostgreSQL driver imported successfully. Offline PostgreSQL SQL generation compiled the eight application tables plus Alembic's version table. This is not a real PostgreSQL migration/run.
- GitHub's HTTP responses were simulated. No real token exchange, installation authorization or GitHub repository fetch has been claimed.
- Final lint and formatting checks passed for all 23 Python files. Offline lock consistency passed, all 37 installed packages are compatible, documentation links resolve, and whitespace checks passed. Platform-specific lock entries are separate from the installed set.
- Verified backend/.env is ignored by Git. No real secret values were printed or included in tracked files.

## Local demonstration and exact prerequisites

See docs/PHASE-2-SETUP.md for commands. Current Phase 1 demo remains runnable without external services using CODESENTINEL_DEMO_ENABLED=true and CODESENTINEL_LIVE_ENABLED=false. It does not demonstrate Phase 2 identity or persistence.

For Phase 2 live verification, first configure local PostgreSQL, register the development GitHub App, place its IDs/client secret plus a locally generated encryption key in ignored backend/.env, apply Alembic migrations, then run `uv run --locked python -m codesentinel_api`. The safe entrypoint disables access logs. Use the same localhost hostname on frontend port 5173 and backend port 8000.

The future acceptance sequence is login -> authorize App -> return through callback -> inspect session -> list permitted installations -> list repositories -> list open PRs -> logout -> verify denial after expiry/revocation. Those browser checks remain pending. No migrations, accounts, cloud services or paid plans have been provisioned on your behalf.

## Handoff for Shivendra

Read the Phase 2 section of docs/API-CONTRACT.md. It is a local proposal awaiting your review. In live mode, use credentials: include, retrieve session identity/CSRF, send X-CSRF-Token on POST logout, and handle 401/403/429/502/503 explicitly. Repository listing requires an opaque installation_id; PR listing requires a discovered local repository ID. Refresh discovery after an access-changed response. Keep demo mode visibly separate and do not fall back to fake success after real failures.

The current frontend still uses independent Phase 1 fixtures and a docs reachability probe. No sign-in button, live list clients or frontend session flow were implemented by Mudrika's backend session.

## Known limits and next work

- No configured PostgreSQL server or GitHub App: real integration is blocked until setup.
- Only loopback development/test configuration is supported; this is not a deployment-ready auth service.
- No refresh-token support; re-login is required after access-token/session expiry or revocation.
- Discovery-page rechecks fail closed if ordering changes; list refresh may be required.
- This is an authorized snapshot of fetched PR summaries, not a webhook-synchronized mirror.
- Production abuse limits, distributed session/key rotation, webhook revocation notifications and operational cleanup policies need later hardening before public exposure.
- Workers, Redis use, AI review and comment publication remain later phases.

The learning walkthrough and source map explain the implementation. The PR is published only under Mudrika's explicit approval; future PRs still require separate authorization. Code review does not replace the pending live integration checks.
