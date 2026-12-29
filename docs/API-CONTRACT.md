# API agreement — draft, not implemented

Agree on this document before frontend/backend coding. Use `/api/v1` as the proposed prefix.

| Proposed route | Purpose |
| --- | --- |
| `GET /repositories` | Repositories accessible to the signed-in user |
| `GET /prs/{id}/status` | Latest review job status for an internal PR ID |
| `GET /prs/{id}/results` | Persisted review findings and summary |

Proposed review states: pending, in_progress, completed, failed. Define pagination, identifiers, timestamps, error envelope, authorization and retry behavior together. Define the explicit approval/publication endpoint before enabling comment writes. OAuth, session, installation and webhook routes remain to be designed.

This file describes intentions only. Do not assume endpoints or shared types exist.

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
