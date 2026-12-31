# API agreement — draft, not implemented

Agree on this document before frontend/backend coding. Use `/api/v1` as the proposed prefix.

| Proposed route | Purpose |
| --- | --- |
| `GET /repositories` | Repositories accessible to the signed-in user |
| `GET /prs/{id}/status` | Latest review job status for an internal PR ID |
| `GET /prs/{id}/results` | Persisted review findings and summary |

Proposed review states: pending, in_progress, completed, failed. Define pagination, identifiers, timestamps, error envelope, authorization and retry behavior together. Define the explicit approval/publication endpoint before enabling comment writes. OAuth, session, installation and webhook routes remain to be designed.

This remains a draft integration agreement. The local backend proposal described below implements a synthetic subset; do not assume real GitHub access, sessions or review processing exists.

## Examples for frontend and backend review

These synthetic examples are proposals for Mudrika and Shivendra to review together.
Treat IDs as opaque strings, timestamps as UTC ISO 8601, and cursors as opaque.

| Proposed request | Example response body |
| --- | --- |
| `GET /api/v1/repositories` | `{"items":[{"id":"repo_demo","full_name":"example/demo"}],"next_cursor":null}` |
| `GET /api/v1/prs/pr_demo/status` | `{"review_id":"review_demo","state":"in_progress","reviewed_sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","updated_at":"2026-12-29T10:00:00Z"}` |
| `GET /api/v1/prs/pr_demo/results` | `{"review_id":"review_demo","reviewed_sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","findings":[{"id":"finding_demo","severity":"warning","path":"src/example.ts","line":12,"message":"Handle the empty input case."}]}` |

## Decisions requested before integration

- **Identity and sessions.** Agree on login, logout, session lookup and installation discovery. Propose a backend-managed HTTP-only cookie and a 401 response for an expired session. Confirm allowed frontend origins, credentialed requests, cookie settings and CSRF checks for writes.
- **Lists and history.** Agree on PR discovery and history routes, stable ordering, page size and cursor expiry. Confirm how clients address a specific review when a newer review starts between status and results requests.
- **Status and errors.** Confirm the state and severity vocabulary, failure details, results availability before completion, and how to distinguish an empty successful review from missing results. Proposed error example for an expired session: `{"error":{"code":"session_expired","message":"Sign in again."}}`. Agree on permission, stale-result and quota responses and retry timing.
- **Polling.** Propose polling only while a review is pending or in progress, pausing in hidden tabs, backing off on failures and honoring server retry hints. Agree on interval and request limits.
- **Approval and publication.** Agree on the route and idempotency mechanism. A proposed request body is `{"review_id":"review_demo","expected_head_sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","approved_finding_ids":["finding_demo"]}`. Confirm server-side authorization, rejection after a head change, and how the browser learns whether individual comments were published, already published or failed.

## Phase 1 local backend proposal - awaiting Shivendra's review

Mudrika authorized this local implementation on 2026-12-29. It does not constitute both contributors accepting the complete integration contract, and no PR should be raised without her approval.

- `GET /api/v1/health` returns `{"status":"ok","mode":"development"}` by default, or mode `demo` when synthetic endpoints are enabled. This is process liveness only; no database/Redis readiness is implied.
- With `CODESENTINEL_DEMO_ENABLED=true`, the three routes above use the example response shapes. Status uses `completed` rather than `in_progress` because the fixed results are immediately available. The review ID and commit SHA match across status/results. All values are synthetic and fixed.
- Synthetic responses carry `X-CodeSentinel-Mode: demo` and `Cache-Control: no-store`. Unknown PR IDs return 404 with `{"detail":"Unknown demo pull request. Use pr_demo."}`. With demo disabled, these routes do not exist and return the framework's 404 response.
- No pagination parameters, authentication, job submission or publication routes are implemented. `next_cursor` is always null in the one-item demo. The error envelope, additional severity values, exact health contract and real session behavior remain review items.
- The default frontend origin is exactly `http://localhost:5173`. Only read methods are allowed through CORS; browser cookie credentials are not enabled. This is a local-development setting, not the future session policy.

## Phase 2 local proposal - approved for implementation by Mudrika, awaiting joint review

Live mode and Phase 1 synthetic demo mode are mutually exclusive. Nothing below changes the existing demo JSON. Mudrika has authorized the implementation PR; Shivendra must review this proposal before frontend integration.

| Route | Local proposal |
| --- | --- |
| `GET /api/v1/auth/github/login` | Redirect to GitHub App OAuth with state and PKCE; set short-lived HTTP-only flow-binding cookie |
| `GET /api/v1/auth/github/callback` | Consume one-use state, exchange code on backend, rotate session, redirect to the fixed frontend origin |
| `GET /api/v1/auth/session` | `{user:{id,github_id,login},expires_at,csrf_token}`; 401 without an unexpired session |
| `POST /api/v1/auth/logout` | Require session, exact trusted Origin and X-CSRF-Token; revoke local session and return 204 |
| `GET /api/v1/installations?cursor=...` | `{items:[{id,account_login}],next_cursor}`; only unsuspended installations of the configured App accessible to this user |
| `GET /api/v1/repositories?installation_id=...&cursor=...` | Existing `{items:[{id,full_name}],next_cursor}` shape, now scoped to an authorized installation |
| `GET /api/v1/repositories/{id}/pulls?cursor=...` | `{items:[{id,number,title,state,head_sha}],next_cursor}`; open PRs, most recently updated first |

IDs are opaque local strings; GitHub IDs remain server-side except the user's non-secret profile ID. Page size is 30; cursors are opaque and resource-scoped, with a bounded page count. A user must discover an installation/repository before querying its local ID. Before reading PRs, the backend rechecks current GitHub membership on that repository's discovery page. If ordering changes, refresh the repository list; stale local records alone never authorize access.

Live browser requests use credentials: include with an HTTP-only SameSite=Lax session cookie. Both localhost ports must use the same hostname. Secure cookies are used with HTTPS; HTTP cookies are loopback development only. Session GET returns a CSRF token; frontend logout sends it in X-CSRF-Token with a browser Origin header. The frontend never receives GitHub credentials. The App's user OAuth token grants only the intersection of user/App access; worker installation tokens come later.

Domain errors use `{error:{code,message}}`. Authentication expiry is 401, access denial 403, invalid cursor/state 400, upstream failure 502, unavailable database 503, and GitHub rate limits 429 with a safe Retry-After hint. Framework input validation still uses 422/detail. Responses must not be cached. No token refresh is implemented: session lifetime is bounded by the access token and sign-in is repeated on expiry/revocation. GitHub App registration, PostgreSQL verification and real OAuth acceptance remain pending.

## Phases 3/4 review proposal - local backend implementation

See [FRONTEND-REVIEW-CONTRACT.md](FRONTEND-REVIEW-CONTRACT.md) for the review-history, immutable review-snapshot and explicit publication shapes included in merged frontend PR #9. Mudrika has now authorized the corresponding local backend implementation. Its final backend PR still needs her approval and joint review before integration; the frontend live ReviewSource remains unavailable. Earlier sections retain the history of Phase 1/2 proposals; they are not the current status of the new services.

With CODESENTINEL_PIPELINE_ENABLED=true and valid live configuration, local routes are GET /api/v1/prs/{pr_id}/reviews (10-item pages), GET /api/v1/reviews/{review_id}, POST /api/v1/reviews/{review_id}/publication, POST /api/v1/webhooks/github and GET /api/v1/ready. Read/publication routes require a session, prior repository discovery and a current GitHub access check. The webhook instead requires GitHub's HMAC-SHA256 signature and a delivery UUID. Readiness is a local diagnostic, not authorization.

Review JSON matches the frontend proposal; next_poll_ms defaults to 5000. Publication accepts 1-5 unique known finding IDs, an exact 40-character expected SHA, trusted Origin, X-CSRF-Token and a 16-128-character alphanumeric/hyphen Idempotency-Key. CORS permits those headers only for the configured frontend origin. Budget refusal is 429/Retry-After; disabled publication is 503, changed commit/busy lease/request-key conflict is 409, access denial is 403 and upstream failure is 502. Pydantic input validation remains 422/detail.

POST webhook responds 202 only after a database commit, with accepted, duplicate and review_id; fresh deliveries also include queued. Unsupported/unconfigured-repository events do not enqueue work. The same PR/commit is unique across delivery IDs. Reused delivery IDs with different data return 409. A delivery body is bounded to 1,000,000 bytes; only metadata/hash, not its raw body, is retained.

Publication outcomes reflect saved acknowledgements, confirmed existing comments or explicit failure/unconfirmed status. Uncertain writes are not automatically retried. Batched GitHub publication binds the reviewed commit and immediately checks the current head; PostgreSQL and GitHub cannot perform a shared atomic transaction. See the [backend runbook](BACKEND-REVIEW-SETUP.md) for operational bounds and limitations. No frontend files are changed by this backend milestone.
