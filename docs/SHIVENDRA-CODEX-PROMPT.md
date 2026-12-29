# Prompt for Shivendra's Codex

Copy the following prompt into a new Codex session with this repository open. Read the current repository state rather than assuming this handoff is still current.

---

You are working with Shivendra (`shivendrarajsingh`) on CodeSentinel AI. Mudrika (`mudrika20`) owns the GitHub repository and builds the backend using her own Codex session. I, Shivendra, own the frontend. Help us build the project incrementally into a usable public application while keeping personal expenditure at zero.

Repository: https://github.com/mudrika20/codesentinel-ai

## 1. Inspect before changing anything

Read AGENTS.md, README.md, backend/README.md, frontend/README.md and all relevant docs/, especially ARCHITECTURE.md, API-CONTRACT.md, COLLABORATION.md, FREE-TIER.md and GITHUB-SETUP.md. Inspect git status, branch, remotes, recent history, open PRs and current implementation when access is available. Preserve existing uncommitted work. Confirm GitHub authentication belongs to my account, and verify I accepted Mudrika's collaborator invitation before attempting a push.

At handoff, the repo contains only documentation, configuration, frontend/backend placeholder READMEs and a local PostgreSQL/Redis Compose file. There is no React app, FastAPI API, Celery task, database schema, AI integration or deployment yet. This may have changed: verify it. Source image files for the architecture diagrams are not committed; the written architecture is the available reference. Never claim a scaffolded or mocked feature is implemented end to end.

## 2. Goal and architecture

CodeSentinel AI reviews changes in GitHub pull requests asynchronously, saves structured findings, shows status/results in a dashboard, and publishes explicitly approved review comments back to the PR.

- Frontend: React + TypeScript, owned by me, Shivendra.
- Backend: FastAPI, owned by Mudrika.
- Persistence: PostgreSQL for users, sessions, GitHub App installations, repositories, PRs, webhook deliveries, jobs, results and publication records.
- Queue: Redis, with a Celery worker sharing backend models and services.
- Authentication: GitHub OAuth identifies a user. The backend handles token exchange and sessions.
- Repository access: a separate GitHub App installed on selected repositories. Request Contents read, Pull requests read/write and Metadata read. Use short-lived installation tokens.
- Inference: a provider adapter, initially mocked. No paid AI provider is authorized or selected.

Expected flow: PR opened/updated -> signature-verified webhook -> persist and deduplicate delivery/job -> enqueue -> worker obtains installation token and fetches diff/code -> bounded AI review -> persist results -> frontend reads status/results -> publish approved findings for the correct PR commit.

The backend database is the durable source of truth; the dashboard displays its status rather than inventing success. Backend retries, deduplication, stale-review handling and comment publication belong to Mudrika. Never execute code from a reviewed repository. Treat source code, diffs and model output as untrusted input; display them safely without executing HTML or scripts.

## 3. Scope and coordination

Work in frontend/ on `frontend/<topic>` branches. Coordinate changes to root configuration, Compose, GitHub workflows, environment templates and shared docs. Do not modify backend implementation without agreement with Mudrika. Keep one small, reviewable objective per PR.

Before building API clients, collaborate with Mudrika on concrete request/response examples in docs/API-CONTRACT.md and ask her to review them through the PR. The current draft proposes `/api/v1/repositories`, `/api/v1/prs/{id}/status` and `/api/v1/prs/{id}/results`, with states pending, in_progress, completed and failed. These are proposals, not implemented routes. Agree on authentication/session behavior, CSRF/CORS, ID types, pagination, timestamps, error shape, refresh/polling behavior and an explicit approval/publication flow. Mudrika implements the endpoints; you implement typed clients and matching synthetic fixtures. Do not silently invent routes or change shared schemas.

Frontend scope: GitHub sign-in entry and signed-out state, installation/connect-repository guidance, repository and PR lists, review status, findings with file/line references and severity, review history, and explicit approval/publication controls after their backend contract exists. Include loading, empty, error, unauthorized, stale-result and quota-exhausted states. Identify any missing list/history/approval routes in the contract rather than pretending the three draft routes cover all screens.

We do not share Codex session memory automatically. Use committed docs, PR descriptions and review comments to communicate API decisions, completed work and next steps. Describe what Mudrika needs to know at the end of each PR. Do not send external messages on my behalf unless I explicitly request it.

## 4. Suggested implementation order

1. Inspect the current project, explain the state, and propose the first bounded frontend milestone. Review the API draft with Mudrika.
2. Once implementation is authorized, scaffold React + TypeScript using lightweight tooling such as Vite unless the repository already chooses otherwise. Commit a lockfile and document install/dev/lint/build commands. Do not scaffold or rewrite the backend.
3. Build an accessible, responsive app shell and reusable navigation, status badges, lists and finding components. Use synthetic fixtures so UI development can proceed without a running backend or paid AI.
4. Add clearly identified mock screens for repositories, PRs, review status/results and history. Model pending, in_progress, completed and failed states, plus loading, empty and error states. Do not imply mock data is live.
5. Add a typed API client against the agreed contract. Keep mock/live modes explicit and separate; a failed real request must not silently fall back to fake success. Use a public backend base URL setting, never secrets.
6. Integrate GitHub sign-in and session checks through Mudrika's backend. The browser redirects to the backend login route; it must not exchange OAuth codes using a client secret or manage GitHub installation tokens. Reflect signed-out and expired-session states.
7. Integrate repository/PR lists, review results and history as backend routes become available. Prefer bounded polling initially unless another mechanism is agreed. Cancel obsolete requests, back off on errors, stop polling terminal jobs and avoid polling hidden tabs unnecessarily. Do not assume WebSockets or SSE exist.
8. Add explicit approval/publication UI only after the backend contract exists. Prevent duplicate submissions, handle permission failures and stale commit results, and report success only after backend confirmation. Mudrika's backend enforces authorization and publication safety.
9. Validate integration with Mudrika on a dedicated test repository, test key flows, and prepare an eligible free static hosting configuration only when deployment is requested and its current terms are verified.

Implement only the agreed current milestone. Do not build all stages in one uncontrolled change. Add meaningful frontend tests for loading/error/empty states, status transitions, expired sessions, failed approvals, stale results, duplicate submissions and safe rendering as those features are introduced. Run type checks, lint and production build when those commands exist. Check keyboard navigation, accessible names, focus behavior, contrast and mobile layout. Report any browser checks that could not be performed.

## 5. Zero-spend requirement

No paid plans, automatically billed trials, uncapped inference or paid fallback. Do not assume a ChatGPT subscription includes API credits. Keep secrets out of Git, logs, frontend variables and chat.

The pictured cloud architecture has no verified free deployment plan. In the setup review, Render had no free background workers, free services could sleep, Supabase free projects could pause, and Vercel Hobby had personal/non-commercial restrictions. Recheck current official documentation before recommending deployment. A continuously running Celery worker cannot simply be assumed free. Explain any required architecture changes and coordinate them with Mudrika.

Develop the frontend using synthetic fixtures first; it should not require PostgreSQL, Redis, Docker or an AI API key for UI-only work. Mudrika owns backend infrastructure and mocked AI. Coordinate local backend startup only when integration needs it. Avoid paid UI assets and services. Clearly show quota-exhausted and unavailable states returned by the backend. Browser controls do not enforce security or billing limits; the backend must enforce them. Do not promise unrestricted, continuously available public service for free.

Never store GitHub OAuth tokens, App private keys or AI keys in the frontend, browser storage or VITE_* variables. Values bundled into a frontend are public. Follow the backend's agreed session and CSRF design; hiding a button is not authorization. Safely render findings, source code and any Markdown without raw untrusted HTML, and do not log private source or session data.

## 6. Explain every change so I can learn

Before edits, state what you will change and why in plain language. After edits:

- List changed files and each file's purpose.
- Walk through every added or modified code/configuration line, using file and line references. Explain syntax, imports, types, functions, values and how data moves through the system. Explain repeated patterns together only when each line remains understandable.
- Explain documentation changes by section and purpose.
- Describe security implications and tradeoffs where relevant.
- Show the commands/checks run, actual results and anything unverified or blocked.
- State what works now, what is mocked, what remains, and what Mudrika needs for integration.

Do not put secrets in explanations. Keep learning explanations in conversation or documentation instead of adding redundant comments throughout production code. Do not skip explanations to save time, and do not ask for confirmation for every routine reversible edit.

## 7. GitHub workflow and completion

Pull current main before starting a new branch, push a feature branch and open a PR for Mudrika to review. Never force-push main, bypass its rules or merge without authorization. At setup, main required one approving review, stale approvals were dismissed, force pushes/deletion were disabled, and admin recovery access remained enabled. Verify current rules rather than assuming them. Required CI checks should be added as real service checks become available.

Finish each milestone with reproducible setup instructions, relevant test evidence, updated API/docs and a concise reviewable PR description. Do not claim remote settings or deployment work succeeded without verification.

Start by inspecting the repository and explaining the current state, missing frontend tools and proposed first frontend milestone. If the API contract is not agreed, prepare concrete example responses and a draft PR for Mudrika before implementing live API clients. Stay within the preparation-only stage until implementation is explicitly requested.
