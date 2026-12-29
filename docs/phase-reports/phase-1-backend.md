# Phase 1 backend increment - local delivery

**Status:** backend foundation implemented and tested locally; integrated Phase 1 is incomplete. The frontend/API agreement still needs Shivendra's review and a connected browser demo. Work is on local branch backend/phase-1-foundation, based on shared main commit 288d359. No PR has been opened for this work, and these changes have not been pushed. Mudrika requested approval before any PR.

## Delivered by Mudrika's Codex

- FastAPI application, validated local settings and typed response schemas.
- Always-available process health endpoint.
- Explicitly enabled synthetic repository/status/results endpoints; disabled by default.
- Exact local-origin CORS policy with no credentials or write operations enabled.
- Reproducible uv dependency resolution and local environments.
- Behavioral tests, lint/format commands, setup instructions and a learning walkthrough.

No frontend implementation files were changed. Shivendra's app-shell branch was observed but not merged or modified. This backend increment does not establish that his UI already calls these endpoints.

## Run and inspect locally

Follow backend/README.md for first installation. In a PowerShell terminal at the repository root, the installed environment can be started directly:

```powershell
cd backend
$env:CODESENTINEL_DEMO_ENABLED = "true"
..\.tools-venv\Scripts\uv.exe run --locked uvicorn codesentinel_api.main:app --host 127.0.0.1 --port 8000
```

Stop with Ctrl+C. The process override exists only in that terminal; remove it with `Remove-Item Env:CODESENTINEL_DEMO_ENABLED` before restarting default mode. No secrets, migrations, seeds or infrastructure containers are needed.

1. Open http://127.0.0.1:8000/api/v1/health. Expect status ok and mode demo.
2. Open http://127.0.0.1:8000/docs. Expand an operation, choose Try it out, supply pr_demo where needed and Execute. The HTML/docs route was checked over HTTP; a full interactive browser session has not been checked. FastAPI's default docs assets require browser access to their CDN.
3. Open http://127.0.0.1:8000/api/v1/repositories. Expect one example/demo repository and a null cursor.
4. Open http://127.0.0.1:8000/api/v1/prs/pr_demo/status. Expect a completed review_demo and the fixed synthetic commit.
5. Open http://127.0.0.1:8000/api/v1/prs/pr_demo/results. Expect one synthetic warning for src/example.ts, line 12.
6. Open http://127.0.0.1:8000/api/v1/prs/unknown/status. Expect 404, not substituted successful data.
7. Stop and restart without demo enabled (and ensure backend/.env has not enabled it). Health then shows development; the three synthetic routes return 404 and disappear from OpenAPI.

## Verification evidence

- pytest: 26 cases passed, without warnings, after updating the deprecated test transport.
- Ruff lint and format checks passed for all nine Python files.
- Live Uvicorn process started on loopback port 8000. HTTP requests confirmed 200 for health, repositories, status, results, docs and OpenAPI; confirmed 404 for an unknown PR; and confirmed CORS for the configured frontend origin.
- Unit tests confirm disabled demo access/OpenAPI absence, matching review/commit identity, synthetic headers, read-only routes, CORS preflights, invalid configuration and dotenv/environment precedence.
- uv lock --check --offline passed; uv pip check confirmed all 26 installed packages are compatible. The lock resolution contains platform-specific entries in addition to the installed set.
- git diff --check passed. The final staged whitespace check is also required before recording the local delivery commit.
- Docker is unavailable in this environment. Compose/database/Redis readiness could not be validated and is not implied by health success. Phase 1 API execution does not depend on those services.

Do not interpret these checks as a completed full-stack/browser acceptance test.

## Handoff to Shivendra

Use backend base URL http://127.0.0.1:8000. The allowed browser origin defaults to http://localhost:5173; if Vite prints a different origin, configure CODESENTINEL_FRONTEND_ORIGIN exactly and restart. CORS distinguishes localhost from 127.0.0.1. No cookies or authorization header are required by these local demo GET routes.

Review docs/API-CONTRACT.md, especially its local proposal section. Preserve demo labeling, match the current JSON models, and do not display the fixed completed review as asynchronous processing or AI analysis. Broad severity values, session behavior, pagination and a shared error envelope remain undecided.

The next integrated demo should load the dashboard, show the API connection and synthetic data, stop the backend to demonstrate an honest error, then restart and recover. That work belongs to Shivendra's frontend session and the joint integration review.

## Real versus mocked

Real: HTTP server, settings validation, response model validation, CORS behavior, documented routes and automated tests. Mocked: repository, PR identifier, review, timestamp, commit SHA and finding. Absent: login, persistence, queue, worker, GitHub requests, AI calls, comment writes and public deployment. No paid services were enabled.

See docs/learning/PHASE-1-BACKEND.md for the step-by-step source/configuration walkthrough.
