# Phase 2 backend walkthrough

This is backend code and local test evidence, not a completed live integration. PostgreSQL and the GitHub App remain unconfigured. Shivendra's frontend has not been changed and still renders Phase 1 fixtures. Mudrika separately authorized publishing the implementation PR after reviewing the local delivery.

## Read the implementation in this order

1. **config.py** extends the existing settings with an opt-in live flag, masked database/credential settings, App identity, backend origin and an eight-hour maximum session lifetime. Required live settings are checked together. Live and synthetic modes cannot overlap. SQLite is test-only; live development uses PostgreSQL. Frontend/backend must share hostname and scheme for cookie behavior. Existing Phase 1 settings and demo routes remain compatible.
2. **models.py** describes persisted records using SQLAlchemy. A model is a Python representation of a table; a mapped attribute is a column. These models do not create tables on import. UUID strings are public opaque IDs; numeric GitHub IDs are stable upstream identifiers. Constraints and foreign keys enforce identity and relationships.
3. **database.py** creates the connection engine and session factory. An engine manages database connections; a database Session is a unit of work, unrelated to a browser login session. pool_pre_ping checks reused connections. hide_parameters prevents SQL exception formatting from displaying bound parameters. Each request gets a scoped session; closing it rolls back uncommitted work. SQLite-specific pooling and foreign-key setup exist for tests only.
4. **migrations/** plus **alembic.ini** implement explicit schema upgrades. Revision 0001 creates the eight application tables, indexes and constraints. downgrade reverses them in dependency order. env.py reads the masked database URL, accepts an injected connection for tests, or generates PostgreSQL SQL offline. It does not print credentials or silently migrate during application startup.
5. **security.py** centralizes standard security primitives: secrets generates unpredictable tokens, SHA-256 stores a one-way identifier for random session/state tokens, S256 PKCE binds code exchange to the login attempt, and the established Fernet implementation encrypts recoverable server-side GitHub credentials. No cryptographic algorithm is invented here.
6. **github.py** is the bounded-time HTTP adapter. It exchanges OAuth codes using the server's client secret, and sends user access tokens only to the fixed GitHub API host. Redirect following is disabled. Incoming identity, repository and PR data is validated before use. Raw provider errors and credentials are not returned to the browser. GitHub 401/403/429/network failures become safe application errors. Link headers only indicate another page; arbitrary upstream URLs are never followed.
7. **auth.py** implements login, callback, session lookup and logout. Request dependencies load an unexpired local session; route functions cannot bypass that dependency accidentally by omitting a check inside the handler. See the sequence below.
8. **pagination.py** encodes a resource identifier and page number into an opaque cursor, validates scope and bounds, and caps browsing at 1,000 pages of 30. These cursors are not encrypted or authorization credentials. Permission checks still apply independently.
9. **browsing.py** handles installations, repositories and PRs. It requires a session, records only discoveries authorized through the user's App token, rechecks live repository membership before reading PRs, and persists the authorized summaries. Saved records alone never authorize a read. See the access sequence below.
10. **live_schemas.py** specifies browser-facing identity, installation and PR responses. It excludes provider credentials and internal session hashes. The existing Phase 1 RepositoryPage is reused, preserving its JSON field names.
11. **errors.py** defines a small domain error with status/code/message and optional retry hint. Its response handler always returns a safe JSON envelope with no-store. main.py adds sanitized database/upstream-validation handling and clears invalid cookies.
12. **main.py** assembles routes and dependencies. Its lifespan opens/closes live resources, with cleanup in finally. Demo routes load only in demo mode; auth/browsing routes load only in live mode. Live CORS permits the single trusted origin, credentials and POST logout. Live responses use no-store and no-referrer. Health still indicates process liveness, not database readiness.
13. **__main__.py** is the safe executable entrypoint. It launches Uvicorn on loopback with access_log=False so callback query strings are not written to access logs. Use the documented command rather than enabling access logs on OAuth endpoints.

## Every persisted field and why it exists

| Table | Columns and meaning |
| --- | --- |
| users | id: internal UUID primary key; github_id: unique upstream identity; login: current display login |
| oauth_attempts | state_hash: one-use lookup key; binding_hash: hash of browser-binding cookie; encrypted_verifier: recoverable PKCE verifier; expires_at: UTC epoch seconds limiting a login attempt to ten minutes |
| user_sessions | id: internal UUID; token_hash: unique digest of the browser cookie, not the raw token; user_id: owning user; encrypted_access_token: Fernet ciphertext; csrf_token: separate anti-CSRF value returned only through session lookup; expires_at: UTC epoch deadline bounded by provider token lifetime and local policy |
| installations | id: local UUID; github_id: unique GitHub installation ID; account_login: installation's owning account label |
| installation_access | user_id and installation_id: a compound primary key linking discoveries to the exact user |
| repositories | id: local UUID; github_id: unique upstream repository ID; installation_id: its installation; full_name: validated owner/name used in fixed-host API paths |
| repository_access | user_id and repository_id: user-specific discovery grant; discovery_page: the page to recheck for current membership before PR access |
| pull_requests | id: local UUID; repository_id and number: unique repository-local PR identity; title/state/head_sha: last fetched authorized summary |

String(n) bounds database text length, Text holds longer text/ciphertext, BigInteger holds GitHub IDs and epoch timestamps, and ForeignKey links another table. CASCADE applies only where explicitly declared. unique prevents duplicate stable identities; primary_key identifies rows. mapped_column defaults run on insertion/flush rather than at class definition time.

## Login: follow the data step by step

1. GET login generates three independent random values: state, browser binding and PKCE verifier. It removes expired attempts/sessions, stores only hashes for state/binding, encrypts the verifier, and commits before redirecting.
2. The backend sends GitHub the public client ID, exact callback, state and S256 challenge. The client secret and verifier are not placed in this redirect URL. An HTTP-only binding cookie lasts ten minutes.
3. Callback requires both the returned state and matching browser cookie. One DELETE ... RETURNING atomically consumes an unexpired matching attempt. Commit happens before contacting GitHub, so replay cannot exchange the same state twice, even if the upstream request fails.
4. Denied authorization, missing code or bad state returns a safe error. The verifier is decrypted only server-side. The code exchange includes the client secret and original verifier.
5. The returned user token fetches /user. The stable GitHub ID creates/updates a user. The previous browser session is revoked, preventing session fixation during sign-in.
6. A new random browser session token is generated. Only its hash is stored in the database. The provider token is encrypted. Session expiry is set from the access-token deadline and bounded to eight hours; no refresh token is stored.
7. Commit persists the session, then an HTTP-only SameSite=Lax cookie is set. HTTPS adds Secure. The redirect destination is fixed to the configured frontend, preventing arbitrary return-URL redirects.
8. Session lookup hashes the cookie, checks its deadline, loads its owner and returns identity/expiry/CSRF token. It never returns GitHub credentials or an encrypted token blob.
9. Logout requires that session, an exact trusted Origin and a constant-time comparison with the supplied X-CSRF-Token. On success the database row is deleted and the cookie expires. This logs out of CodeSentinel, not the user's entire GitHub account.

The HTTP-only session is the login credential. The CSRF token is separate: it proves the write request originated from a page allowed to read the session response. CORS alone is not authorization. A stolen database file without the encryption key should not reveal recoverable GitHub access tokens; protect both files separately.

## Browsing: why saving a repository does not grant access forever

1. Installations are fetched using the current GitHub App user token. Other App IDs and suspended installations are omitted. Each discovered installation is linked to the requesting user.
2. Repository listing first requires that user-specific installation link. It fetches GitHub's user-installation repository endpoint using the same user's token, persists the returned summaries and records their discovery page for this user.
3. PR listing first requires a repository discovery link for this user. Guessing another user's opaque repository ID is insufficient.
4. It then fetches the current GitHub repository page and verifies the repository ID still appears. If access was removed or ordering moved the record, it fails closed and asks for a list refresh.
5. Only a currently authorized validated owner/name is used to fetch PRs. Records are updated under the unique repository/PR-number key. A user with stale local records receives no cached private PR data.
6. A provider 401 revokes the local session and asks for sign-in. Permission errors refuse access, rate limits return 429/Retry-After, network errors return 502, and database failures return 503. None of these become synthetic successful data.

The current page recheck deliberately favors denial over returning data when ordering changes. It can require an extra list refresh and adds an upstream request. This conservative behavior can be improved later without removing permission checks.

## Syntax and repeated lines

- Imports bring in the named standard-library, third-party or project definitions. They do not invoke the imported functions.
- `class X(BaseModel)` defines a validated JSON model; `class X(Base)` defines a database model. `Mapped[T]` describes a mapped database attribute, while a normal `name: type` on BaseModel describes a JSON field.
- `Annotated[..., Depends(...)]` tells FastAPI how to obtain a database session or authenticated actor. The dependencies are shared within one request.
- `@router.get/post` registers a method and path. Response models validate and document returned JSON. Raising ApiError stops normal execution; the registered handler creates the error response.
- `db.scalar(select(...))` fetches one value/object; `.where(...)` adds parameterized conditions. `db.add` schedules insertion, `db.flush` assigns generated IDs without committing, and `db.commit` persists the transaction. No user values are concatenated into raw SQL.
- Comprehensions and loops transform provider records into public models. Each item is validated first. UUIDs remain opaque to the frontend.
- A `with` block scopes cleanup. `yield` in get_db provides a session until the request finishes. The async lifespan's finally closes resources on shutdown.
- Curly braces form dictionaries; square brackets form lists; closing brackets/parentheses finish the surrounding expression. Repeated migration Column/index/constraint lines apply the table/field meanings listed above. No schema operation runs until Alembic invokes upgrade/downgrade.

For exact current source line references and per-block annotations, see [the generated source map](PHASE-2-SOURCE-MAP.md). It includes each executable statement and its source span, alongside these field/security explanations. Blank lines and repeated closing punctuation carry structure rather than extra behavior.

## Tests and configuration changes

test_phase2.py runs migrations against isolated test databases and uses an HTTP mock transport: it exercises the real GitHub adapter without sending credentials to the network. It checks login, PKCE, state binding/replay/expiry, session rotation/expiry, CSRF, live CORS, cross-user access, revoked membership, empty data, pagination, rate limits, malformed data and network failures. It checks application recreation, database-file reopen, schema consistency and migration downgrade/upgrade.

test_phase2_config.py checks missing/invalid secrets, wrong hosts/schemes, test-only SQLite, bounded session TTL, masked settings repr, cursor bounds, Secure/HTTP-only cookies and disabled access logging. All test identities and secrets are synthetic. Existing Phase 1 tests remain unchanged and continue to run.

pyproject.toml adds SQLAlchemy for models, Alembic for migrations, psycopg binary for PostgreSQL connectivity, cryptography for Fernet, and moves httpx2 into runtime dependencies for real API requests. uv.lock records their exact versions, transitive dependencies and artifact integrity metadata. Repeated lock records have the same generated meaning described in the Phase 1 walkthrough.

backend/.env.example adds off-by-default live settings and commented credential placeholders. It contains no working credentials. alembic.ini declares migration location/import path and platform-native path splitting. The Mako template supplies future revision IDs/imports and upgrade/downgrade bodies; generated migrations remain explicit, reviewed Python.

The setup guide explains prerequisites and safe local commands. API-CONTRACT.md records Mudrika's approved local proposal, not joint acceptance or a hidden frontend change. AGENTS.md advances the local scope to Phase 2 while retaining the approval requirement for PRs. README/status reports distinguish implemented code from real integration still blocked by missing services. The Phase 1 walkthrough is labelled historical because its original line numbers have changed.
