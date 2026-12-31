# Frontend Phases 3–5: step-by-step learning walkthrough

This explains the combined frontend change. It does not claim a completed backend pipeline, real AI review, GitHub comment write or public deployment. New review workflows use an explicitly synthetic source. Existing live Phase 2 account APIs stay separate.

## 1. Follow the data from source to screen

1. main.tsx selects the view from the URL hash. #review-demo lazy-loads ReviewStudio; the GitHub account view still loads Workspace. A recoverable view boundary displays an honest error if rendering/module loading fails.
2. ReviewStudio selects a synthetic scenario and creates a stable demo source. It passes a synthetic PR context and the source to ReviewPanel. Changing scenarios remounts the panel so old selection, dialogs and requests cannot leak into the new scenario.
3. ReviewPanel loads history for the exact PR, selects one review ID and starts the polling controller for that immutable review identity. The source returns typed snapshots; source/PR mismatches are rejected instead of displaying unrelated results.
4. The panel renders state, provider, reviewed/current commits, findings and prior history. Filters change what is visible, not which PR or source is being queried. Selected findings across all filters are counted explicitly.
5. Approval opens a modal naming the destination, commit and exact findings. Cancel does nothing. Confirm rechecks the snapshot and invokes the source's publication operation. Results appear only after validated confirmation; the demo writes synthetic receipts in sessionStorage rather than posting to GitHub.
6. Real PRs in LiveWorkspace display a separate unavailable-review panel. They never borrow these synthetic findings. The proposed HTTP contract is documented but no unapproved review HTTP client is enabled.

## 2. Types and validation: src/reviews/types.ts

z.object builds runtime validators; z.infer derives TypeScript types from them so compile-time types and runtime shapes agree. A regular expression constrains commit SHAs. Literal enums restrict job state, severity, provider and outcome vocabulary. Positive integer lines are 1-based. ISO datetimes preserve timestamps, and polling hints are bounded between one and 120 seconds.

- Finding: id identifies the item; severity is error/warning/info; path/line locate it; message/suggestion are untrusted plain text.
- Review: id identifies one reviewed commit; pr_id identifies its PR; reviewed_sha and head_sha permit staleness checks. state describes the job, provider_mode labels mock/live correctly, created_at/updated_at support history, summary/failure explain the result, and findings/publication hold validated data. can_publish is a source permission hint, not browser-enforced authorization. next_poll_ms sets a bounded refresh hint.
- Publication: review_id/reviewed_sha bind a confirmed outcome to its snapshot; each finding has published/already_published/failed plus a plain-text message. Duplicate/unknown finding receipts fail validation.
- ReviewSource describes history/read/publish operations and source mode. It is a transport boundary, not a network implementation. PullContext provides destination labels and commit identity; PublishInput includes only expected head and explicitly approved finding IDs.
- Helpers identify terminal/stale reviews, previously published findings and publication eligibility. ReviewError carries safe status/code/retry metadata; its display helper translates failures without leaking raw responses.

## 3. Synthetic provider: src/reviews/demo.ts

seed creates two synthetic history entries, including a prior commit, and scenario-specific findings/failure state. No user code is fetched or executed. Mock progress is calculated from the created timestamp and clock; completed progress does not regress if the clock changes.

The versioned storage key includes PR and scenario, isolating fixtures. load parses stored JSON with runtime validation. Missing data seeds a new demo; corrupted data produces an error, not fake success. write catches blocked storage; reset removes only the current demo key. All records are synthetic; no live session token, source code or GitHub credential is stored here.

history checks PR scope. read checks the review ID and returns a cloned snapshot so caller mutation cannot change the provider. check rejects aborted calls and explicit quota/permission/expiry/outage scenarios before writing.

publish requires a completed current review, matching expected head and a nonempty unique set of known findings. A fingerprint binds a request key to one payload. Reusing the same key returns the same receipt; changing the payload for that key is rejected. A different key still returns already_published for successes instead of duplicating them. Failed-only attempts preserve earlier successes. These are synthetic examples of rules the real backend must enforce durably, not proof of server idempotency.

## 4. Polling: src/reviews/polling.ts

wait returns a promise using a timer and abort listener, clearing the timer on cancellation and the listener on normal completion. pollReview awaits each read before scheduling another; requests cannot overlap.

Hidden pages wait without making requests. A successful response updates the snapshot, resets the transient failure count and stops on completed/failed. Pending/running responses use the bounded source hint. Network/server failures back off to four then eight seconds, stopping after three failures. Auth/permission/missing/stale/quota errors stop automatic retries. A maximum of 120 reads per view prevents a permanently pending job from polling forever; explicit refresh starts a new bounded attempt. Navigation aborts requests/timers and prevents late state updates.

The visibility function, wait function and source are injectable so tests exercise scheduling without real sleeps or APIs. No worker is started by this polling code.

## 5. Review screen: src/reviews/ReviewPanel.tsx

State tracks history/loading/errors, cursor stack, selected review/snapshot, selected findings, filters, confirmation, pending publication, outcomes and retry time. Refs hold an active mutation guard, retry keys, the confirmation trigger and the latest account-expiry callback. Refs persist across renders without triggering them.

The history effect scopes reads to the PR and cancels when source/PR/page/refresh changes. It validates returned PR identity. The snapshot effect clears old transient selection and polls one review ID; cleanup cancels both polling and a pending mutation. The quota timer runs only during cooldown and stops when it expires. Private/live state is owned by the existing account parent and unmounts on logout/expiry.

eligible combines completion, permission, head equality and cooldown. Filtering uses lowercased plain strings; it does not interpret HTML or Markdown. Select visible affects only eligible unposted findings, while the count includes selections hidden by filters. IDs from a different review are cleared when switching history.

publish guards synchronously against double invocation, obtains/reuses an in-memory request key, re-reads the review and checks PR/review/head identity. The source must still atomically check authorization/commit on the server: the browser precheck alone cannot prevent a race. It validates all returned outcomes against the submitted IDs/review/commit before showing success.

Unknown/failed responses do not imply publication succeeded or was reversed. An uncertain attempt retains its key and asks for authoritative refresh. A confirmed outcome releases that key so a deliberate failed-only retry is a new operation; the provider must still deduplicate successful findings. Partial failures leave failed IDs selected and successful IDs disabled. Abort cleanup prevents late UI writes, but does not claim to undo a real server write.

The render branches distinguish loading, empty history, pending/running, failed review, no findings, stale result, permissions, quota and confirmed outcomes. Text/code/pre elements render strings safely. A native dialog receives exactly the selected findings and source labels. Demo labels remain visible even after a simulated success.

## 6. Confirmation and recovery

Confirmation.tsx opens a native modal through a ref/effect and closes it on cleanup. Its labelled title/description identify the purpose; Cancel starts focused. Tab/Shift+Tab wrap between enabled controls, Escape cancels when safe, and busy submission prevents duplicate controls or dismissal. Closing restores focus to the original trigger. ReviewPanel alone decides when to call the operation; opening the dialog is not approval.

RecoverableView is a React error boundary. Its static error-state method switches rendering to a recoverable message and reload button. It logs no private props, does not claim a failed render posted anything, and resets on hash-view changes through its key.

Official background: [React effects/cleanup](https://react.dev/reference/react/useEffect) and [native dialog behavior](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog).

## 7. Existing views and styling

main.tsx adds Review demo navigation, a Suspense loading state, the error boundary and an offline-only build mode. Offline builds hide live account navigation, open the review demo and replace the backend probe with an explicit offline notice. Ordinary local builds retain the Phase 2 live workspace. No source silently changes mode because an API failed.

Workspace.tsx adds the review panel to a selected synthetic Phase 2 PR through a stable source/context and lazy loading. LiveWorkspace.tsx adds LiveReviews to selected real PRs; that component shows real destination metadata and an unavailable message with an explicit separate-demo link. Its source does not call nonexistent review endpoints.

styles.css extends the existing green/neutral palette. It adds minimum control sizes, disabled appearance, wrapping/min-width rules, responsive history/detail grids, selected-history borders, metadata layout, finding/severity cards, plain-text suggestions, confirmation/backdrop and reduced-motion handling. Status/severity always includes readable text rather than relying on colour. Explicit field labels and generated IDs avoid ambiguous controls. Browser/axe checks cover the implemented states; manual assistive-technology testing remains pending.

## 8. Build and configuration lines

- package.json adds preview (local production server), check:bundle (relative paths/size budgets), verify (lint/tests/types/build/budget) and test:e2e (fresh build/browser tests). Existing dev/build/account commands remain.
- @playwright/test adds browser automation; @axe-core/playwright adds automated accessibility checks. package-lock.json pins their resolved versions, transitive dependencies, registry URLs and integrity metadata. It is generated and committed with the manifest.
- vite.config.ts sets base './' so static assets resolve beneath a project subpath. Hash navigation needs no custom history rewrite.
- .env.example contains only public API origin and offline-mode settings. .env.offline sets VITE_OFFLINE_ONLY=true; it contains no secret. .gitignore allows that deliberate public file and ignores browser-test output/report directories.
- check-build.mjs reads dist/index.html, rejects root-absolute asset links, gzips generated JS/CSS and enforces 180/16 KiB project budgets. These are combined asset regression limits, not a bandwidth/runtime service guarantee.
- playwright.config.ts selects the e2e folder, serial workers, timeouts, optional installed browser channel and production preview server. Tracing is off; no recordings/private data are uploaded.
- frontend.yml uses only read permission, cancels superseded runs, skips private repositories, runs a standard Ubuntu job for at most 15 minutes, pins checkout/Node actions, installs locked packages and runs the checks/browser tests. It configures no deployment, cache or artifact upload. See the release runbook for verified free-tier scope and current sources.

## 9. Tests, reports and remaining work

The original account tests remain. New unit tests cover source persistence/scope, progress, idempotency, partial failures, storage errors, invalid selections, stale commits, cancellation and polling bounds. Production browser tests cover filtering/history, modal keyboard behavior, duplicate submission, partial retries, progress/error states, untrusted strings, corrupt-storage recovery, mobile/reduced-motion/axe checks and a controlled Phase 2 account journey.

The release runbook explains local/static commands and what a future deployment must verify. The contract proposal describes future backend responsibilities without changing backend code. Three frontend increment notes link to the combined report, explicitly separating frontend readiness from full-stack completion. AGENTS.md records the authorized combined scope and English preference. README files link to the new demo while retaining original setup references as historical snapshots.

For current statement-by-statement line references, see [FRONTEND-REVIEW-SOURCE-MAP.md](FRONTEND-REVIEW-SOURCE-MAP.md). Line spans include repeated object/JSX arguments and closing punctuation; field meanings and security rationale are above. They are a snapshot and will change with later edits.
