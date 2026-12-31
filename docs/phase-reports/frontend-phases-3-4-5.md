# Combined frontend increment - Phases 3, 4 and 5

**Status:** frontend demo workflows and release checks are implemented together in frontend/phases-3-4-5, based on shared main 2d3c9c7. One final combined PR is authorized; no phase-specific PRs are created. This is not a claim of complete full-stack Phases 3–5 or public release.

The backend still stops at Phase 2. Review processing, real history/results, provider inference and GitHub comment publication are absent. PostgreSQL/GitHub App acceptance is also pending from Phase 2. No backend files, paid plans, cloud resources or real GitHub comments are changed by this frontend work.

## Phase 3 frontend delivery

- Added a typed review-source boundary and runtime schemas for identity/commit-aware snapshots, findings, history and receipts.
- Added a persistent synthetic source with queued -> in_progress -> completed progression, explicit reviewer failure and previous-commit history.
- Added serialized polling: hidden tabs pause requests, navigation aborts work, terminal states stop polling, and transient read failures back off and stop after three failures. Auth/permission/stale/quota failures stop automated retries.
- Added history selection/pagination controls, commit/provider labels, severity/search filtering, empty/error states and safe text rendering. Quota states disable manual retry for the displayed delay.
- Live PR metadata remains separate from synthetic findings. No missing endpoint or failed real request silently becomes demo success.

Local increment: open #review-demo, choose queued progress, inspect completion/findings, select prior history and see stale publication blocked. Refresh retains synthetic history. No worker, Redis, database job or webhook is implied.

## Phase 4 frontend delivery

- Added finding selection, exact destination/commit confirmation and duplicate-submission guards.
- Added fresh-snapshot checks before submitting, stable in-memory keys for uncertain retries, and validation of confirmed per-finding outcomes.
- Added published/already-published/failed simulations, persisted receipts and per-finding deduplication. Confirmed partial failures leave only failed findings selected for a new explicit attempt.
- Added permission, quota, stale commit and unknown-outcome handling. Unknown outcomes ask for authoritative refresh; cancellation does not claim a server write was reversed.
- Confirmation supports keyboard focus wrap, Escape/cancel and focus restoration. Untrusted text is never inserted as HTML or interpreted as a link.

Local increment: select findings, inspect/cancel confirmation, confirm a simulation and refresh to inspect outcomes. Choose Partial publication failure to inspect retry behavior. No GitHub comment or AI request occurs.

## Phase 5 frontend delivery

- Refined responsive layouts, labels, focus states, loading/empty/error states and reduced-motion behavior.
- Added a recoverable view boundary and lazy review screens.
- Added production-build browser tests, automated axe checks and compressed asset budgets.
- Added public-only standard-runner CI with pinned actions, read-only permissions, timeout/cancellation, no caches/artifact uploads and no deployment step.
- Added relative static asset builds, explicit offline-only build and release/rollback runbook. Offline builds hide account access and disable backend probes.

No site has been deployed. Hosted sessions, backend worker/inference eligibility and actual publication remain unverified. Automated accessibility checks do not establish a manual screen-reader audit.

## Commands and evidence

From frontend/: `npm ci`, `npm run dev -- --host localhost`, then open http://localhost:5173/#review-demo. Stop with Ctrl+C. No environment variables or credentials are required. Use npm.cmd on Windows if needed.

Validation: `npm run verify`; set PLAYWRIGHT_CHANNEL=msedge locally or install Chromium, then `npx playwright test`. Static-demo verification: `npm run build:offline`, `npm run check:bundle`, `npm run preview`.

- 21 behavioral tests passed, including the original account tests and new source/polling tests, with the 120-read polling cap covered.
- All 9 final production browser tests passed in installed Edge: history/filtering, modal keyboard/cancel/focus, duplicate submission, partial retries, progress/error states, untrusted text/storage recovery, narrow mobile/reduced-motion/axe, and a controlled account/CSRF logout journey.
- Lint, TypeScript, ordinary build and offline build passed. Combined compressed JS was 106.4 KiB for the ordinary build and 103.7 KiB for offline; CSS was 1.8 KiB, below the 180/16 KiB budgets. Asset paths are relative.
- The offline production artifact was separately exercised in a browser: it opened the review demo, hid account access, simulated publication and made zero API/GitHub requests. Desktop/mobile screenshots were inspected locally and remain in the ignored tooling directory.
- No backend files changed. Documentation links and whitespace checks passed before publication. The build retains two non-failing annotation warnings from the existing Zod dependency.

Acceptance uses synthetic state/controlled HTTP responses, not real OAuth/GitHub/AI. Hosted CI must be observed on the actual final PR; local checks alone do not claim CI success.

## API handoff

See docs/FRONTEND-REVIEW-CONTRACT.md. The proposed live HTTP adapter requires explicit approval and joint backend review; it has not been implemented while that approval is pending. ReviewSource and the live-unavailable view are ready for future integration. No backend endpoint has changed.

The backend owns authorization, current-head checks, durable jobs, provider quotas, CSRF, atomic idempotency and per-finding receipts. Browser controls support those rules; they do not enforce them across devices. Full phases require a verified joint backend journey.

Code/configuration explanations are in docs/learning/FRONTEND-PHASES-3-4-5.md and its source map. Only one final PR is to be opened for this combined work.
