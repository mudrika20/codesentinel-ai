# Phase 1 backend increment - local delivery

**Status:** backend foundation implemented and tested. Mudrika explicitly authorized its PR and Shivendra's review. Shared main commit cef4a6c, containing merged frontend PR #5, has been merged into backend/phase-1-foundation without conflicts. Both services run locally and browser connectivity is verified. Backend API data integration and the shared API agreement remain pending, so the full roadmap acceptance criteria are not yet complete.

## Delivered by Mudrika's Codex

- FastAPI application, validated local settings and typed response schemas.
- Always-available process health endpoint.
- Explicitly enabled synthetic repository/status/results endpoints; disabled by default.
- Exact local-origin CORS policy with no credentials or write operations enabled.
- Reproducible uv dependency resolution and local environments.
- Behavioral tests, lint/format commands, setup instructions and a learning walkthrough.

No frontend implementation files were edited by the backend session. Shivendra's merged Phase 1 dashboard was brought in from main. It probes FastAPI's /docs page and renders its own labelled repository/PR fixtures; it does not yet consume the backend repository/status/results APIs.

## Run and inspect locally

Follow backend/README.md for first installation. In a PowerShell terminal at the repository root, the installed environment can be started directly:

```powershell
cd backend
$env:CODESENTINEL_DEMO_ENABLED = "true"
..\.tools-venv\Scripts\uv.exe run --locked uvicorn codesentinel_api.main:app --host 127.0.0.1 --port 8000
```

Stop with Ctrl+C. The process override exists only in that terminal; remove it with `Remove-Item Env:CODESENTINEL_DEMO_ENABLED` before restarting default mode. No secrets, migrations, seeds or infrastructure containers are needed.

1. Open http://127.0.0.1:8000/api/v1/health. Expect status ok and mode demo.
2. Open http://127.0.0.1:8000/docs. Expand an operation, choose Try it out, supply pr_demo where needed and Execute. The HTML/docs route was checked over HTTP; interactive Swagger controls have not been manually checked. FastAPI's default docs assets require browser access to their CDN.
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
- git diff --check and the staged whitespace check passed for the backend delivery commit.
- After merging the frontend, all 26 backend tests and Ruff checks passed again. An initial sandbox rerun encountered pytest temporary-directory permissions; rerunning with the same filesystem access as installation passed without source changes.
- Frontend npm ci, both connection tests, lint, type checking and production build passed. npm reported no known vulnerabilities for that install. Local Node was 22.18.0; the frontend README recommends 22.20.
- A headless Edge browser loaded http://localhost:5173 and verified the real backend-docs connection, repository navigation, all four displayed synthetic review states, and the empty-repository view.
- The browser test simulated a refused docs request, verified the unavailable state, removed the simulated failure and verified recovery. It did not stop the backend process. At 390px width there was no horizontal overflow, and no JavaScript page errors were observed. Screenshots were saved in the ignored local tooling directory.
- Docker is unavailable in this environment. Compose/database/Redis readiness could not be validated and is not implied by health success. Phase 1 API execution does not depend on those services.

These checks establish a connected local preview, not completed backend-fed dashboard integration or production readiness. Manual assistive-technology and full API-data acceptance checks remain pending.

## Run the merged frontend alongside the backend

Keep the backend terminal running. In another PowerShell terminal at the repository root:

```powershell
cd frontend
npm ci
npm run dev -- --host localhost
```

Open http://localhost:5173. The local backend panel should say Backend docs reachable. Select example/atlas-ui to inspect four synthetic review states, or example/ledger-api for the empty state. Use Check connection to retry after a real backend stop/restart. Stop Vite with Ctrl+C. No frontend source changes or private environment values are required for this setup.

## Handoff to Shivendra

Use backend base URL http://127.0.0.1:8000. The allowed browser origin defaults to http://localhost:5173; if Vite prints a different origin, configure CODESENTINEL_FRONTEND_ORIGIN exactly and restart. CORS distinguishes localhost from 127.0.0.1. No cookies or authorization header are required by these local demo GET routes.

Review docs/API-CONTRACT.md, especially its local proposal section. Preserve demo labeling, match the current JSON models, and do not display the fixed completed review as asynchronous processing or AI analysis. Broad severity values, session behavior, pagination and a shared error envelope remain undecided.

The connected dashboard and simulated connection failure/recovery have now been verified in a browser. The next integration task for Shivendra is to review the API proposal and replace or supplement the independent fixtures with typed backend data calls, keeping demo labeling explicit. A real process stop/restart and complete endpoint-data demo still need joint acceptance.

## Real versus mocked

Real: HTTP server, settings validation, response model validation, CORS behavior, documented routes and automated tests. Mocked: repository, PR identifier, review, timestamp, commit SHA and finding. Absent: login, persistence, queue, worker, GitHub requests, AI calls, comment writes and public deployment. No paid services were enabled.

See docs/learning/PHASE-1-BACKEND.md for the step-by-step source/configuration walkthrough.
