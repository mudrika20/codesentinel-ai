# Phase 1 frontend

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
