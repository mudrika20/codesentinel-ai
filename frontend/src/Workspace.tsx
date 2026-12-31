import { LiveWorkspace } from './LiveWorkspace';
import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { AccessError, offlineAccess, type Scenario, type WorkspaceAccess } from './access';
import type { DemoPullRequest, DemoRepository } from './fixtures';
import { demoReviews } from './reviews/demo';

const ReviewPanel = lazy(() => import('./reviews/ReviewPanel').then(module => ({ default: module.ReviewPanel })));

function DemoPullReview({ pull, repository }: { pull: DemoPullRequest; repository: DemoRepository }) {
  const context = useMemo(() => ({ id: `${repository.id}-pr-${pull.number}`, repository: repository.name,
    number: pull.number, title: pull.title, head_sha: 'a'.repeat(40) }), [pull, repository]);
  const source = useMemo(() => demoReviews(context, 'normal', { storage: {
    getItem: key => sessionStorage.getItem(key), setItem: (key, value) => sessionStorage.setItem(key, value),
    removeItem: key => sessionStorage.removeItem(key),
  } }), [context]);
  return <Suspense fallback={<p role="status">Loading review…</p>}><ReviewPanel pull={context} source={source} /></Suspense>;
}

type View =
  | { kind: 'loading' | 'signed-out' | 'expired' | 'denied' | 'limited' | 'error' }
  | { kind: 'repositories'; items: DemoRepository[] }
  | { kind: 'pulls'; items: DemoPullRequest[] };

function Browser({ access }: { access: WorkspaceAccess }) {
  const [view, setView] = useState<View>({ kind: 'loading' });
  const [repository, setRepository] = useState<DemoRepository | null>(null);
  const [selected, setSelected] = useState<DemoPullRequest | null>(null);
  const [revision, refresh] = useState(0);
  useEffect(() => {
    let current = true;
    async function load(): Promise<View> {
      if (!await access.session()) return { kind: 'signed-out' };
      return repository ? { kind: 'pulls', items: await access.pullRequests(repository.id) }
        : { kind: 'repositories', items: await access.repositories() };
    }
    load().then(next => { if (current) setView(next); }).catch(error => {
      if (current) setView({ kind: error instanceof AccessError ? error.kind : 'error' });
    });
    return () => { current = false; };
  }, [access, repository, revision]);

  async function account(action: 'signIn' | 'signOut') {
    setView({ kind: 'loading' });
    setSelected(null);
    try {
      await access[action]();
      setRepository(null);
      refresh(value => value + 1);
    } catch { setView({ kind: 'error' }); }
  }
  if (view.kind === 'loading') return <p role="status">Loading workspace…</p>;
  if (view.kind === 'signed-out' || view.kind === 'expired') return <section>
    <h2>{view.kind === 'expired' ? 'Your session expired' : 'Signed out'}</h2>
    <button onClick={() => void account('signIn')}>Start demo session</button>
  </section>;
  return <section>
    <button onClick={() => void account('signOut')}>Sign out of demo</button>
    {view.kind === 'repositories' && <><h2>Connected repositories</h2>
      {view.items.length ? <ul>{view.items.map(item => <li key={item.id}>
        <button onClick={() => { setView({kind:'loading'}); setRepository(item); }}>{item.name}</button>
      </li>)}</ul> : <p>No installation found. Install the CodeSentinel GitHub App on the account that owns the repository and select the repositories to share.</p>}</>}
    {view.kind === 'pulls' && <><h2>{repository?.name}</h2>
      <button onClick={() => { setSelected(null); setView({kind:'loading'}); setRepository(null); }}>Back to repositories</button>
      {selected ? <article><h3>#{selected.number} · {selected.title}</h3>
        <p>Demo review status: {selected.state.replace('_', ' ')}</p>
        <button onClick={() => setSelected(null)}>Back to pull requests</button>
        {repository && <DemoPullReview key={`${repository.id}-${selected.number}`} pull={selected} repository={repository} />}</article>
        : view.items.length ? <ul>{view.items.map(pr => <li key={pr.number}>
          <button onClick={() => setSelected(pr)}>#{pr.number} · {pr.title}</button>
        </li>)}</ul> : <p>No pull requests in this repository.</p>}</>}
    {view.kind === 'denied' && <p role="alert">Permission denied. Check the installation’s selected repositories and your GitHub access.</p>}
    {view.kind === 'limited' && <p role="alert">Request limit reached. Wait for the limit to reset before retrying.</p>}
    {view.kind === 'error' && <p role="alert">Could not load the workspace.</p>}
    {['error', 'denied', 'limited'].includes(view.kind) && <button onClick={() => {
      setView({kind:'loading'}); refresh(value => value + 1);
    }}>Retry</button>}
  </section>;
}

const scenarios: Record<Scenario, string> = {
  normal: 'Standard workspace', empty: 'No installation', expired: 'Expired session',
  denied: 'Permission denied', limited: 'Rate limited',
};
const demos = Object.fromEntries(Object.keys(scenarios).map(key => [key, offlineAccess(key as Scenario)]));

export function Workspace() {
  const [demo, setDemo] = useState(false);
  const [scenario, setScenario] = useState<Scenario>('normal');
  return <><h1>GitHub workspace</h1>
    {demo ? <>
      <p className="label">Offline demo · synthetic account and repositories</p>
      <button onClick={() => setDemo(false)}>Return to live workspace</button>
      <p><label>Demo scenario <select value={scenario} onChange={event => setScenario(event.target.value as Scenario)}>
        {Object.entries(scenarios).map(([key, label]) => <option value={key} key={key}>{label}</option>)}
      </select></label></p>
      <Browser key={scenario} access={demos[scenario]} />
    </> : <><LiveWorkspace />
      <button onClick={() => setDemo(true)}>Open offline demo</button>
    </>}
  </>;
}
