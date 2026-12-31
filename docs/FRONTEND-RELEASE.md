# Frontend release runbook

This runbook covers the Phase 3–5 frontend preview. It does not declare the full product production-ready: backend review/publication, real OAuth/database acceptance and a verified free worker/inference hosting plan remain pending. No deployment is performed by these commands.

## Local development

From frontend/, install locked dependencies with `npm ci`, then run `npm run dev -- --host localhost`. On Windows PowerShell, use npm.cmd/npx.cmd if execution policy blocks their .ps1 shims; changing system execution policy is unnecessary. Open http://localhost:5173/#review-demo. Stop with Ctrl+C.

The review demo works without Python, Docker, PostgreSQL, GitHub credentials or an AI provider. Demo records are synthetic and saved only in sessionStorage. Reset this demo clears the selected scenario, not account data or other applications. If session storage is blocked/corrupt, the interface reports that explicitly. No real user source code or credentials are saved in this demo store.

The existing GitHub workspace still uses the Phase 2 session/installation/repository/PR APIs. Selecting a real PR shows its real metadata and an unavailable review message, with an explicit link to a separate synthetic demo. It never substitutes demo findings into that real PR.

## Validate before merging

```sh
cd frontend
npm ci
npm run verify
npx playwright install chromium
npx playwright test
```

verify performs lint, behavioral tests, TypeScript checking, production build and compressed-bundle/relative-asset checks. The project budget is 180 KiB gzip for all JavaScript chunks combined and 16 KiB gzip for CSS; these are regression budgets, not measured end-user load-time promises. Review screens are lazy-loaded where practical.

On this Windows machine, installed Edge can replace a browser download: set `$env:PLAYWRIGHT_CHANNEL = 'msedge'` before running `npx.cmd playwright test`. The runner starts a local production preview on localhost:4173 and shuts it down afterward. Use `npm run test:e2e` when you also need it to create a fresh build first. Browser tests use synthetic state/controlled HTTP responses, not real GitHub credentials. An installed browser is required.

Automated axe checks cover the demo and confirmation dialog; keyboard tests cover focus wrap, Escape, cancellation and focus restoration. Mobile tests check narrow-screen overflow and reduced motion. These checks do not replace a manual screen-reader/assistive-technology audit or a real GitHub end-to-end run.

## Public-only CI without storage charges

.github/workflows/frontend.yml runs the same checks on a standard Ubuntu runner only when this repository is public, with a 15-minute timeout, read-only permissions and obsolete runs canceled. Checkout/Node actions are pinned to verified official v6 commit IDs. No secrets, deployment permissions, artifact uploads or Actions caches are configured. Standard hosted runners for public repositories are free under the [current GitHub billing documentation](https://docs.github.com/en/billing/concepts/product-billing/github-actions); larger runners and storage have different rules. If the repository becomes private, this job skips rather than silently consuming paid usage.

CI success must be verified on the actual PR; local success alone is not a claim that hosted CI passed. The workflow does not publish a site or merge changes.

## Explicit offline static build

```sh
npm run build:offline
npm run check:bundle
npm run preview
```

The committed .env.offline sets only the public VITE_OFFLINE_ONLY=true flag. That mode opens the review demo by default, hides account navigation and replaces the backend connection probe with an offline notice. It makes no backend/GitHub calls. Keep live credentials out of all VITE_* variables: browser configuration is public. Local .env.local/process overrides must be checked before exporting a release.

Vite uses relative asset paths and hash navigation so the build can be served from a project subdirectory. Its dist/ directory is the deployable artifact. `vite preview` is a local verification server, not a production server, as explained in the [official Vite deployment guide](https://vite.dev/guide/static-deploy.html).

GitHub Pages is an eligible static-demo option for this public repository on GitHub Free, subject to its current terms/limits; it cannot host FastAPI or Celery. See [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages). Publishing still requires a separate explicit deployment instruction. No Pages settings, domain, plan or deployment has been changed. A static demo is not the real public review service.

Do not deploy the ordinary live-mode build pointing visitors at localhost. Before a real release, configure a verified HTTPS API, session-cookie policy, CORS/CSRF, provider quotas and hosting plan; the current backend is intentionally loopback-only. That work must be coordinated with the backend owner.

## Acceptance and rollback

Before release, record the exact commit and checks, verify demo/live labels, ensure every publication requires selection/confirmation, check stale head rejection and uncertain-outcome recovery, and review all remaining blockers in the combined delivery report. Recheck session expiry, permission errors and quotas against the real backend before enabling live review functionality.

To roll back a future static release, build the last approved commit in a clean checkout and redeploy its known-good artifact through the authorized deployment process. Do not reset a contributor's dirty working tree. No rollback command is executed by this runbook.
