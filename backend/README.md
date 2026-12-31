# Backend workspace

Owner: Mudrika (`mudrika20`). Phase 1 provides health and opt-in synthetic demo endpoints. Phase 2 adds database/migration, GitHub login/session and authorized browsing. Local Phases 3-5 add signed webhooks, durable review jobs, a Redis/Celery worker, mock/optional local model adapters, authorized history/results, explicit publication, quotas, readiness and retention. Real PostgreSQL/Redis/GitHub acceptance remains pending.

For the new increment, read [the simple walkthrough](../docs/learning/BACKEND-PHASES-3-4-5.md), [setup and recovery](../docs/BACKEND-REVIEW-SETUP.md) and [delivery report](../docs/phase-reports/backend-phases-3-4-5.md). New features are off by default. Celery needs Linux/WSL2 or the optional Linux containers. The live frontend review adapter is still pending; the existing browser review demo stays synthetic.

For Phase 2, follow [the setup guide](../docs/PHASE-2-SETUP.md), [delivery report](../docs/phase-reports/phase-2-backend.md) and [learning walkthrough](../docs/learning/PHASE-2-BACKEND.md). Demo and live modes cannot run together. Use `python -m codesentinel_api` for live mode: it disables access logs so OAuth callback query parameters are not logged.

## Install and start on Windows

Use Python 3.13 and uv. From the repository root, create isolated tooling once:

```powershell
python -m venv .tools-venv
.\.tools-venv\Scripts\python.exe -m pip install uv
```

Then install the locked backend dependencies and start the API:

```powershell
cd backend
..\.tools-venv\Scripts\uv.exe sync --locked
..\.tools-venv\Scripts\uv.exe run --locked uvicorn codesentinel_api.main:app --host 127.0.0.1 --port 8000
```

If uv is already installed, use `uv` instead of the longer executable path. No PowerShell activation script is needed. Package downloads require internet; the installed Phase 1 service makes no outbound calls.

Open http://localhost:8000/api/v1/health or http://localhost:8000/docs. Default health is `{"status":"ok","mode":"development"}`. The health check proves only that the API can serve requests, not database/queue readiness. Stop with Ctrl+C. Add `--reload` during development if desired.

## Enable the synthetic demo

From backend/, copy the safe template if backend/.env does not exist:

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Set `CODESENTINEL_DEMO_ENABLED=true` in backend/.env, then restart the server. Demo is false by default. Alternatively, set `$env:CODESENTINEL_DEMO_ENABLED = "true"` before starting; process environment overrides the file. Remove that override with `Remove-Item Env:CODESENTINEL_DEMO_ENABLED` when finished.

| URL | Expected result in demo mode |
| --- | --- |
| `/api/v1/health` | `{"status":"ok","mode":"demo"}` |
| `/api/v1/repositories` | One synthetic `repo_demo` / `example/demo` repository |
| `/api/v1/prs/pr_demo/status` | A fixed completed synthetic review |
| `/api/v1/prs/pr_demo/results` | One synthetic warning about `src/example.ts` line 12 |
| `/api/v1/prs/unknown/status` | 404; never substitutes a successful fake review |

Demo responses carry `X-CodeSentinel-Mode: demo` and `Cache-Control: no-store`. When disabled, demo routes return 404 and are absent from OpenAPI. This local proposal uses the existing shared response shapes; Shivendra's contract review and frontend integration remain pending. It does not simulate job progression or read a real repository.

## Settings and browser access

Settings are loaded from backend/.env regardless of the shell's working directory. The root .env is reserved for Compose infrastructure and is not read by this service.

| Variable | Default | Meaning |
| --- | --- | --- |
| `CODESENTINEL_ENVIRONMENT` | `development` | Only development and test are supported in this milestone |
| `CODESENTINEL_DEMO_ENABLED` | `false` | Explicitly enables synthetic read-only demo routes |
| `CODESENTINEL_FRONTEND_ORIGIN` | `http://localhost:5173` | Exact browser origin allowed by CORS |

The origin must be HTTP(S) on localhost or 127.0.0.1, without a path/trailing slash, query, credentials, fragment or invalid port. An unsupported environment, invalid boolean, invalid origin or unknown backend/.env key stops startup with a validation error. No configuration secrets are required. To permit Vite on 127.0.0.1 or a different port, set that exact origin and restart. No wildcard origins or cookie credentials are enabled. CORS controls browser readability; it is not authentication and does not block direct HTTP clients. This unauthenticated demo service is for loopback development only.

## Validate

From backend/:

```powershell
..\.tools-venv\Scripts\uv.exe lock --check
..\.tools-venv\Scripts\uv.exe run --locked ruff check .
..\.tools-venv\Scripts\uv.exe run --locked ruff format --check .
..\.tools-venv\Scripts\uv.exe run --locked pytest -q
```

See [the learning walkthrough](../docs/learning/PHASE-1-BACKEND.md) and [backend delivery report](../docs/phase-reports/phase-1-backend.md) for explanations and actual verification results. This backend delivery alone does not complete the integrated Phase 1 milestone.

## Infrastructure and readiness

Phase 1 runs without Docker, PostgreSQL or Redis. The default root Compose file supplies PostgreSQL/Redis only; the optional compose.app.yaml adds Linux application processes. With a configured pipeline, /api/v1/ready checks the migration revision, database and Redis. It does not verify GitHub, a running worker or a model. See the new setup guide before enabling it; no service or deployment has been provisioned by this local change.
