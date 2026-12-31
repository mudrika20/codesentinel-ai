# Review contract - frontend proposal with local backend implementation

This document records the Phase 3/4 shapes included in merged frontend PR #9. Mudrika subsequently authorized implementing these routes on the local backend branch. That implementation and its operational limits await the final backend PR/joint integration review. The frontend's review workspace still uses its clearly labelled offline ReviewSource. Live GitHub PR views continue to explain that reviews are unavailable; backend code does not silently enable a browser adapter.

The live HTTP adapter is not implemented in this backend milestone. Follow [API-CONTRACT.md](API-CONTRACT.md) and [the backend runbook](BACKEND-REVIEW-SETUP.md) for exact local routes, limits and remaining acceptance checks. Neither offline demonstrations nor simulated backend tests satisfy real integrated acceptance.

## Proposed reads

| Route | Response |
| --- | --- |
| GET /api/v1/prs/{opaque_pr_id}/reviews?cursor=... | `{items: Review[],next_cursor: string|null}`, newest first, bounded pages |
| GET /api/v1/reviews/{opaque_review_id} | One immutable review identity with current PR head metadata and publication receipts |

Review fields: id, pr_id, state (pending/in_progress/completed/failed), reviewed_sha, head_sha, provider_mode (mock/live), created_at, updated_at, summary, failure (string/null), findings, publication, can_publish, next_poll_ms. Timestamps are UTC ISO 8601; SHAs are 40 lowercase hexadecimal characters. next_poll_ms is 1,000-120,000. A review ID identifies one reviewed commit; it must never be reused for another snapshot.

Each finding has id, severity (error/warning/info), path, 1-based line, message and suggestion (string/null). Content is untrusted and rendered as text, including Markdown-like or HTML-looking strings. Finding IDs must be unique within a review. Publication receipts reference existing findings, with one latest receipt per finding.

The frontend selects a review by ID rather than repeatedly reading an ambiguous latest-results route. The existing Phase 1 synthetic status/results routes remain unchanged and are not silently treated as the future live review contract.

## Proposed explicit publication

POST /api/v1/reviews/{opaque_review_id}/publication

Body: `{expected_head_sha,approved_finding_ids}`. Headers: Content-Type application/json, X-CSRF-Token and Idempotency-Key. Browser credentials must be included; user GitHub tokens are never passed to the frontend. The exact additional CORS headers must be agreed and implemented by the backend before enabling this integration.

Response: `{review_id,reviewed_sha,outcomes:[{finding_id,status,message}]}`. Outcome status is published, already_published or failed. The response must account for each requested finding exactly once, including partial failures. It must describe recorded outcomes, not merely approval acceptance. If publication becomes asynchronous, add an explicit receipt/polling contract; do not return speculative published status.

Backend responsibilities: authorize current user/installation/repository; verify reviewed commit and current head; require explicit approvals; enforce quotas; persist idempotency receipts and per-finding/commit deduplication before reporting outcomes; reject mismatched payloads for a reused request key; handle partial failures and revoked permissions safely. An idempotency key is not a credential or a substitute for authorization. The frontend's in-memory retry key and disabled button alone cannot enforce safe publication across devices or reloads.

## Errors, cancellation and limits

- 401 clears the account and private review state; 403 denies access; 404 reports unavailable review; 409 blocks stale results; 429 stops polling and disables retries for the advertised delay; 5xx/network errors use bounded exponential backoff for reads. No error falls back to mock data.
- Retry hints should use Retry-After and reviewed next_poll_ms. Polling is serialized, pauses in hidden tabs, stops on terminal states, and cancels on navigation/unmount. Cancellation does not imply a server-side write was reversed.
- After an uncertain publication outcome, refresh authoritative receipts before retrying. Reuse the key for the same payload while the view exists. The backend must still deduplicate by finding/commit after a page reload or a different key.
- The backend rechecks current authorization/head identity and binds the reviewed commit immediately before publication. GitHub and the database cannot share an atomic transaction; a head/permission change during the external request remains possible. A browser preflight cannot eliminate that race.
- Size limits, history page size, permission vocabulary, provider identifiers and server publication/job retry policy remain joint review items. Provider labels must reflect the actual service; a mock reviewer must never be labelled real AI analysis.

## Integration handoff

Keep live review support unavailable until this proposal is accepted and implemented. Wire the ReviewSource interface to the accepted API without changing the safe offline source or silently mapping incomplete Phase 1 responses. Exercise the real browser journey on a dedicated test repository before claiming full-stack completion. No backend files are changed in this frontend milestone.
