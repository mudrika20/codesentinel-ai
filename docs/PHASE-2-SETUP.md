# Phase 2 backend setup - real integration still pending

Mudrika confirmed that PostgreSQL and a CodeSentinel GitHub App are not configured. The backend code is implemented and tested with simulated GitHub responses and isolated SQLite databases. That does not establish a real GitHub login or PostgreSQL run. Do not mark Phase 2 complete yet.

This milestone is loopback-only development; it does not authorize cloud services, public exposure, paid infrastructure or changes to Shivendra's frontend. Keep all credentials in ignored backend/.env, never in chat, Git, browser variables or logs.

## 1. Install the updated locked dependencies

From the repository root:

```powershell
cd backend
..\.tools-venv\Scripts\uv.exe sync --locked
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

If the tooling environment is absent, first follow backend/README.md. Do not overwrite an existing .env. Remove any old CODESENTINEL_DEMO_ENABLED process override before switching modes.

## 2. Prepare local PostgreSQL

Install a suitable local PostgreSQL server, or use the existing root Compose service when a Docker/Compose engine is available:

```powershell
# From the repository root, after Docker is installed and running:
docker compose config --quiet
docker compose up -d postgres
```

Docker is currently unavailable, and neither command has been verified here. Redis is not required by Phase 2. The Compose defaults are local-only and bind to loopback; never reuse their password on a public database. If you change the root .env credentials or port, use matching values in the backend URL. With the unchanged local defaults:

```dotenv
CODESENTINEL_DATABASE_URL=postgresql+psycopg://codesentinel:local-development-only@localhost:5432/codesentinel
```

Use PostgreSQL, not SQLite, for the live development service. SQLite is explicitly allowed only in automated test settings. No database tables are created automatically on application startup; migrations are deliberate.

## 3. Register a development GitHub App

In Mudrika's GitHub account, open Settings > Developer settings > GitHub Apps > New GitHub App. Registration has not been performed by Codex.

- Pick an available development App name.
- Homepage URL: http://localhost:5173.
- User authorization callback URL: http://localhost:8000/api/v1/auth/github/callback.
- Keep user access token expiration enabled. This implementation asks the user to sign in again after expiry; it does not store/use refresh tokens.
- Repository permissions: Contents read, Pull requests read/write and Metadata read. Do not request repository administration or workflow permissions. Phase 2 only reads; publication is a later milestone.
- Leave webhook delivery inactive for Phase 2. Configure verified pull-request webhooks in Phase 3.
- For initial testing, limit installation to a dedicated test repository and the intended test account.
- Record the numeric App ID and the App's client ID. Generate a client secret and save it directly in backend/.env. The numeric App ID and client ID are different.

Use credentials from this GitHub App, not a separate classic OAuth App or a developer PAT. The GitHub App's user OAuth flow identifies the person and permits requests constrained by both user and App access. It supports the user-installation/repository discovery endpoints we need. Installation tokens/private keys for asynchronous workers are a later step and are not needed by this Phase 2 implementation.

Add locally:

```dotenv
CODESENTINEL_GITHUB_APP_ID=your-numeric-app-id
CODESENTINEL_GITHUB_CLIENT_ID=your-app-client-id
CODESENTINEL_GITHUB_CLIENT_SECRET=your-app-client-secret
```

These are placeholders, not working credentials. Do not paste the secret into chat. GitHub App registration and real permissions/callback behavior still need to be verified in your account.

## 4. Generate the token-encryption key locally, without printing it

Run this once from backend/ after the .env file exists:

```powershell
@'
from pathlib import Path
import re
from cryptography.fernet import Fernet

path = Path('.env')
content = path.read_text(encoding='utf-8')
if re.search(r'^\s*(?:export\s+)?CODESENTINEL_TOKEN_ENCRYPTION_KEY\s*=', content, re.M):
    raise SystemExit('Existing encryption key preserved; do not overwrite it.')
key = Fernet.generate_key().decode()
path.write_text(content + '\nCODESENTINEL_TOKEN_ENCRYPTION_KEY=' + key + '\n', encoding='utf-8')
print('Encryption key saved locally. Its value was not printed.')
'@ | .\.venv\Scripts\python.exe -
```

The script reads the ignored settings file, refuses to replace an existing key, generates a standard Fernet key, and appends it without displaying its value. Preserve this key while sessions exist: replacing it makes stored GitHub credentials unreadable and requires fresh sign-in. Do not commit database dumps or this key. A deployment key-management/rotation process is outside this local milestone.

## 5. Migrate and start live mode

Set these values in backend/.env after all required settings above are present:

```dotenv
CODESENTINEL_ENVIRONMENT=development
CODESENTINEL_DEMO_ENABLED=false
CODESENTINEL_LIVE_ENABLED=true
CODESENTINEL_BACKEND_ORIGIN=http://localhost:8000
CODESENTINEL_FRONTEND_ORIGIN=http://localhost:5173
```

Both browser origins must use the same scheme and hostname for the host-only session cookie. Do not mix localhost with 127.0.0.1. HTTP cookies are for local development only; HTTPS sets Secure. The environment validator rejects external hosts and unsupported production mode.

```powershell
..\.tools-venv\Scripts\uv.exe run --locked alembic upgrade head
..\.tools-venv\Scripts\uv.exe run --locked python -m codesentinel_api
```

The entrypoint binds 127.0.0.1:8000 and disables request access logs because OAuth callback URLs contain sensitive query parameters. Do not enable access logging or proxy query logging for these routes. Stop any old process on port 8000 first; stop the new process with Ctrl+C. If PostgreSQL is unreachable, database-dependent routes return a sanitized 503; health is still process liveness only.

## 6. Verify the backend in your browser

1. Open http://localhost:8000/api/v1/auth/github/login, authorize the development App, and return through the callback. The destination is fixed to your configured frontend; arbitrary redirect targets are not accepted.
2. The callback creates an HTTP-only session and redirects to http://localhost:5173/#repositories. The current frontend still uses Phase 1 fixtures and has no Phase 2 login interface; that is Shivendra's next implementation task.
3. Open http://localhost:8000/api/v1/auth/session. Expect user identity, expiry and a CSRF token; no GitHub access token is returned.
4. Open http://localhost:8000/api/v1/installations. Expect only installations accessible to your user and configured App. Copy an opaque local installation ID.
5. Open `/api/v1/repositories?installation_id=THE_LOCAL_ID`. Copy an opaque repository ID.
6. Open `/api/v1/repositories/THE_LOCAL_REPOSITORY_ID/pulls`. Expect open PR summaries. Empty lists are valid success responses.
7. Follow next_cursor values exactly. Do not interpret them or reuse them for another resource. Listing is bounded to 30 items per page and 1,000 pages.
8. Logout uses POST with the session cookie, X-CSRF-Token and an exact trusted Origin; a plain browser address-bar GET cannot log out. Shivendra's frontend must use credentials: include and the token returned by session lookup. Swagger UI may need its same-origin session and custom CSRF header to exercise this manually.

Authorization is checked again before PR reads. If repository ordering changed or access was revoked, the server refuses the request and asks for a repository-list refresh. There are no review jobs, AI calls or comments in this phase.

## 7. Run checks without credentials

```powershell
..\.tools-venv\Scripts\uv.exe run --locked pytest -q
..\.tools-venv\Scripts\uv.exe run --locked ruff check .
..\.tools-venv\Scripts\uv.exe run --locked ruff format --check .
..\.tools-venv\Scripts\uv.exe lock --check --offline
```

The Phase 2 tests inject synthetic settings, use Alembic-created test schemas and mock GitHub's HTTP responses. They never contact GitHub or connect to your real database. To run tests while an incomplete .env is being edited, keep live mode false until all settings are valid; module import intentionally refuses invalid configuration.

Background references: official [GitHub App user-token flow](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app), [installation APIs](https://docs.github.com/en/rest/apps/installations), [SQLAlchemy models](https://docs.sqlalchemy.org/en/20/orm/quickstart.html) and [Alembic migrations](https://alembic.sqlalchemy.org/en/latest/tutorial.html).
