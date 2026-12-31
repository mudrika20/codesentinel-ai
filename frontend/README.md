# CodeSentinel frontend

Owner: Shivendra (`shivendrarajsingh`). The combined Phases 3–5 frontend preview adds review progress/history, finding selection and explicit simulated publication. It does not implement backend workers, live AI or GitHub comment writes.

## Current review preview

From frontend/, run `npm ci` and `npm run dev -- --host localhost`, then open http://localhost:5173/#review-demo. On Windows PowerShell, use npm.cmd/npx.cmd if .ps1 shims are blocked; changing system execution policy is unnecessary. Stop with Ctrl+C.

Choose Review scenario to inspect completed/queued/running/failed reviews, no findings, stale commits, partial publication, quotas, permissions, expired sessions, outages and safely rendered untrusted text. Reset this demo restarts that scenario. Synthetic history/publication receipts survive refresh in sessionStorage. No credentials or backend services are needed for this demo.

The existing #workspace route still uses Phase 2 live account/repository APIs. A selected real PR now explains that live review/publication is unavailable, with an explicit link to a separate synthetic demo. Real API errors never silently substitute sample findings.

## Current checks and release preparation

Run `npm run verify`, then install Chromium (`npx playwright install chromium`) and run `npx playwright test`. On this Windows machine, PLAYWRIGHT_CHANNEL=msedge uses installed Edge. `npm run test:e2e` also builds first. Tests run against a production preview at localhost:4173 using synthetic state/controlled HTTP responses, not real GitHub credentials.

Use `npm run build:offline`, `npm run check:bundle` and `npm run preview` for an explicit static demo: it opens the review workspace, hides live account navigation and makes no API calls. No hosting/deployment is performed.

Read the [release runbook](../docs/FRONTEND-RELEASE.md), [combined report](../docs/phase-reports/frontend-phases-3-4-5.md), [contract proposal](../docs/FRONTEND-REVIEW-CONTRACT.md), and [learning walkthrough](../docs/learning/FRONTEND-PHASES-3-4-5.md) for explanations, evidence and pending backend integration.

## Original Phase 1/2 setup reference

The code walkthrough line numbers in the original sections below describe those original deliveries; use the current learning walkthrough for the new/modified modules.

Shivendra owns this React and TypeScript workspace. Use Node 22.20 and npm. From frontend/ run:

```sh
npm ci
npm run dev
```

Open http://localhost:5173. Stop Vite with Ctrl+C. The strict port setting keeps the documented browser origin stable for CORS.

## Local demonstration

Open example/atlas-ui to see four synthetic review states. Open example/ledger-api to see the empty view. Use the navigation or browser Back to switch views. All repository and review rows are fixtures, including when the backend is reachable.

The local backend panel checks http://localhost:8000/docs on mount or when you select Check connection. It reports checking, reachable or unavailable. To use a different address, set the public VITE_API_BASE_URL in frontend/.env.local and restart Vite. Only enter a public base URL without credentials. The check requires FastAPI Swagger UI and CORS access for http://localhost:5173. A positive result confirms the docs page is reachable. Database, queue and review endpoint readiness require their own contract.

Once Mudrika supplies backend startup instructions, start both services and select Check connection. Stop the backend and recheck for the error. Restart it and recheck for recovery. Replace the temporary docs probe with the accepted health contract and connect repository/review data after the endpoint schemas are confirmed.

## Validation

Run npm test, npm run lint, npm run typecheck and npm run build. The connection tests exercise failure, invalid content, recovery, cancellation signal forwarding and credential omission. Browser smoke checks covered repository selection destinations, review states, the empty view and the unavailable indicator at desktop and phone widths. Integration with Mudrika's server and manual assistive-technology checks remain pending.

## Code walkthrough

- index.html lines 1–7 define HTML, language, encoding, viewport and title. Lines 8–12 supply the React mount point and module entry.
- package.json lines 2–5 identify a private ES module package. Lines 6–12 define the development server, lint, compiler, production build and tests. Lines 13–16 declare React and its DOM renderer. Lines 17–24 add type declarations, lint, TypeScript and Vite. package-lock.json records the resolved dependency tree, integrity values and dependency constraints used by npm ci.
- tsconfig.json lines 2–9 configure ES2022, ES modules, bundler resolution, JSX, strict checking and compiler-only validation. Line 10 limits checking to src. eslint.config.js lines 1–3 load and export recommended TypeScript rules. src/env.d.ts line 1 enables Vite environment types.
- src/connection.ts lines 1–6 name the UI states, construct the docs URL and validate its scheme. Lines 7–13 issue a cancellable GET without browser credentials or cached results. Lines 14–19 check the HTTP status, response type and Swagger marker without injecting the response into the page.
- src/fixtures.ts lines 1–8 define the allowed review labels and fields. Lines 10–19 link synthetic PRs to synthetic repositories through their IDs.
- src/main.tsx lines 1–10 import rendering, connection and fixture code and map machine states to readable labels. Lines 12–25 track the connection attempt, impose a five-second timeout and cancel work on cleanup. Lines 26–39 announce the result and allow a manual retry. Lines 41–51 synchronize navigation with the URL hash and filter the fixture list. Lines 52–63 supply a keyboard skip target, persistent header, navigation and connection panel. Lines 64–82 label the demo and render repository links, PR rows or an empty state. The final lines verify the DOM mount point and render the workspace. React renders repository and PR strings as text.
- src/styles.css lines 1–6 establish the palette, sizing, header and two-column layout. Lines 7–14 style navigation, connection details and controls. Lines 15–21 set typography and list layout. Lines 22–25 color the text-labeled review states. Lines 26–28 expose the skip link and focus outline. The media query stacks the layout on narrow screens.
- tests/connection.test.mjs lines 1–3 load the test runner, assertions and probe. The first test supplies three HTTP responses and checks URL, signal and credential handling through failure and recovery. The second simulates a refused network request and verifies the error propagates.

## Phase 2 GitHub workspace

Open the default page or #repositories (the backend OAuth callback destination) for live access. Use Open offline demo to exercise synthetic account scenarios independently. Live requests never fall back to fixtures. Configure the backend following ../docs/PHASE-2-SETUP.md, including the PostgreSQL migration and GitHub App callback settings. For live acceptance use the same hostname for browser and API, the registered backend callback URL, and the exact configured frontend origin. The default frontend uses localhost:5173 and the API uses localhost:8000. VITE_API_BASE_URL is public.

A missing session shows the backend sign-in link. After authentication, select an installation, repository and open PR. Follow the cursor buttons for additional pages. Refresh restores the session through the backend cookie. Logout posts the server-issued CSRF token from memory. Expiry clears previously displayed records. Only the offline demo stores a synthetic sign-in marker in sessionStorage. Permission and rate-limit failures stay visible until a user retries or navigates away.

### Phase 2 implementation walkthrough

- src/live.ts lines 1–12 define runtime validators for session and paged responses and derive TypeScript session and PR types. Lines 14–32 build scoped URLs, include cookies, forward cancellation and send the CSRF header only for logout. The remaining methods implement each documented route and validate its response before data reaches React. package.json and the lockfile include Zod for this purpose.
- src/LiveWorkspace.tsx lines 1–19 declare the drill-down state, page rows and user-facing HTTP errors. Lines 21–68 restore the session and load one scoped page at a time, ignoring superseded requests. The expiry effect clears account state; navigation resets selection and pagination as appropriate. Logout prevents duplicate submissions and distinguishes confirmed sign-out from request failure. The rendered controls cover account state, installation guidance, authorized browsing, empty lists, pagination and PR details.
- src/access.ts defines the offline operations and synthetic scenarios. src/Workspace.tsx renders their session and browse states; the mode selector explicitly mounts either the offline view or the live account view. src/main.tsx maps the default and backend callback locations to the GitHub workspace and labels the separate fixture navigation.
- tests/access.test.mjs checks synthetic session persistence, expiry, sign-out, scope denial and empty lists. tests/live.test.mjs checks encoded cursors and IDs, cookie inclusion, cancellation signals, CSRF logout, HTTP failures and malformed payload rejection.

The browser contract check used controlled HTTP responses for session restoration, selection, denial, rate limits, expiry and logout. Real GitHub OAuth and installation acceptance requires the operator-configured live backend and a dedicated test repository.
