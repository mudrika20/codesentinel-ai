# Frontend review source map

Snapshot of the combined frontend delivery. Read FRONTEND-PHASES-3-4-5.md for field meanings, request boundaries and security rationale. Ranges cover complete statements/JSX blocks including repeated arguments and closing punctuation; nested ranges intentionally overlap. Imports bring named definitions into scope. Type declarations describe contracts rather than executing requests.

## frontend/src/main.tsx

[Open source](../../frontend/src/main.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { lazy, Suspense, useEffect, useState } from 'react';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import { createRoot } from 'react-dom/client';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { probeBackend, type Connection } from './connection';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 4 | `import { pulls, repositories, type ReviewState } from './fixtures';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 5 | `import './styles.css';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 6 | `import { Workspace } from './Workspace';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 7 | `import { RecoverableView } from './RecoverableView';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 9 | `const ReviewStudio = lazy(() => import('./reviews/ReviewStudio').then(module => ({ default: module.ReviewStudio })));` | Declare ReviewStudio. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 11 | `const base = import.meta.env.VITE_API_BASE_URL &#124;&#124; 'http://localhost:8000';` | Declare base. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 12 | `const offlineOnly = import.meta.env.VITE_OFFLINE_ONLY === 'true';` | Declare offlineOnly. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 13-15 | `const labels: Record<ReviewState, string> = {` | Declare labels. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 17-43 | `function BackendConnection() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 18 | `const [state, setState] = useState<Connection>('checking');` | Declare [state, setState]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 19 | `const [attempt, setAttempt] = useState(0);` | Declare [attempt, setAttempt]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 20-29 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 21 | `let active = true;` | Declare active. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 22 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 23 | `const timeout = window.setTimeout(() => controller.abort(), 5000);` | Declare timeout. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 24-27 | `probeBackend(base, controller.signal)` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 25 | `if (active) setState('reachable');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 25 | `setState('reachable');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 26 | `if (active) setState('unavailable');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 26 | `setState('unavailable');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 28 | `return () => { active = false; window.clearTimeout(timeout); controller.abort(); };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 28 | `active = false;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 28 | `window.clearTimeout(timeout);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 28 | `controller.abort();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 30-33 | `const description = {` | Declare description. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 34-42 | `return <aside aria-label="Backend connection">` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 39 | `setState('checking');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 40 | `setAttempt(value => value + 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 45-89 | `function App() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 46 | `const [page, setPage] = useState(() => location.hash.slice(1));` | Declare [page, setPage]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 47-51 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 48 | `const navigate = () => setPage(location.hash.slice(1));` | Declare navigate. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 49 | `window.addEventListener('hashchange', navigate);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 50 | `return () => window.removeEventListener('hashchange', navigate);` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 52 | `const live = !offlineOnly && (!page &#124;&#124; ['repositories','workspace'].includes(page));` | Declare live. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 53 | `const reviews = page === 'review-demo' &#124;&#124; (offlineOnly && (!page &#124;&#124; ['repositories', 'workspace'].includes(page)));` | Declare reviews. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 54 | `const showPulls = page === 'pulls' &#124;&#124; page.startsWith('pulls/');` | Declare showPulls. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 55 | `const selected = repositories.find(repo => page === 'pulls/' + repo.id);` | Declare selected. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 56 | `const visible = selected ? pulls.filter(pr => pr.repository === selected.id) : pulls;` | Declare visible. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 57-88 | `return <>` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 59 | `event.preventDefault();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 59 | `document.getElementById('content')?.focus();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 91 | `const root = document.getElementById('root');` | Declare root. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 92 | `if (!root) throw new Error('Missing application root');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 92 | `throw new Error('Missing application root');` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 93 | `createRoot(root).render(<App />);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/src/Workspace.tsx

[Open source](../../frontend/src/Workspace.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { LiveWorkspace } from './LiveWorkspace';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import { lazy, Suspense, useEffect, useMemo, useState } from 'react';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { AccessError, offlineAccess, type Scenario, type WorkspaceAccess } from './access';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 4 | `import type { DemoPullRequest, DemoRepository } from './fixtures';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 5 | `import { demoReviews } from './reviews/demo';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 7 | `const ReviewPanel = lazy(() => import('./reviews/ReviewPanel').then(module => ({ default: module.ReviewPanel })));` | Declare ReviewPanel. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 9-17 | `function DemoPullReview({ pull, repository }: { pull: DemoPullRequest; repository: DemoRepository }) {` | Create a stable synthetic source/context only for a selected synthetic Phase 2 PR. |
| 10-11 | `const context = useMemo(() => ({ id: &#96;${repository.id}-pr-${pull.number}&#96;, repository: repository.name,` | Declare context. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 12-15 | `const source = useMemo(() => demoReviews(context, 'normal', { storage: {` | Declare source. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 16 | `return <Suspense fallback={<p role="status">Loading review…</p>}><ReviewPanel pull={context} source={source} /></Suspense>;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 19-22 | `type View =` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 24-78 | `function Browser({ access }: { access: WorkspaceAccess }) {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 25 | `const [view, setView] = useState<View>({ kind: 'loading' });` | Declare [view, setView]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 26 | `const [repository, setRepository] = useState<DemoRepository &#124; null>(null);` | Declare [repository, setRepository]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 27 | `const [selected, setSelected] = useState<DemoPullRequest &#124; null>(null);` | Declare [selected, setSelected]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 28 | `const [revision, refresh] = useState(0);` | Declare [revision, refresh]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 29-40 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 30 | `let current = true;` | Declare current. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 31-35 | `async function load(): Promise<View> {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 32 | `if (!await access.session()) return { kind: 'signed-out' };` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 32 | `return { kind: 'signed-out' };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 33-34 | `return repository ? { kind: 'pulls', items: await access.pullRequests(repository.id) }` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 36-38 | `load().then(next => { if (current) setView(next); }).catch(error => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 36 | `if (current) setView(next);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 36 | `setView(next);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 37 | `if (current) setView({ kind: error instanceof AccessError ? error.kind : 'error' });` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 37 | `setView({ kind: error instanceof AccessError ? error.kind : 'error' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 39 | `return () => { current = false; };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 39 | `current = false;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 42-50 | `async function account(action: 'signIn' &#124; 'signOut') {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 43 | `setView({ kind: 'loading' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 44 | `setSelected(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 45-49 | `try {` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 46 | `await access[action]();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 47 | `setRepository(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 48 | `refresh(value => value + 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 49 | `setView({ kind: 'error' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 51 | `if (view.kind === 'loading') return <p role="status">Loading workspace…</p>;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 51 | `return <p role="status">Loading workspace…</p>;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 52-55 | `if (view.kind === 'signed-out' &#124;&#124; view.kind === 'expired') return <section>` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 52-55 | `return <section>` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 56-77 | `return <section>` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 60 | `setView({kind:'loading'});` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 60 | `setRepository(item);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `setSelected(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `setView({kind:'loading'});` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `setRepository(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 75 | `setView({kind:'loading'});` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 75 | `refresh(value => value + 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 80-83 | `const scenarios: Record<Scenario, string> = {` | Declare scenarios. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 84 | `const demos = Object.fromEntries(Object.keys(scenarios).map(key => [key, offlineAccess(key as Scenario)]));` | Declare demos. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 86-101 | `export function Workspace() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 87 | `const [demo, setDemo] = useState(false);` | Declare [demo, setDemo]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 88 | `const [scenario, setScenario] = useState<Scenario>('normal');` | Declare [scenario, setScenario]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 89-100 | `return <><h1>GitHub workspace</h1>` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |

## frontend/src/LiveWorkspace.tsx

[Open source](../../frontend/src/LiveWorkspace.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { useEffect, useRef, useState } from 'react';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import { HttpError, liveClient, type Pull, type Session } from './live';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { LiveReviews } from './reviews/LiveReviews';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 5 | `const api = liveClient(import.meta.env.VITE_API_BASE_URL &#124;&#124; 'http://localhost:8000');` | Declare api. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 6 | `type Context = { id: string; name: string };` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 7 | `type Row = Context & { pull?: Pull };` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 8 | `type Page = { rows: Row[]; next: string &#124; null };` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 9 | `type Location = { installation?: Context; repository?: Context; history: (string &#124; null)[] };` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 10 | `const start: Location = { history: [null] };` | Declare start. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 12-19 | `function explain(error: unknown) {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 13-17 | `if (error instanceof HttpError) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 14 | `if (error.status === 403) return 'Access denied. Check your GitHub permissions and installation selection.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 14 | `return 'Access denied. Check your GitHub permissions and installation selection.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 15 | `if (error.status === 429) return 'GitHub request limit reached. Retry after ' + (error.retryAfter ? error.retryAfter + ' seconds.' : 'the limit resets.');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 15 | `return 'GitHub request limit reached. Retry after ' + (error.retryAfter ? error.retryAfter + ' seconds.' : 'the limit resets.');` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 16 | `if (error.status === 404) return 'Live GitHub access is unavailable. Check the backend live-mode configuration.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 16 | `return 'Live GitHub access is unavailable. Check the backend live-mode configuration.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 18 | `return 'Could not load the live workspace. Check the connection and retry.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 21-123 | `export function LiveWorkspace() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 22 | `const [session, setSession] = useState<Session &#124; null>(null);` | Declare [session, setSession]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 23 | `const [location, setLocation] = useState(start);` | Declare [location, setLocation]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 24 | `const [page, setPage] = useState<Page &#124; null>(null);` | Declare [page, setPage]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 25 | `const [selection, select] = useState<Pull &#124; null>(null);` | Declare [selection, select]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 26 | `const [notice, setNotice] = useState('');` | Declare [notice, setNotice]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 27 | `const [signedOut, setSignedOut] = useState(false);` | Declare [signedOut, setSignedOut]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 28 | `const [version, reload] = useState(0);` | Declare [version, reload]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 29 | `const [loggingOut, setLoggingOut] = useState(false);` | Declare [loggingOut, setLoggingOut]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 30 | `const wasSignedIn = useRef(false);` | Declare wasSignedIn. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 31 | `const mutation = useRef<AbortController &#124; null>(null);` | Declare mutation. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 33-36 | `function clearAccount(message: string) {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 34 | `setSession(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 34 | `setLocation(start);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 34 | `setPage(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 34 | `select(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 35 | `setSignedOut(true);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 35 | `setNotice(message);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 35 | `wasSignedIn.current = false;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 37 | `useEffect(() => () => mutation.current?.abort(), []);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 38-66 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 39 | `if (signedOut &#124;&#124; loggingOut) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 39 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 40 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 41 | `const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(12000)]);` | Declare signal. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 42-59 | `async function load() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 43 | `const current = await api.session(signal);` | Declare current. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 44 | `if (signal.aborted) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 44 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 45 | `setSession(current);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 45 | `wasSignedIn.current = true;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 46 | `const cursor = location.history.at(-1) ?? null;` | Declare cursor. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 47 | `let result: Page;` | Declare result. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 48-57 | `if (location.repository) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 49 | `const data = await api.pulls(location.repository.id, cursor, signal);` | Declare data. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 50 | `result = { rows: data.items.map(pull => ({id:pull.id,name:'#' + pull.number + ' · ' + pull.title,pull})), next:data.next_cursor };` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 51-57 | `if (location.installation) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 52 | `const data = await api.repositories(location.installation.id, cursor, signal);` | Declare data. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 53 | `result = { rows:data.items.map(item => ({id:item.id,name:item.full_name})), next:data.next_cursor };` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 55 | `const data = await api.installations(cursor, signal);` | Declare data. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 56 | `result = { rows:data.items.map(item => ({id:item.id,name:item.account_login})), next:data.next_cursor };` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 58 | `if (!signal.aborted) setPage(result);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 58 | `setPage(result);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 60-64 | `load().catch(error => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 61 | `if (controller.signal.aborted) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 61 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 62-63 | `if (error instanceof HttpError && error.status === 401) clearAccount(wasSignedIn.current ? 'Your session expired.' : 'Signed out.');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 62 | `clearAccount(wasSignedIn.current ? 'Your session expired.' : 'Signed out.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `setPage(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `select(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `setNotice(explain(error));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 65 | `return () => controller.abort();` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 68-76 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 69 | `if (!session) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 69 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 70 | `const expiry = Date.parse(session.expires_at);` | Declare expiry. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 71 | `const check = () => { if (Date.now() >= expiry) clearAccount('Your session expired.'); };` | Declare check. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 71 | `if (Date.now() >= expiry) clearAccount('Your session expired.');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 71 | `clearAccount('Your session expired.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 72 | `const timer = window.setInterval(check, 1000);` | Declare timer. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 73 | `window.addEventListener('focus',check);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 74 | `check();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 75 | `return () => { window.clearInterval(timer); window.removeEventListener('focus',check); };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 75 | `window.clearInterval(timer);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 75 | `window.removeEventListener('focus',check);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 78-80 | `function navigate(next: Location) {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 79 | `setPage(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 79 | `select(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 79 | `setNotice('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 79 | `setLocation(next);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 79 | `reload(v => v + 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 81-97 | `async function logout() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 82 | `if (!session &#124;&#124; mutation.current) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 82 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 83 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 84 | `mutation.current = controller;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 84 | `setLoggingOut(true);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 84 | `setPage(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 84 | `select(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 84 | `setNotice('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 85-96 | `try {` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 86 | `await api.logout(session.csrf_token, AbortSignal.any([controller.signal, AbortSignal.timeout(12000)]));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 87 | `if (!controller.signal.aborted) clearAccount('Signed out.');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 87 | `clearAccount('Signed out.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 89-92 | `if (!controller.signal.aborted) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 90-91 | `if (error instanceof HttpError && error.status === 401) clearAccount('Your session expired.');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 90 | `clearAccount('Your session expired.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 91 | `setNotice('Sign-out could not be confirmed. Retry sign-out.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 94 | `mutation.current = null;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 95 | `if (!controller.signal.aborted) setLoggingOut(false);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 95 | `setLoggingOut(false);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 98 | `if (signedOut) return <section><p role="status">{notice}</p><a href={api.login}>Sign in with GitHub</a></section>;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 98 | `return <section><p role="status">{notice}</p><a href={api.login}>Sign in with GitHub</a></section>;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 99-122 | `return <section aria-label="Live GitHub account">` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 112-114 | `if (row.pull) select(row.pull);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 112 | `select(row.pull);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 113-114 | `if (location.installation) navigate({installation:location.installation,repository:row,history:[null]});` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 113 | `navigate({installation:location.installation,repository:row,history:[null]});` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 114 | `navigate({installation:row,history:[null]});` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/src/RecoverableView.tsx

[Open source](../../frontend/src/RecoverableView.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { Component, type ReactNode } from 'react';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3-12 | `export class RecoverableView extends Component<{ children: ReactNode }, { failed: boolean }> {` | Render an honest recoverable view error without logging private props or inventing publication success. |
| 4 | `state = { failed: false };` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 5 | `static getDerivedStateFromError() { return { failed: true }; }` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 5 | `return { failed: true };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 6-11 | `render() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 7-9 | `if (this.state.failed) return <section role="alert"><h2>This view could not be displayed.</h2>` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 7-9 | `return <section role="alert"><h2>This view could not be displayed.</h2>` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 10 | `return this.props.children;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |

## frontend/src/reviews/Confirmation.tsx

[Open source](../../frontend/src/reviews/Confirmation.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { useEffect, useRef } from 'react';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import type { Finding, PullContext } from './types';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 4-7 | `interface Props {` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 8-43 | `export function Confirmation({ pull, sha, findings, demo, mock, busy, confirm, cancel }: Props) {` | Render an accessible native dialog, focus management and explicit confirmation/cancel controls. |
| 9 | `const dialog = useRef<HTMLDialogElement>(null);` | Declare dialog. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 10-14 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 11 | `const element = dialog.current;` | Declare element. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 12 | `element?.showModal();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 13 | `return () => { element?.close(); };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 13 | `element?.close();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 15-42 | `return <dialog ref={dialog} aria-labelledby="publication-title" aria-describedby="publication-description"` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 16 | `event.preventDefault();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 16 | `if (!busy) cancel();` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 16 | `cancel();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 18 | `if (event.key !== 'Tab') return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 18 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 19 | `const buttons = Array.from(dialog.current?.querySelectorAll<HTMLButtonElement>('button:not(:disabled)') ?? []);` | Declare buttons. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 20 | `if (!buttons.length) { event.preventDefault(); return; }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 20 | `event.preventDefault();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 20 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 21 | `const first = buttons[0], last = buttons.at(-1)!;` | Declare first, last. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 22-23 | `if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 22 | `event.preventDefault();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 22 | `last.focus();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 23 | `if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 23 | `event.preventDefault();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 23 | `first.focus();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/src/reviews/demo.ts

[Open source](../../frontend/src/reviews/demo.ts)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { z } from 'zod';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2-5 | `import {` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 7-12 | `const savedSchema = z.object({` | Declare savedSchema. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 13 | `type Store = z.infer<typeof savedSchema>;` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 14 | `interface Options { storage: Pick<Storage, 'getItem' &#124; 'setItem' &#124; 'removeItem'>; now?: () => number }` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 15 | `const prefix = 'codesentinel.review-demo.v1:';` | Declare prefix. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 17-40 | `function seed(pull: PullContext, scenario: Scenario, now: number): Store {` | Construct synthetic current/previous review snapshots for the chosen scenario. |
| 18 | `const created = new Date(now).toISOString();` | Declare created. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 19 | `const reviewed = scenario === 'stale' ? 'b'.repeat(40) : pull.head_sha;` | Declare reviewed. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 20-35 | `const review: Review = {` | Declare review. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 36-38 | `const older: Review = { ...review, id: &#96;${review.id}-previous&#96;, state: 'completed', reviewed_sha: 'c'.repeat(40),` | Declare older. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 39 | `return { reviews: [review, older], receipts: {} };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 42-121 | `export function demoReviews(pull: PullContext, scenario: Scenario, options: Options): ReviewSource & { reset(): void } {` | Implement the typed offline source using validated synthetic session storage, never GitHub network calls. |
| 43 | `const key = prefix + pull.id + ':' + scenario;` | Declare key. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 44 | `const clock = options.now ?? Date.now;` | Declare clock. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 45-48 | `const write = (store: Store) => {` | Declare write. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 46-47 | `try { options.storage.setItem(key, JSON.stringify(store)); }` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 46 | `options.storage.setItem(key, JSON.stringify(store));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 47 | `throw new ReviewError('demo_storage_unavailable', 503);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 49-56 | `const load = (): Store => {` | Declare load. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 50 | `let text: string &#124; null;` | Declare text. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 51-52 | `try { text = options.storage.getItem(key); }` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 51 | `text = options.storage.getItem(key);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 52 | `throw new ReviewError('demo_storage_unavailable', 503);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 53 | `if (text === null) { const store = seed(pull, scenario, clock()); write(store); return store; }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 53 | `const store = seed(pull, scenario, clock());` | Declare store. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 53 | `write(store);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 53 | `return store;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 54-55 | `try { return savedSchema.parse(JSON.parse(text)); }` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 54 | `return savedSchema.parse(JSON.parse(text));` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 55 | `throw new ReviewError('demo_storage_invalid', 503);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 57-63 | `const check = (signal: AbortSignal) => {` | Declare check. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 58 | `signal.throwIfAborted();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 59 | `if (scenario === 'quota') throw new ReviewError('quota_exhausted', 429, 60000);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 59 | `throw new ReviewError('quota_exhausted', 429, 60000);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 60 | `if (scenario === 'denied') throw new ReviewError('permission_denied', 403);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 60 | `throw new ReviewError('permission_denied', 403);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 61 | `if (scenario === 'expired') throw new ReviewError('session_expired', 401);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 61 | `throw new ReviewError('session_expired', 401);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 62 | `if (scenario === 'outage') throw new ReviewError('service_unavailable', 503);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 62 | `throw new ReviewError('service_unavailable', 503);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 64-68 | `const find = (store: Store, id: string) => {` | Declare find. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 65 | `const review = store.reviews.find(item => item.id === id && item.pr_id === pull.id);` | Declare review. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 66 | `if (!review) throw new ReviewError('review_not_found', 404);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 66 | `throw new ReviewError('review_not_found', 404);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 67 | `return review;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 69-120 | `return {` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 71-75 | `async history(prId, cursor, signal) {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 72 | `check(signal);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 73 | `if (prId !== pull.id &#124;&#124; cursor !== null) throw new ReviewError('review_not_found', 404);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 73 | `throw new ReviewError('review_not_found', 404);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 74 | `return { items: load().reviews, next_cursor: null };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 76-88 | `async read(id, signal) {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 77 | `check(signal);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 78 | `const store = load();` | Declare store. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 79 | `const review = find(store, id);` | Declare review. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 80-86 | `if (scenario === 'progress' && review.id === store.reviews[0].id && !terminal(review)) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 81 | `const elapsed = clock() - Date.parse(review.created_at);` | Declare elapsed. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 82 | `review.state = elapsed < 2000 ? 'pending' : elapsed < 4500 ? 'in_progress' : 'completed';` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 83 | `review.updated_at = new Date(clock()).toISOString();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 84 | `if (review.state === 'completed') review.findings = seed(pull, 'normal', clock()).reviews[0].findings;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 84 | `review.findings = seed(pull, 'normal', clock()).reviews[0].findings;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 85 | `write(store);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 87 | `return structuredClone(review);` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 89-115 | `async publish(id, input: PublishInput, requestKey, _csrf, signal): Promise<Publication> {` | Recheck the snapshot, prevent duplicate mutation, reuse uncertain keys, validate receipts and update only confirmed outcomes. |
| 90 | `check(signal);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 91 | `const store = load();` | Declare store. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 92 | `const review = find(store, id);` | Declare review. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 93 | `if (!canPublish(review) &#124;&#124; input.expected_head_sha !== review.head_sha) throw new ReviewError('stale_review', 409);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 93 | `throw new ReviewError('stale_review', 409);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 94 | `const ids = input.approved_finding_ids;` | Declare ids. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 95-97 | `if (!ids.length &#124;&#124; new Set(ids).size !== ids.length &#124;&#124; ids.some(id => !review.findings.some(item => item.id === id))) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 96 | `throw new ReviewError('invalid_selection', 400);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 98 | `const fingerprint = JSON.stringify([id, input.expected_head_sha, [...ids].sort()]);` | Declare fingerprint. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 99 | `const receipt = store.receipts[requestKey];` | Declare receipt. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 100-103 | `if (receipt) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 101 | `if (receipt.fingerprint !== fingerprint) throw new ReviewError('idempotency_conflict', 409);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 101 | `throw new ReviewError('idempotency_conflict', 409);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 102 | `return structuredClone(receipt.result);` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 104 | `const published = publishedIds(review);` | Declare published. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 105-109 | `const outcomes: Publication['outcomes'] = ids.map(finding_id => ({` | Declare outcomes. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 110 | `const result: Publication = { review_id: id, reviewed_sha: review.reviewed_sha, outcomes };` | Declare result. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 111 | `review.publication = [...review.publication.filter(item => !ids.includes(item.finding_id)), ...outcomes];` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 112 | `store.receipts[requestKey] = { fingerprint, result };` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 113 | `write(store);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 114 | `return structuredClone(result);` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 116-119 | `reset() {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 117-118 | `try { options.storage.removeItem(key); }` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 117 | `options.storage.removeItem(key);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 118 | `throw new ReviewError('demo_storage_unavailable', 503);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |

## frontend/src/reviews/LiveReviews.tsx

[Open source](../../frontend/src/reviews/LiveReviews.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import type { PullContext } from './types';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3-10 | `export function LiveReviews({ pull }: { pull: PullContext }) {` | Display real PR destination metadata while refusing to pretend unavailable review services exist. |
| 4-9 | `return <section className="callout" aria-label="Live review availability">` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |

## frontend/src/reviews/polling.ts

[Open source](../../frontend/src/reviews/polling.ts)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { ReviewError, terminal, type Review, type ReviewSource } from './types';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3-9 | `export interface PollOptions {` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 10-17 | `export function wait(milliseconds: number, signal: AbortSignal): Promise<void> {` | Resolve after the timer or reject on cancellation, removing its corresponding resource. |
| 11-16 | `return new Promise((resolve, reject) => {` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 12 | `signal.throwIfAborted();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 13 | `const abort = () => { clearTimeout(timer); reject(signal.reason); };` | Declare abort. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 13 | `clearTimeout(timer);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 13 | `reject(signal.reason);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 14 | `const timer = setTimeout(() => { signal.removeEventListener('abort', abort); resolve(); }, milliseconds);` | Declare timer. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 14 | `signal.removeEventListener('abort', abort);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 14 | `resolve();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 15 | `signal.addEventListener('abort', abort, { once: true });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 18-44 | `export async function pollReview(options: PollOptions): Promise<void> {` | Serialize bounded reads, pause hidden tabs, honor timing, stop on terminal/auth/quota states and abort on navigation. |
| 19 | `const pause = options.wait ?? wait;` | Declare pause. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 20 | `let failures = 0;` | Declare failures. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 21 | `let reads = 0;` | Declare reads. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 22 | `const limit = Math.max(1, Math.min(120, options.maxReads ?? 120));` | Declare limit. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 23-43 | `while (!options.signal.aborted) {` | Process the displayed bounded sequence/control loop; the nested statements and cancellation/terminal checks define its behavior. |
| 24 | `if (!options.visible()) { await pause(1000, options.signal); continue; }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 24 | `await pause(1000, options.signal);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 24 | `continue;` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 25 | `let delay = 2000;` | Declare delay. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 26 | `if (reads >= limit) { options.error(new ReviewError('polling_paused', 408)); return; }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 26 | `options.error(new ReviewError('polling_paused', 408));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 26 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 27-40 | `try {` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 28 | `reads++;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 29 | `const review = await options.source.read(options.reviewId, options.signal);` | Declare review. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 30 | `if (options.signal.aborted) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 30 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 31 | `options.update(review);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 31 | `failures = 0;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 32 | `if (terminal(review)) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 32 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 33 | `delay = Math.max(1000, Math.min(120000, review.next_poll_ms));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 35 | `if (options.signal.aborted) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 35 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 36 | `options.error(error);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 36 | `failures++;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 37 | `if (error instanceof ReviewError && [401, 403, 404, 409, 429].includes(error.status)) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 37 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 38 | `if (failures >= 3) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 38 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 39 | `delay = 2000 * 2 ** failures;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 41 | `options.onDelay?.(delay);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 42 | `await pause(delay, options.signal);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/src/reviews/ReviewPanel.tsx

[Open source](../../frontend/src/reviews/ReviewPanel.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { useEffect, useId, useRef, useState } from 'react';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import { Confirmation } from './Confirmation';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { pollReview } from './polling';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 4-7 | `import {` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 9 | `interface Props { pull: PullContext; source: ReviewSource; csrf?: string; sessionExpired?(): void }` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 10 | `const labels = { pending: 'Queued', in_progress: 'In progress', completed: 'Completed', failed: 'Failed' };` | Declare labels. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 11 | `const date = (value: string) => new Intl.DateTimeFormat('en', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value));` | Declare date. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 13-202 | `export function ReviewPanel({ pull, source, csrf = '', sessionExpired }: Props) {` | Coordinate scoped history/polling, selection, explicit confirmation and validated source outcomes; see the detailed walkthrough. |
| 14 | `const fieldId = useId();` | Declare fieldId. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 15 | `const [history, setHistory] = useState<Review[]>([]);` | Declare [history, setHistory]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 16 | `const [historyLoading, setHistoryLoading] = useState(true);` | Declare [historyLoading, setHistoryLoading]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 17 | `const [historyError, setHistoryError] = useState('');` | Declare [historyError, setHistoryError]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 18 | `const [cursors, setCursors] = useState<(string &#124; null)[]>([null]);` | Declare [cursors, setCursors]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 19 | `const [next, setNext] = useState<string &#124; null>(null);` | Declare [next, setNext]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 20 | `const [reviewId, setReviewId] = useState('');` | Declare [reviewId, setReviewId]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 21 | `const [review, setReview] = useState<Review &#124; null>(null);` | Declare [review, setReview]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 22 | `const [notice, setNotice] = useState('');` | Declare [notice, setNotice]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 23 | `const [revision, refresh] = useState(0);` | Declare [revision, refresh]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 24 | `const [selected, select] = useState<string[]>([]);` | Declare [selected, select]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 25 | `const [filter, setFilter] = useState('all');` | Declare [filter, setFilter]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 26 | `const [search, setSearch] = useState('');` | Declare [search, setSearch]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 27 | `const [confirmation, setConfirmation] = useState<string[] &#124; null>(null);` | Declare [confirmation, setConfirmation]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 28 | `const [busy, setBusy] = useState(false);` | Declare [busy, setBusy]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 29 | `const [result, setResult] = useState<Publication &#124; null>(null);` | Declare [result, setResult]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 30 | `const [retryAt, setRetryAt] = useState(0);` | Declare [retryAt, setRetryAt]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 31 | `const [clock, setClock] = useState(Date.now());` | Declare [clock, setClock]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 32 | `const mutation = useRef<AbortController &#124; null>(null);` | Declare mutation. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 33 | `const requestKeys = useRef(new Map<string, string>());` | Declare requestKeys. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 34 | `const trigger = useRef<HTMLButtonElement>(null);` | Declare trigger. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 35 | `const onExpired = useRef(sessionExpired);` | Declare onExpired. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 36 | `onExpired.current = sessionExpired;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 37 | `const cursor = cursors.at(-1) ?? null;` | Declare cursor. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 38 | `const remaining = Math.max(0, Math.ceil((retryAt - clock) / 1000));` | Declare remaining. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 40-47 | `function report(error: unknown) {` | Display a safe error, set quota cooldown or notify the account owner of session expiry. |
| 41 | `setNotice(explainReviewError(error));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 42-45 | `if (error instanceof ReviewError && error.status === 429) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 43 | `setRetryAt(Date.now() + Math.max(1000, error.retryAfterMs &#124;&#124; 60000));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 44 | `setClock(Date.now());` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 46 | `if (error instanceof ReviewError && error.status === 401) onExpired.current?.();` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 46 | `onExpired.current?.();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 48-55 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 49 | `if (!retryAt) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 49 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 50-53 | `const timer = window.setInterval(() => {` | Declare timer. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 51 | `setClock(Date.now());` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 52 | `if (Date.now() >= retryAt) setRetryAt(0);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 52 | `setRetryAt(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 54 | `return () => window.clearInterval(timer);` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 56-68 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 57 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 58 | `setHistoryLoading(true);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 58 | `setHistoryError('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 59-66 | `source.history(pull.id, cursor, controller.signal).then(page => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 60 | `if (controller.signal.aborted) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 60 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 61 | `if (page.items.some(item => item.pr_id !== pull.id)) throw new ReviewError('review_scope_mismatch', 502);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 61 | `throw new ReviewError('review_scope_mismatch', 502);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 62 | `setHistory(page.items);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 62 | `setNext(page.next_cursor);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `setReviewId(current => page.items.some(item => item.id === current) ? current : page.items[0]?.id ?? '');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 65 | `if (!controller.signal.aborted) { setHistoryError(explainReviewError(error)); report(error); }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 65 | `setHistoryError(explainReviewError(error));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 65 | `report(error);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 66 | `if (!controller.signal.aborted) setHistoryLoading(false);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 66 | `setHistoryLoading(false);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 67 | `return () => controller.abort();` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 70-83 | `useEffect(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 71 | `if (!reviewId) { setReview(null); return; }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 71 | `setReview(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 71 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 72 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 73 | `setReview(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 73 | `select([]);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 73 | `setResult(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 73 | `setNotice('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 73 | `setConfirmation(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 74-81 | `void pollReview({ source, reviewId, signal: controller.signal,` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 77 | `if (snapshot.pr_id !== pull.id &#124;&#124; snapshot.id !== reviewId) throw new ReviewError('review_scope_mismatch', 502);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 77 | `throw new ReviewError('review_scope_mismatch', 502);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 78 | `setReview(snapshot);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 78 | `setNotice('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 79 | `setHistory(previous => previous.map(item => item.id === snapshot.id ? snapshot : item));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 81 | `if (!controller.signal.aborted) report(error);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 81 | `report(error);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 82 | `return () => { controller.abort(); mutation.current?.abort(); mutation.current = null; };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 82 | `controller.abort();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 82 | `mutation.current?.abort();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 82 | `mutation.current = null;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 85 | `const published = review ? publishedIds(review) : new Set<string>();` | Declare published. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 86 | `const eligible = !!review && canPublish(review) && remaining === 0;` | Declare eligible. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 87-88 | `const findings = review?.findings.filter(item => (filter === 'all' &#124;&#124; item.severity === filter) &&` | Declare findings. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 89-92 | `function closeConfirmation() {` | Dismiss the modal and return keyboard focus to its original trigger. |
| 90 | `setConfirmation(null);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 91 | `requestAnimationFrame(() => trigger.current?.focus());` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 93-136 | `async function publish() {` | Recheck the snapshot, prevent duplicate mutation, reuse uncertain keys, validate receipts and update only confirmed outcomes. |
| 94 | `if (!review &#124;&#124; !confirmation &#124;&#124; mutation.current) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 94 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 95 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 96 | `mutation.current = controller;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 96 | `setBusy(true);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 96 | `setNotice('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 97 | `const ids = [...confirmation];` | Declare ids. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 98 | `const input = { expected_head_sha: review.head_sha, approved_finding_ids: ids };` | Declare input. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 99 | `let submitted = false;` | Declare submitted. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 100 | `const fingerprint = JSON.stringify([review.id, input.expected_head_sha, [...ids].sort()]);` | Declare fingerprint. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 101 | `let key = requestKeys.current.get(fingerprint);` | Declare key. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 102 | `if (!key) { key = crypto.randomUUID(); requestKeys.current.set(fingerprint, key); }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 102 | `key = crypto.randomUUID();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 102 | `requestKeys.current.set(fingerprint, key);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 103-135 | `try {` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 104 | `const fresh = await source.read(review.id, controller.signal);` | Declare fresh. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 105 | `if (controller.signal.aborted) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 105 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 106-109 | `if (fresh.pr_id !== pull.id &#124;&#124; fresh.id !== review.id &#124;&#124; fresh.head_sha !== review.head_sha &#124;&#124; isStale(fresh)) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 107 | `if (fresh.id === review.id && fresh.pr_id === pull.id) setReview(fresh);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 107 | `setReview(fresh);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 108 | `throw new ReviewError('stale_review', 409);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 110 | `if (!fresh.can_publish) throw new ReviewError('permission_denied', 403);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 110 | `throw new ReviewError('permission_denied', 403);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 111 | `if (!canPublish(fresh)) throw new ReviewError('review_not_ready', 409);` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 111 | `throw new ReviewError('review_not_ready', 409);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 112 | `submitted = true;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 113 | `const publication = publicationSchema.parse(await source.publish(review.id, input, key, csrf, controller.signal));` | Declare publication. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 114 | `if (controller.signal.aborted) return;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 114 | `return;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 115 | `const returned = publication.outcomes.map(item => item.finding_id);` | Declare returned. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 116-119 | `if (publication.review_id !== review.id &#124;&#124; publication.reviewed_sha !== review.reviewed_sha &#124;&#124;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 118 | `throw new ReviewError('invalid_publication_response', 502);` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 120 | `setResult(publication);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 121 | `requestKeys.current.delete(fingerprint);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 122 | `setReview({ ...fresh, publication: [...fresh.publication.filter(item => !ids.includes(item.finding_id)), ...publication.outcomes] });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 123 | `select(publication.outcomes.filter(item => item.status === 'failed').map(item => item.finding_id));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 125-130 | `if (!controller.signal.aborted) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 126 | `report(error);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 127-129 | `if (submitted && (!(error instanceof ReviewError) &#124;&#124; error.status >= 500)) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 128 | `setNotice('Publication could not be confirmed. Refresh this review to check recorded outcomes before retrying.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 133 | `if (!controller.signal.aborted) { setBusy(false); closeConfirmation(); }` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 133 | `setBusy(false);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 133 | `closeConfirmation();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 134 | `if (mutation.current === controller) mutation.current = null;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 134 | `mutation.current = null;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 138-201 | `return <section className="review-workspace" aria-label="Pull request reviews">` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |

## frontend/src/reviews/ReviewStudio.tsx

[Open source](../../frontend/src/reviews/ReviewStudio.tsx)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { useMemo, useState } from 'react';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import { demoReviews } from './demo';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { ReviewPanel } from './ReviewPanel';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 4 | `import { explainReviewError, type PullContext, type Scenario } from './types';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 6-9 | `export const demoPull: PullContext = {` | Declare demoPull. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 10-15 | `const scenarios: Record<Scenario, string> = {` | Declare scenarios. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 16-36 | `export function ReviewStudio() {` | Select an explicit synthetic scenario and stable demo source; keep its data distinct from a real PR. |
| 17 | `const [scenario, setScenario] = useState<Scenario>('normal');` | Declare [scenario, setScenario]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 18 | `const [version, reset] = useState(0);` | Declare [version, reset]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 19 | `const [notice, setNotice] = useState('');` | Declare [notice, setNotice]. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 20-23 | `const source = useMemo(() => demoReviews(demoPull, scenario, { storage: {` | Declare source. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 24-35 | `return <>` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 29 | `setScenario(event.target.value as Scenario);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 29 | `setNotice('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 31-32 | `try { source.reset(); reset(value => value + 1); setNotice(''); }` | Scope the operation with its shown catch/finally behavior for safe errors and cleanup. |
| 31 | `source.reset();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 31 | `reset(value => value + 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 31 | `setNotice('');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 32 | `setNotice(explainReviewError(error));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/src/reviews/types.ts

[Open source](../../frontend/src/reviews/types.ts)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { z } from 'zod';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `export const sha = z.string().regex(/^[0-9a-f]{40}$/);` | Declare sha. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 4-8 | `export const findingSchema = z.object({` | Declare findingSchema. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 9-12 | `export const outcomeSchema = z.object({` | Declare outcomeSchema. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 13-28 | `export const reviewSchema = z.object({` | Declare reviewSchema. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 22 | `const ids = review.findings.map(item => item.id);` | Declare ids. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 23 | `if (new Set(ids).size !== ids.length) context.addIssue({ code: 'custom', message: 'Duplicate findings.' });` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 23 | `context.addIssue({ code: 'custom', message: 'Duplicate findings.' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 24 | `const outcomes = review.publication.map(item => item.finding_id);` | Declare outcomes. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 25-27 | `if (new Set(outcomes).size !== outcomes.length &#124;&#124; outcomes.some(id => !ids.includes(id))) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 26 | `context.addIssue({ code: 'custom', message: 'Invalid publication findings.' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 29 | `export const historySchema = z.object({ items: reviewSchema.array(), next_cursor: z.string().nullable() });` | Declare historySchema. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 30-32 | `export const publicationSchema = z.object({` | Declare publicationSchema. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 33 | `export type Review = z.infer<typeof reviewSchema>;` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 34 | `export type Finding = z.infer<typeof findingSchema>;` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 35 | `export type Publication = z.infer<typeof publicationSchema>;` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 36 | `export type ReviewHistory = z.infer<typeof historySchema>;` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 37-38 | `export type Scenario = 'normal' &#124; 'progress' &#124; 'failed' &#124; 'empty' &#124; 'stale' &#124; 'quota' &#124;` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 39 | `export interface PullContext { id: string; repository: string; number: number; title: string; head_sha: string }` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 40 | `export interface PublishInput { expected_head_sha: string; approved_finding_ids: string[] }` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 41-46 | `export interface ReviewSource {` | Describe a typed frontend contract; this does not implement an HTTP endpoint or grant authorization. |
| 47-51 | `export class ReviewError extends Error {` | Define the named error/boundary abstraction; its methods determine the runtime behavior. |
| 49 | `super(code);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 52 | `export function terminal(review: Review) { return ['completed', 'failed'].includes(review.state); }` | Identify completed/failed states that stop automated polling. |
| 52 | `return ['completed', 'failed'].includes(review.state);` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 53 | `export function isStale(review: Review) { return review.reviewed_sha !== review.head_sha; }` | Compare reviewed/current commit identity. |
| 53 | `return review.reviewed_sha !== review.head_sha;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 54-56 | `export function publishedIds(review: Review) {` | Identify confirmed successes so they cannot be selected for duplicate publication. |
| 55 | `return new Set(review.publication.filter(item => item.status !== 'failed').map(item => item.finding_id));` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 57-59 | `export function canPublish(review: Review) {` | Require completed status, current commit and source permission before offering publication. |
| 58 | `return review.state === 'completed' && !isStale(review) && review.can_publish;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 60-71 | `export function explainReviewError(error: unknown): string {` | Map safe codes/statuses to user-facing recovery instructions without rendering raw upstream data. |
| 61 | `if (!(error instanceof ReviewError)) return 'The review could not be loaded. Check your connection and retry.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 61 | `return 'The review could not be loaded. Check your connection and retry.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 62 | `if (error.status === 401) return 'Your session expired. Sign in again to continue.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 62 | `return 'Your session expired. Sign in again to continue.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 63 | `if (error.status === 403) return 'You do not have permission to access or publish this review.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 63 | `return 'You do not have permission to access or publish this review.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 64 | `if (error.status === 409) return 'The pull request changed. Load a fresh review before publishing.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 64 | `return 'The pull request changed. Load a fresh review before publishing.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 65 | `if (error.status === 429) return 'Review quota reached. Wait before retrying; no paid fallback will be used.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 65 | `return 'Review quota reached. Wait before retrying; no paid fallback will be used.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 66 | `if (error.status === 404) return 'This review is not available. Refresh the review history.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 66 | `return 'This review is not available. Refresh the review history.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 67 | `if (error.code === 'demo_storage_unavailable') return 'Demo history cannot be saved in this browser. Enable session storage or try a new browser session.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 67 | `return 'Demo history cannot be saved in this browser. Enable session storage or try a new browser session.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 68 | `if (error.code === 'demo_storage_invalid') return 'Saved demo data is invalid. Reset the demo to continue.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 68 | `return 'Saved demo data is invalid. Reset the demo to continue.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 69 | `if (error.code === 'polling_paused') return 'Automatic refresh paused to limit requests. Refresh this review to continue.';` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 69 | `return 'Automatic refresh paused to limit requests. Refresh this review to continue.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 70 | `return 'The review service is unavailable. Your previous results have not been replaced with sample data.';` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |

## frontend/vite.config.ts

[Open source](../../frontend/vite.config.ts)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { defineConfig } from 'vite';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `export default defineConfig({ base: './' });` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |

## frontend/playwright.config.ts

[Open source](../../frontend/playwright.config.ts)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { defineConfig } from '@playwright/test';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3-9 | `export default defineConfig({` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |

## frontend/scripts/check-build.mjs

[Open source](../../frontend/scripts/check-build.mjs)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import assert from 'node:assert/strict';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import { readFile, readdir } from 'node:fs/promises';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { gzipSync } from 'node:zlib';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 5 | `const html = await readFile(new URL('../dist/index.html', import.meta.url), 'utf8');` | Declare html. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 6 | `assert.ok(!html.includes('src="/assets/') && !html.includes('href="/assets/'), 'Assets must support a static project subpath.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 7 | `const assets = new URL('../dist/assets/', import.meta.url);` | Declare assets. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 8 | `let javascript = 0;` | Declare javascript. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 9 | `let css = 0;` | Declare css. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 10-14 | `for (const file of await readdir(assets)) {` | Process the displayed bounded sequence/control loop; the nested statements and cancellation/terminal checks define its behavior. |
| 11 | `const size = gzipSync(await readFile(new URL(file, assets))).length;` | Declare size. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 12 | `if (file.endsWith('.js')) javascript += size;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 12 | `javascript += size;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 13 | `if (file.endsWith('.css')) css += size;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 13 | `css += size;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 15 | `assert.ok(javascript > 0 && javascript <= 180 * 1024, 'Combined compressed JavaScript exceeded the 180 KiB project budget.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 16 | `assert.ok(css <= 16 * 1024, 'Compressed CSS exceeded the 16 KiB project budget.');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 17 | `console.log(&#96;Build checks passed: JavaScript ${(javascript / 1024).toFixed(1)} KiB gzip; CSS ${(css / 1024).toFixed(1)} KiB gzip; relative assets.&#96;);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/tests/reviews.test.mjs

[Open source](../../frontend/tests/reviews.test.mjs)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import assert from 'node:assert/strict';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import test from 'node:test';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { createServer } from 'vite';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 5-102 | `test('review demo behavior, persistence and publication safety', async t => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 6 | `const server = await createServer({ optimizeDeps: { noDiscovery: true, include: [] }, server: { middlewareMode: true, hmr: false }, appType: 'custom' });` | Declare server. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 7 | `t.after(() => server.close());` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 8 | `const { demoReviews } = await server.ssrLoadModule('/src/reviews/demo.ts');` | Declare { demoReviews }. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 9 | `const { canPublish, reviewSchema } = await server.ssrLoadModule('/src/reviews/types.ts');` | Declare { canPublish, reviewSchema }. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 10 | `const pull = { id: 'pr-one', repository: 'example/repo', number: 1, title: 'Synthetic test', head_sha: 'a'.repeat(40) };` | Declare pull. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 11 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 12 | `const signal = controller.signal;` | Declare signal. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 13-18 | `function fixture(scenario = 'normal') {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 14 | `const values = new Map();` | Declare values. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 14 | `let now = 100000000;` | Declare now. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 15 | `const storage = { getItem: key => values.get(key) ?? null, setItem: (key, value) => values.set(key, value), removeItem: key => values.delete(key) };` | Declare storage. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 16 | `const source = demoReviews(pull, scenario, { storage, now: () => now });` | Declare source. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 17 | `return { source, values, storage, tick: value => { now += value; } };` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 17 | `now += value;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 19 | `const input = ids => ({ expected_head_sha: pull.head_sha, approved_finding_ids: ids });` | Declare input. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 21-33 | `await t.test('history is scoped, immutable to callers, and persists across adapters', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 22 | `const f = fixture();` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 23 | `const history = await f.source.history(pull.id, null, signal);` | Declare history. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 24 | `assert.equal(history.items.length, 2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 25 | `assert.equal(history.items[0].provider_mode, 'mock');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 26 | `const id = history.items[0].id;` | Declare id. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 27 | `const changed = await f.source.read(id, signal);` | Declare changed. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 27 | `changed.summary = 'client change';` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 28 | `assert.notEqual((await f.source.read(id, signal)).summary, 'client change');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 29 | `const reopened = demoReviews(pull, 'normal', { storage: f.storage });` | Declare reopened. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 30 | `assert.equal((await reopened.read(id, signal)).id, id);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 31 | `await assert.rejects(f.source.history('another-pr', null, signal), { status: 404 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 32 | `await assert.rejects(f.source.read('unknown', signal), { status: 404 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 34-41 | `await t.test('queued review progresses and terminal state does not regress', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 35 | `const f = fixture('progress');` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 36 | `const id = (await f.source.history(pull.id, null, signal)).items[0].id;` | Declare id. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 37 | `assert.equal((await f.source.read(id, signal)).state, 'pending');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 38 | `f.tick(2500);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 38 | `assert.equal((await f.source.read(id, signal)).state, 'in_progress');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 39 | `f.tick(2500);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 39 | `assert.equal((await f.source.read(id, signal)).state, 'completed');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 40 | `f.tick(-5000);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 40 | `assert.equal((await f.source.read(id, signal)).state, 'completed');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 42-51 | `await t.test('same-key retries are idempotent; a second request cannot duplicate a comment', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 43 | `const f = fixture();` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 44 | `const id = (await f.source.history(pull.id, null, signal)).items[0].id;` | Declare id. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 45 | `const first = await f.source.publish(id, input(['empty-state']), 'request-one', '', signal);` | Declare first. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 46 | `assert.equal(first.outcomes[0].status, 'published');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 47 | `assert.deepEqual(await f.source.publish(id, input(['empty-state']), 'request-one', '', signal), first);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 48 | `assert.equal((await f.source.publish(id, input(['empty-state']), 'request-two', '', signal)).outcomes[0].status, 'already_published');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 49 | `assert.equal((await f.source.read(id, signal)).publication.length, 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 50 | `await assert.rejects(f.source.publish(id, input(['keyboard']), 'request-one', '', signal), { status: 409 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 52-63 | `await t.test('invalid or stale selections never publish', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 53 | `const f = fixture();` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 54 | `const id = (await f.source.history(pull.id, null, signal)).items[0].id;` | Declare id. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 55-57 | `for (const ids of [[], ['unknown'], ['keyboard', 'keyboard']]) {` | Process the displayed bounded sequence/control loop; the nested statements and cancellation/terminal checks define its behavior. |
| 56 | `await assert.rejects(f.source.publish(id, input(ids), 'bad', '', signal), { status: 400 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 58 | `await assert.rejects(f.source.publish(id, { ...input(['keyboard']), expected_head_sha: 'b'.repeat(40) }, 'stale', '', signal), { status: 409 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 59 | `const stale = fixture('stale');` | Declare stale. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 60 | `const review = (await stale.source.history(pull.id, null, signal)).items[0];` | Declare review. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 61 | `assert.equal(canPublish(review), false);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 62 | `await assert.rejects(stale.source.publish(review.id, input(['keyboard']), 'stale', '', signal), { status: 409 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 64-71 | `await t.test('partial failure preserves successful outcomes', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 65 | `const f = fixture('partial');` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 66 | `const id = (await f.source.history(pull.id, null, signal)).items[0].id;` | Declare id. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 67 | `const result = await f.source.publish(id, input(['empty-state', 'keyboard']), 'partial', '', signal);` | Declare result. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 68 | `assert.deepEqual(result.outcomes.map(item => item.status), ['published', 'failed']);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 69 | `await f.source.publish(id, input(['keyboard']), 'retry-failed', '', signal);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 70 | `assert.deepEqual((await f.source.read(id, signal)).publication.map(item => item.status), ['published', 'failed']);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 72-78 | `await t.test('quota, permission, expiry and outage do not become fixtures', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 73-77 | `for (const [scenario, status] of [['quota', 429], ['denied', 403], ['expired', 401], ['outage', 503]]) {` | Process the displayed bounded sequence/control loop; the nested statements and cancellation/terminal checks define its behavior. |
| 74 | `const f = fixture(scenario);` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 75 | `await assert.rejects(f.source.history(pull.id, null, signal), { status });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 76 | `assert.equal(f.values.size, 0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 79-85 | `await t.test('empty review is a successful completion; failed reviewer is explicit', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 80 | `const empty = (await fixture('empty').source.history(pull.id, null, signal)).items[0];` | Declare empty. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 81 | `assert.equal(empty.state, 'completed');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 81 | `assert.deepEqual(empty.findings, []);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 82 | `const failed = (await fixture('failed').source.history(pull.id, null, signal)).items[0];` | Declare failed. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 83 | `assert.equal(failed.state, 'failed');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 83 | `assert.ok(failed.failure);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 84 | `assert.equal(canPublish(failed), false);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 86-94 | `await t.test('blocked/corrupt storage surfaces a recoverable error', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 87 | `const f = fixture();` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 88 | `await f.source.history(pull.id, null, signal);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 89 | `for (const key of f.values.keys()) f.values.set(key, 'corrupt');` | Process the displayed bounded sequence/control loop; the nested statements and cancellation/terminal checks define its behavior. |
| 89 | `f.values.set(key, 'corrupt');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 90 | `await assert.rejects(f.source.history(pull.id, null, signal), { code: 'demo_storage_invalid' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 91 | `f.source.reset();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 91 | `assert.equal((await f.source.history(pull.id, null, signal)).items.length, 2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 92 | `const blocked = demoReviews(pull, 'normal', { storage: { getItem: () => { throw Error('blocked'); } } });` | Declare blocked. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 92 | `throw Error('blocked');` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 93 | `await assert.rejects(blocked.history(pull.id, null, signal), { code: 'demo_storage_unavailable' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 95-101 | `await t.test('aborted calls do not write; duplicate findings fail validation', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 96 | `const f = fixture();` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 96 | `const stopped = AbortSignal.abort();` | Declare stopped. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 97 | `await assert.rejects(f.source.history(pull.id, null, stopped));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 98 | `assert.equal(f.values.size, 0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 99 | `const review = (await f.source.history(pull.id, null, signal)).items[0];` | Declare review. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 100 | `assert.equal(reviewSchema.safeParse({ ...review, findings: [...review.findings, review.findings[0]] }).success, false);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/tests/polling.test.mjs

[Open source](../../frontend/tests/polling.test.mjs)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import assert from 'node:assert/strict';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import test from 'node:test';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 3 | `import { createServer } from 'vite';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 5-54 | `test('review polling lifecycle', async t => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 6 | `const server = await createServer({ optimizeDeps: { noDiscovery: true, include: [] }, server: { middlewareMode: true, hmr: false }, appType: 'custom' });` | Declare server. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 7 | `t.after(() => server.close());` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 8 | `const { pollReview } = await server.ssrLoadModule('/src/reviews/polling.ts');` | Declare { pollReview }. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 9 | `const { ReviewError } = await server.ssrLoadModule('/src/reviews/types.ts');` | Declare { ReviewError }. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 10-17 | `function setup(replies) {` | Execute/declare this scoped construct using the displayed syntax and surrounding data-flow explanation. |
| 11 | `let calls = 0;` | Declare calls. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 11 | `const updates = [];` | Declare updates. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 11 | `const errors = [];` | Declare errors. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 11 | `const delays = [];` | Declare delays. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 12 | `const controller = new AbortController();` | Declare controller. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 13-16 | `return { controller, updates, errors, delays, calls: () => calls,` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 14 | `calls++;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 14 | `const reply = replies.shift();` | Declare reply. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 14 | `if (reply instanceof Error) throw reply;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 14 | `throw reply;` | Stop normal execution with the explicit safe error; the caller handles it or the test requires this failure. |
| 14 | `return reply;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 16 | `delays.push(milliseconds);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 18-23 | `await t.test('uses server timing, serializes requests and stops at completion', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 19 | `const f = setup([{ state: 'pending', next_poll_ms: 5000 }, { state: 'in_progress', next_poll_ms: 3000 }, { state: 'completed' }]);` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 20 | `await pollReview(f.options);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 21 | `assert.deepEqual(f.delays, [5000, 3000]);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 21 | `assert.equal(f.calls(), 3);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 22 | `assert.deepEqual(f.updates.map(item => item.state), ['pending', 'in_progress', 'completed']);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 24-29 | `await t.test('makes no network request while hidden', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 25 | `const f = setup([{ state: 'completed' }]);` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 25 | `let visible = false;` | Declare visible. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 26 | `f.options.visible = () => visible;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 27 | `f.options.wait = async () => { assert.equal(f.calls(), 0); visible = true; };` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 27 | `assert.equal(f.calls(), 0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 27 | `visible = true;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 28 | `await pollReview(f.options);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 28 | `assert.equal(f.calls(), 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 30-34 | `await t.test('backs off and stops after three transient failures', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 31 | `const f = setup([Error('offline'), Error('offline'), Error('offline')]);` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 32 | `await pollReview(f.options);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 32 | `assert.equal(f.calls(), 3);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 33 | `assert.deepEqual(f.delays, [4000, 8000]);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 33 | `assert.equal(f.errors.length, 3);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 35-40 | `await t.test('permission, expired session and quotas stop automated retries', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 36-39 | `for (const status of [401, 403, 404, 409, 429]) {` | Process the displayed bounded sequence/control loop; the nested statements and cancellation/terminal checks define its behavior. |
| 37 | `const f = setup([new ReviewError('fixture', status, 60000)]);` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 38 | `await pollReview(f.options);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 38 | `assert.equal(f.calls(), 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 38 | `assert.deepEqual(f.delays, []);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 41-47 | `await t.test('cancellation prevents updates and future requests', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 42 | `const f = setup([{ state: 'pending', next_poll_ms: 1000 }]);` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 43 | `f.options.wait = async () => f.controller.abort();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 44 | `await pollReview(f.options);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 44 | `assert.equal(f.calls(), 1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 45 | `const aborted = setup([]);` | Declare aborted. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 45 | `aborted.controller.abort();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 46 | `await pollReview(aborted.options);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 46 | `assert.equal(aborted.calls(), 0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 48-53 | `await t.test('limits total reads even when a job never reaches a terminal state', async () => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 49 | `const f = setup([{ state: 'pending', next_poll_ms: 1000 }, { state: 'pending', next_poll_ms: 1000 }]);` | Declare f. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 50 | `f.options.maxReads = 2;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 51 | `await pollReview(f.options);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 52 | `assert.equal(f.calls(), 2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 52 | `assert.equal(f.errors.at(-1).code, 'polling_paused');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## frontend/e2e/review-demo.spec.ts

[Open source](../../frontend/e2e/review-demo.spec.ts)

| Lines | Statement/block | Explanation |
| --- | --- | --- |
| 1 | `import { expect, test } from '@playwright/test';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 2 | `import AxeBuilder from '@axe-core/playwright';` | Import the displayed runtime definitions/types for this module; no imported operation is called by this statement alone. |
| 4-9 | `test.beforeEach(async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 5 | `await page.route('**/api/v1/**', route => route.fulfill({ status: 503, contentType: 'application/json', body: '{"error":{"code":"unavailable"}}' }));` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 6 | `await page.goto('/#review-demo');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 7 | `await expect(page.getByRole('heading', { name: 'Review workspace', exact: true })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 8 | `await expect(page.getByRole('checkbox')).toHaveCount(2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 11-21 | `test('labels simulated data, filters findings, and restores history after refresh', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 12 | `await expect(page.getByText('Synthetic findings and simulated publication.', { exact: false })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 13 | `await page.getByLabel('Severity', { exact: true }).selectOption('warning');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 14 | `await expect(page.getByRole('checkbox')).toHaveCount(1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 15 | `await page.getByLabel('Find in findings').fill('missing-file');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 16 | `await expect(page.getByText('No findings match these filters.')).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 17 | `await page.reload();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 18 | `await expect(page.getByRole('checkbox')).toHaveCount(2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 19 | `await page.getByRole('button', { name: /Completed/ }).last().click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 20 | `await expect(page.getByText('This review is for an older commit.', { exact: false })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 23-36 | `test('confirmation traps focus, cancels with Escape and restores focus without publication', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 24 | `await page.getByRole('checkbox').first().check();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 25 | `await page.getByRole('button', { name: 'Review selected comments' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 26 | `const dialog = page.getByRole('dialog');` | Declare dialog. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 27 | `await expect(dialog).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 28 | `await expect(dialog.getByText('example/atlas-ui · PR #42')).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 29 | `await expect(dialog.getByRole('button', { name: 'Cancel', exact: true })).toBeFocused();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 30 | `await page.keyboard.press('Shift+Tab');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 31 | `expect(await dialog.evaluate(element => element.contains(document.activeElement))).toBeTruthy();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 32 | `await page.keyboard.press('Escape');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 33 | `await expect(dialog).toHaveCount(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 34 | `await expect(page.getByRole('button', { name: 'Review selected comments' })).toBeFocused();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 35 | `await expect(page.getByRole('region', { name: 'Publication outcomes' })).toHaveCount(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 38-55 | `test('publication requires confirmation, blocks double submission and persists outcomes', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 39 | `let writes = 0;` | Declare writes. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 40 | `page.on('request', request => { if (request.method() === 'POST') writes++; });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 40 | `if (request.method() === 'POST') writes++;` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 40 | `writes++;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 41 | `await page.getByRole('button', { name: 'Select visible findings' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 42 | `await page.getByRole('button', { name: 'Review selected comments' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 43-45 | `await page.getByRole('button', { name: 'Simulate publication', exact: true }).evaluate(button => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 44 | `(button as HTMLButtonElement).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 44 | `(button as HTMLButtonElement).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 46 | `await expect(page.getByRole('heading', { name: 'Simulated publication outcomes' })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 47 | `await expect(page.getByRole('checkbox').first()).toBeDisabled();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 48-51 | `const receipts = await page.evaluate(() => {` | Declare receipts. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 49 | `const key = Object.keys(sessionStorage).find(key => key.startsWith('codesentinel.review-demo.v1:'))!;` | Declare key. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 50 | `return Object.keys(JSON.parse(sessionStorage.getItem(key)!).receipts).length;` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 52 | `expect(receipts).toBe(1);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 52 | `expect(writes).toBe(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 53 | `await page.reload();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 54 | `await expect(page.getByRole('checkbox').first()).toBeDisabled();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 57-69 | `test('partial publication keeps successful findings disabled and failed findings selected', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 58 | `await page.getByLabel('Review scenario').selectOption('partial');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 59 | `await page.getByRole('button', { name: 'Select visible findings' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 60 | `await page.getByRole('button', { name: 'Review selected comments' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 61 | `await page.getByRole('button', { name: 'Simulate publication', exact: true }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 62 | `await expect(page.getByText('keyboard: failed', { exact: true })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 63 | `await expect(page.getByRole('checkbox').first()).toBeDisabled();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 64 | `await expect(page.getByRole('checkbox').last()).toBeChecked();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 65 | `await page.getByRole('button', { name: 'Review selected comments' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 66 | `await page.getByRole('button', { name: 'Simulate publication', exact: true }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 67 | `await expect(page.getByText('keyboard: failed', { exact: true })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 68 | `await expect(page.getByRole('checkbox').first()).toBeDisabled();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 71-78 | `test('queued review progresses and older history cannot publish', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 72 | `await page.getByLabel('Review scenario').selectOption('progress');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 73 | `await page.getByRole('button', { name: 'Reset this demo' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 74 | `await expect(page.locator('.review-status')).toContainText('Queued');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 75 | `await expect(page.locator('.review-status')).toContainText('In progress', { timeout: 5000 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 76 | `await expect(page.locator('.review-status')).toContainText('Completed', { timeout: 7000 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 77 | `await expect(page.getByRole('checkbox')).toHaveCount(2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 80-91 | `test('stale, failed, empty and quota states do not pretend success', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 81 | `await page.getByLabel('Review scenario').selectOption('stale');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 82 | `await expect(page.getByRole('checkbox').first()).toBeDisabled();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 83 | `await expect(page.getByText('Publication is blocked.', { exact: false })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 84 | `await page.getByLabel('Review scenario').selectOption('failed');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 85 | `await expect(page.getByText('The mock reviewer stopped', { exact: false })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 86 | `await page.getByLabel('Review scenario').selectOption('empty');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 87 | `await expect(page.getByText('Review completed with no findings.', { exact: false })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 88 | `await page.getByLabel('Review scenario').selectOption('quota');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 89 | `await expect(page.getByText('Review quota reached.', { exact: false })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 90 | `await expect(page.getByRole('button', { name: 'Retry review request' })).toBeDisabled();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 93-107 | `test('untrusted findings render as text and browser storage failures are recoverable', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 94 | `const dialogs: string[] = [];` | Declare dialogs. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 95 | `page.on('dialog', async dialog => { dialogs.push(dialog.message()); await dialog.dismiss(); });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 95 | `dialogs.push(dialog.message());` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 95 | `await dialog.dismiss();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 96 | `await page.getByLabel('Review scenario').selectOption('unsafe');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 97 | `await expect(page.getByText('<script>alert("untrusted model output")</script>', { exact: true })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 98 | `await expect(page.locator('.finding-card img, .finding-card script, .finding-card a')).toHaveCount(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 99 | `expect(dialogs).toEqual([]);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 100-102 | `await page.evaluate(() => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 101 | `for (const key of Object.keys(sessionStorage)) if (key.startsWith('codesentinel.review-demo.v1:')) sessionStorage.setItem(key, 'invalid');` | Process the displayed bounded sequence/control loop; the nested statements and cancellation/terminal checks define its behavior. |
| 101 | `if (key.startsWith('codesentinel.review-demo.v1:')) sessionStorage.setItem(key, 'invalid');` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 101 | `sessionStorage.setItem(key, 'invalid');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 103 | `await page.reload();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 104 | `await expect(page.getByText('Saved demo data is invalid.', { exact: false })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 105 | `await page.getByRole('button', { name: 'Reset this demo' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 106 | `await expect(page.getByRole('checkbox')).toHaveCount(2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 109-118 | `test('desktop, narrow mobile, reduced motion and confirmation have no automated accessibility violations', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 110 | `await expect(page.getByRole('checkbox')).toHaveCount(2);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 111 | `expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 112 | `await page.setViewportSize({ width: 320, height: 800 });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 113 | `await page.emulateMedia({ reducedMotion: 'reduce' });` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 114 | `expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 115 | `await page.getByRole('checkbox').first().check();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 116 | `await page.getByRole('button', { name: 'Review selected comments' }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 117 | `expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 120-159 | `test('controlled account journey keeps real PR metadata separate from unavailable reviews and signs out safely', async ({ page }) => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 121 | `let signedIn = false, loggedOut = false, unexpectedReviewRequests = 0;` | Declare signedIn, loggedOut, unexpectedReviewRequests. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 122-147 | `await page.route('**/api/v1/**', async route => {` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 123 | `const request = route.request();` | Declare request. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 124 | `const path = new URL(request.url()).pathname;` | Declare path. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 125-126 | `const headers = { 'Access-Control-Allow-Origin': 'http://localhost:4173', 'Access-Control-Allow-Credentials': 'true',` | Declare headers. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 127 | `if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 127 | `return route.fulfill({ status: 204, headers });` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 128-131 | `if (path.endsWith('/auth/github/login')) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 129 | `signedIn = true;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 130 | `return route.fulfill({ status: 303, headers: { Location: 'http://localhost:4173/#repositories' } });` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 132-134 | `if (path.endsWith('/auth/session')) return route.fulfill({ status: signedIn ? 200 : 401, headers,` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 132-134 | `return route.fulfill({ status: signedIn ? 200 : 401, headers,` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 135-140 | `if (path.endsWith('/auth/logout')) {` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 136 | `expect(request.method()).toBe('POST');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 137 | `expect(request.headers()['x-csrf-token']).toBe('synthetic-csrf');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 138 | `signedIn = false;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 138 | `loggedOut = true;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 139 | `return route.fulfill({ status: 204, headers });` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 141-143 | `const items = path.endsWith('/installations') ? [{ id: 'fixture-install', account_login: 'fixture-org' }] :` | Declare items. The exact initializer/type is shown; its UI/schema/source responsibility is explained in the walkthrough. |
| 144 | `if (items) return route.fulfill({ status: 200, headers, json: { items, next_cursor: null } });` | Check the displayed condition before executing its branch. Permission, stale, quota and validation branches refuse unsafe operations rather than substituting success. |
| 144 | `return route.fulfill({ status: 200, headers, json: { items, next_cursor: null } });` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 145 | `unexpectedReviewRequests++;` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 146 | `return route.fulfill({ status: 503, headers, json: {} });` | Return the displayed value or JSX. JSX strings use normal React text escaping; returning a view is not a network write. |
| 148 | `await page.goto('/#workspace');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 149 | `await page.getByRole('link', { name: 'Sign in with GitHub', exact: true }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 150 | `await page.getByRole('button', { name: 'fixture-org', exact: true }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 151 | `await page.getByRole('button', { name: 'fixture-org/live-repo', exact: true }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 152 | `await page.getByRole('button', { name: '#7 · Live PR fixture', exact: true }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 153 | `await expect(page.getByRole('region', { name: 'Live review availability' })).toContainText('not connected yet');` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 154 | `await expect(page.locator('.finding-card')).toHaveCount(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 155 | `await page.getByRole('button', { name: 'Sign out', exact: true }).click();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 156 | `await expect(page.getByRole('link', { name: 'Sign in with GitHub', exact: true })).toBeVisible();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 157 | `expect(loggedOut).toBeTruthy();` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 157 | `expect(unexpectedReviewRequests).toBe(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |
| 158 | `await expect(page.getByText('Live PR fixture', { exact: false })).toHaveCount(0);` | Execute the displayed call/state update/assertion in this context. Tests use synthetic fixtures; effects register their cleanup as shown. |

## Non-TypeScript configuration and prose

The detailed learning guide explains each package script, test dependency, public environment flag, Vite base, bundle budget and CI key. CSS groups define wrapping/control sizes, history/findings states, modal/focus and mobile/reduced-motion rules. Repeated lockfile package records pin names/versions/artifacts/integrity, not behavior. README, release/contract documents and phase reports explain each changed section and its pending integration scope.

## .github/workflows/frontend.yml

[Open configuration](../../.github/workflows/frontend.yml)

| Line | Configuration | Meaning |
| --- | --- | --- |
| 1 | `name: Frontend checks` | Names the workflow/job. |
| 3 | `on:` | Declares trigger events. |
| 4 | `pull_request:` | Checks frontend pull requests. |
| 5 | `paths: ['frontend/**', '.github/workflows/frontend.yml']` | Limits triggers to frontend/workflow changes. |
| 6 | `push:` | Checks merged main changes. |
| 7 | `branches: [main]` | Limits push checks to main. |
| 8 | `paths: ['frontend/**', '.github/workflows/frontend.yml']` | Limits triggers to frontend/workflow changes. |
| 10 | `permissions:` | Restricts the workflow token. |
| 11 | `contents: read` | Allows repository reads only. |
| 13 | `concurrency:` | Groups superseded checks. |
| 14 | `group: frontend-${{ github.ref }}` | Identifies the branch/ref group. |
| 15 | `cancel-in-progress: true` | Cancels obsolete runs. |
| 17 | `jobs:` | Defines the jobs. |
| 18 | `frontend:` | Names the frontend job. |
| 19 | `if: github.event.repository.private == false` | Skips this job if the repository becomes private. |
| 20 | `runs-on: ubuntu-latest` | Uses a standard hosted Ubuntu runner. |
| 21 | `timeout-minutes: 15` | Caps execution at fifteen minutes. |
| 22 | `defaults:` | Sets shell-step defaults. |
| 23 | `run:` | Runs the displayed install/check/browser command. |
| 24 | `working-directory: frontend` | Runs commands inside frontend/. |
| 25 | `steps:` | Lists ordered CI operations. |
| 26 | `- uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6` | Pins an official action to a verified exact v6 commit. |
| 27 | `with:` | Supplies action inputs. |
| 28 | `persist-credentials: false` | Prevents retaining checkout credentials. |
| 29 | `- uses: actions/setup-node@249970729cb0ef3589644e2896645e5dc5ba9c38 # v6` | Pins an official action to a verified exact v6 commit. |
| 30 | `with:` | Supplies action inputs. |
| 31 | `node-version: '22'` | Selects Node 22. |
| 32 | `- run: npm ci` | Runs the displayed install/check/browser command. |
| 33 | `- run: npm run verify` | Runs the displayed install/check/browser command. |
| 34 | `- run: npx playwright install --with-deps chromium` | Runs the displayed install/check/browser command. |
| 35 | `- run: npx playwright test` | Runs the displayed install/check/browser command. |

## frontend/.env.example

[Open configuration](../../frontend/.env.example)

| Line | Configuration | Meaning |
| --- | --- | --- |
| 1 | `# Public browser configuration only. Never put secrets or tokens in VITE_* values.` | Comment explaining safe public browser configuration. |
| 2 | `VITE_API_BASE_URL=http://localhost:8000` | Public backend origin; never a secret. |
| 3 | `VITE_OFFLINE_ONLY=false` | Explicit offline-only versus ordinary build mode. |

## frontend/.env.offline

[Open configuration](../../frontend/.env.offline)

| Line | Configuration | Meaning |
| --- | --- | --- |
| 1 | `VITE_OFFLINE_ONLY=true` | Explicit offline-only versus ordinary build mode. |

## frontend/package.json

[Open configuration](../../frontend/package.json)

| Line | Configuration | Meaning |
| --- | --- | --- |
| 2 | `"name": "codesentinel-frontend",` | Names the workflow/job. |
| 3 | `"version": "0.1.0",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 4 | `"private": true,` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 5 | `"type": "module",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 6 | `"scripts": {` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 7 | `"dev": "vite --port 5173 --strictPort",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 8 | `"lint": "eslint src",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 9 | `"typecheck": "tsc --noEmit",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 10 | `"build": "npm run typecheck && vite build",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 11 | `"build:offline": "npm run typecheck && vite build --mode offline",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 12 | `"test": "node --test --test-concurrency=1 tests/*.test.mjs",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 13 | `"preview": "vite preview --host localhost --port 4173 --strictPort",` | Serves a local production preview. |
| 14 | `"check:bundle": "node scripts/check-build.mjs",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 15 | `"verify": "npm run lint && npm test && npm run build && npm run check:bundle",` | Runs the combined checks. |
| 16 | `"test:e2e": "npm run build && playwright test"` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 18 | `"dependencies": {` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 19 | `"react": "^19.3.1",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 20 | `"react-dom": "^19.3.1",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 21 | `"zod": "^4.6.7"` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 23 | `"devDependencies": {` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 24 | `"@axe-core/playwright": "^4.14.1",` | Adds automated accessibility checks. |
| 25 | `"@playwright/test": "^1.66.1",` | Adds locked browser-test tooling. |
| 26 | `"@types/react": "^19.3.4",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 27 | `"@types/react-dom": "^19.3.0",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 28 | `"eslint": "^10.17.0",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 29 | `"typescript": "^5.9.3",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 30 | `"typescript-eslint": "^8.79.0",` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
| 31 | `"vite": "^7.3.8"` | Declares the displayed metadata/dependency/command; repeated package values follow standard npm metadata. |
