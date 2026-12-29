# Five-phase development roadmap

Mudrika (`mudrika20`) owns backend development in backend/. Shivendra (`shivendrarajsingh`) owns frontend development in frontend/. Both review API decisions and each other's PRs.

This is the shared delivery plan, not a claim that any phase is complete. At planning time, main contains setup documentation, local database/queue configuration and proposed API examples. Neither application has been scaffolded. The API examples remain proposals until both contributors agree.

## How each phase is delivered

- Build small frontend/backend PRs against the agreed contract, then integrate them on main through review. Do not wait until the end of a phase to discover incompatible interfaces.
- End every phase with a cumulative browser demo on localhost: all previous working behavior must still work.
- Planned addresses are frontend http://localhost:5173, backend http://localhost:8000 and FastAPI documentation http://localhost:8000/docs. These addresses are targets, not running services today. Document any port changes.
- Each phase must include exact install/start/stop instructions, required environment variables, test results and a repeatable demo. Startup commands will be added when the corresponding service exists; do not invent working commands now.
- Maintain explicit demo/mock mode separate from real integration. A real API failure must never silently become a fake success. Use synthetic code and identities in fixtures.
- Never commit secrets or start paid services. A localhost demo remains available even if public deployment or inference is blocked by the zero-spend constraint.
- Explain changes before and after edits, with code/configuration line walkthroughs and prose section explanations as required by AGENTS.md.

## Phase 1 - Local foundation and connected shell

**Goal:** open the dashboard and see that it can reach the local backend.

**Mudrika - backend jobs**

1. Review the existing API examples with Shivendra. Resolve an initial health response and the first repository/status/results schemas; record accepted versus deferred decisions in API-CONTRACT.md before implementing endpoints.
2. Scaffold FastAPI, choose reproducible dependency tooling, commit its lockfile, and add validated development settings.
3. Implement the agreed health endpoint, development-only CORS for the chosen local frontend origin, and a clear configuration error path. Keep database/queue readiness separate from process liveness.
4. Provide an explicit synthetic demo source for the agreed repository/status/results examples. No GitHub access, AI calls or authentication claims in this demo.
5. Add basic backend checks and document setup and run commands. Check local PostgreSQL/Redis setup when the necessary engine is available; report any missing tools honestly.

**Shivendra - frontend jobs**

1. Scaffold React + TypeScript, commit the dependency lockfile, and add lint/type/build commands.
2. Build responsive navigation, repository/PR placeholder views and a backend connectivity indicator.
3. Add a typed API client for the agreed Phase 1 responses and an explicit demo-data label. Include loading, empty and connection-error states.
4. Keep the public API base URL configurable; no secrets in frontend variables. Document frontend commands independently of backend tools.

**Localhost increment:** open the dashboard, see synthetic repository/review data and a healthy connection. Stop the backend and see an honest connection error; restart it and recover. Open FastAPI documentation to inspect the implemented API.

**Done when:** clean-install instructions work, the frontend reaches the backend, relevant checks pass, and mock data is clearly identified. Authentication and AI are still absent.

## Phase 2 - GitHub identity, repository access and persistence

**Goal:** sign in and browse permitted repositories and PRs through the real backend.

**Mudrika - backend jobs**

1. Add PostgreSQL models and migrations for users, sessions, installations, repositories and PR records.
2. Agree on login/logout/session, installation discovery, PR listing, pagination and error contracts with Shivendra.
3. Implement backend-managed GitHub OAuth sessions, state validation, secure token handling, CSRF protection for writes and appropriate cookie settings for local development and deployment.
4. Register/configure a least-privilege test GitHub App and link installations to authorized users. Verify actual access before serving repository or PR data. Keep developer PATs separate from production App access.
5. Implement agreed repository/PR reads with authorization, pagination and upstream rate-limit handling. Test cross-user/repository denial and expired sessions.

**Shivendra - frontend jobs**

1. Add sign-in, sign-out and session-expiry flows using backend routes. Never exchange OAuth secrets in the browser.
2. Build installation/connect guidance, authorized repository browsing and PR selection.
3. Replace Phase 1 fixtures with real API data in live mode; retain a separately labeled offline demo mode.
4. Add empty-installation, no-PR, permission-denied and rate-limit states, with keyboard-accessible navigation.

**Localhost increment:** sign in with GitHub, install/select the App on a dedicated test repository, browse its PRs, refresh the page and retain a valid session, then sign out. An unauthorized repository remains inaccessible.

**Done when:** real identity and authorized repository access work and persist as designed. No automatic reviews or comment writes yet. Local callback settings and any external callback prerequisites are documented; a fixture-only run does not satisfy the live integration gate.

## Phase 3 - Asynchronous review pipeline with a mock reviewer

**Goal:** a PR event creates a durable job and the dashboard shows its progress and stored findings.

**Mudrika - backend jobs**

1. Add migrations for webhook deliveries, review jobs and results, including reviewed commit identity.
2. Implement signature validation, event filtering, delivery deduplication and durable job creation. Use retry-safe queue dispatch so database/Redis failures cannot silently lose accepted jobs.
3. Configure Celery with Redis and a deterministic mock reviewer. Bound retries and concurrency; persist pending, in_progress, completed and failed states in PostgreSQL.
4. Fetch permitted diffs through installation tokens, bound input size and handle PR head changes. Never execute reviewed code.
5. Implement agreed commit-aware status/results/history APIs and test duplicate deliveries, failures, retries, stale results and access denial.
6. Provide a signed local event fixture/replay command. For real GitHub webhooks, document the need for an authorized public forwarding URL; GitHub cannot deliver directly to localhost. Do not provision a paid tunnel.

**Shivendra - frontend jobs**

1. Display queued/running/completed/failed states and a clearly marked mock-reviewer badge.
2. Add bounded polling that honors backend retry hints, cancels obsolete requests, backs off on errors, pauses in hidden tabs and stops on terminal jobs.
3. Render persisted findings, severity, file/line references, empty successful reviews and history for the selected review/commit.
4. Handle stale results, backend outages and failed jobs without showing fake success. Safely render untrusted code and findings.

**Localhost increment:** replay a signed event, watch a review move through its states, open stored mock findings and refresh to see the same review. Replay the delivery and confirm no duplicate job. Demonstrate a controlled failure and recovery. A real test PR can exercise the same flow when webhook forwarding is configured.

**Done when:** API, database, Redis, worker and dashboard work together locally and failure cases are checked. Findings are explicitly synthetic; comments are not published.

## Phase 4 - Review quality and explicit comment publication

**Goal:** inspect findings, approve selected ones and verify publication to the correct test PR.

**Mudrika - backend jobs**

1. Add a provider interface, bounded structured result validation and safe handling of untrusted diffs/model output. Retain the deterministic mock provider for repeatable local work.
2. Evaluate inference options against the zero-spend requirement using current official terms. Integrate live inference only if eligible access and enforceable zero-spend limits are verified. If no option qualifies, document the blocker and keep the release in mock mode; never call synthetic findings real AI analysis.
3. Enforce server-side per-user/repository limits, diff/token caps, retry/concurrency bounds and refusal when quota is exhausted. Do not enable paid fallback.
4. Agree on approval/publication schemas with Shivendra. Persist approvals and individual publication outcomes, enforce user/installation access and reject mismatched PR heads.
5. Publish only explicitly approved findings using GitHub App access. Make retries idempotent and expose partial failures without duplicate comments. Test only on the authorized test repository.

**Shivendra - frontend jobs**

1. Add finding selection, review details and an explicit confirmation showing what will be posted and where.
2. Add approval/publication controls using the agreed backend contract; prevent duplicate submissions and distinguish approval from successful publication.
3. Show published/already-published/failed outcomes, stale-commit rejection, quota exhaustion and retryable errors.
4. Show the actual provider mode and the reviewed commit. Preserve safe rendering, accessible controls and mobile usability.

**Localhost increment:** inspect a review, choose findings, confirm publication, and see matching comments on the dedicated GitHub PR. Retry without duplicates; demonstrate that a newer commit requires fresh review. Local orchestration uses localhost, while OAuth/GitHub comments necessarily contact GitHub. If inference is mocked, show that explicitly throughout the demo.

**Done when:** approval and publication are safe and observable, quotas are enforced, and provider mode is honest. Live AI capability remains incomplete if a zero-spend provider has not been verified; that blocker cannot be hidden by a mock demo.

## Phase 5 - Integrated release, reliability and deployment decision

**Goal:** deliver a repeatable local release and, only where verified free infrastructure permits, a limited public beta.

**Mudrika - backend jobs**

1. Complete integration/security checks for sessions, authorization, signatures, retries, stale commits, publication idempotency and quota refusal. Add safe logs and health/readiness diagnostics.
2. Document migration, backup/restore, retention/deletion and worker recovery procedures. Verify that private source and credentials do not enter logs or repository history through the application.
3. Add backend CI checks and coordinate shared end-to-end checks with Shivendra. Bound any CI usage and avoid paid runners.
4. Verify a current zero-cost API/database/queue/worker/inference hosting plan, including sleeping, quota and data-persistence behavior. A separate always-on Celery worker is an unresolved hosting constraint; propose any architecture change explicitly before implementation.
5. Prepare deployment/rollback instructions and secure hosted configuration only if the free hosting gate passes. Do not deploy a paid substitute.

**Shivendra - frontend jobs**

1. Complete responsive layouts, keyboard navigation, focus/error handling and loading/empty/error-state consistency.
2. Test the real sign-in -> repository -> PR -> review -> approval -> publication journey with Mudrika, including outages and session expiry.
3. Add frontend CI checks, verify the production build and document supported environment settings.
4. Prepare an eligible free static hosting configuration, validate hosted API/cookie/CORS behavior with Mudrika, and clearly explain service sleeping or quota refusal in the UI where applicable.
5. Document browser verification and remaining limitations. Do not label unavailable live AI features as production-ready.

**Localhost increment:** start the documented stack from a clean checkout, perform the complete journey on a test PR, restart services and confirm persistence/recovery. Both contributors review the result. Real GitHub integrations require internet; offline demo mode remains available and clearly marked.

**Done when:** both components pass the release checklist and the local runbook is repeatable. A public beta additionally requires verified zero-spend hosting/inference, authorized deployment and a tested hosted journey. If those conditions fail, report a completed local release with public deployment blocked; do not claim the original public-use goal is fulfilled.

## Required increment report after every phase

The implementing Codex sessions must consolidate one report in docs/phase-reports/phase-N.md once actual evidence exists. Do not prefill success reports.

1. **Status:** complete / partial / blocked, with the exact commit(s) and component PRs.
2. **Mudrika's delivery:** backend files/behavior changed, why, and checks performed.
3. **Shivendra's delivery:** frontend files/behavior changed, why, and checks performed.
4. **Start locally:** exact commands, prerequisites and environment-variable names; no secret values. Include start/stop and migration/seed steps as needed.
5. **Open in the browser:** actual localhost URLs and numbered demo actions with expected visible results.
6. **Real versus mocked:** explicit data, identity, queue, provider and publication modes. Distinguish local UI success from verified GitHub behavior.
7. **Validation:** commands/results and failure scenarios checked; list checks that could not run.
8. **Learning walkthrough:** changed code/configuration lines with references, documentation sections, data flow and material tradeoffs.
9. **Remaining work:** blockers, compatibility changes, integration handoff and the next phase. Document any deliberate deviation from this roadmap.

A phase is not complete when only one component is ready or when the demo has not been run. You can inspect partial frontend/backend progress earlier, but the phase increment requires integrated evidence.
