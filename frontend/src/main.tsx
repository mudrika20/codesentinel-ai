import { lazy, Suspense, useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { probeBackend, type Connection } from './connection';
import { pulls, repositories, type ReviewState } from './fixtures';
import './styles.css';
import { Workspace } from './Workspace';
import { RecoverableView } from './RecoverableView';

const ReviewStudio = lazy(() => import('./reviews/ReviewStudio').then(module => ({ default: module.ReviewStudio })));

const base = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const offlineOnly = import.meta.env.VITE_OFFLINE_ONLY === 'true';
const labels: Record<ReviewState, string> = {
  pending: 'Pending', in_progress: 'In progress', completed: 'Completed', failed: 'Failed',
};

function BackendConnection() {
  const [state, setState] = useState<Connection>('checking');
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 5000);
    probeBackend(base, controller.signal)
      .then(() => { if (active) setState('reachable'); })
      .catch(() => { if (active) setState('unavailable'); })
      .finally(() => window.clearTimeout(timeout));
    return () => { active = false; window.clearTimeout(timeout); controller.abort(); };
  }, [attempt]);
  const description = {
    checking: 'Checking connection…', reachable: 'Backend docs reachable',
    unavailable: 'Connection unavailable. Check the API address, server and CORS settings.',
  };
  return <aside aria-label="Backend connection">
    <strong>Local backend</strong>
    <p role="status">{description[state]}</p>
    <code>{base}</code>
    <button disabled={state === 'checking'} onClick={() => {
      setState('checking');
      setAttempt(value => value + 1);
    }}>Check connection</button>
  </aside>;
}

function App() {
  const [page, setPage] = useState(() => location.hash.slice(1));
  useEffect(() => {
    const navigate = () => setPage(location.hash.slice(1));
    window.addEventListener('hashchange', navigate);
    return () => window.removeEventListener('hashchange', navigate);
  }, []);
  const live = !offlineOnly && (!page || ['repositories','workspace'].includes(page));
  const reviews = page === 'review-demo' || (offlineOnly && (!page || ['repositories', 'workspace'].includes(page)));
  const showPulls = page === 'pulls' || page.startsWith('pulls/');
  const selected = repositories.find(repo => page === 'pulls/' + repo.id);
  const visible = selected ? pulls.filter(pr => pr.repository === selected.id) : pulls;
  return <>
    <a className="skip" href="#content" onClick={event => {
      event.preventDefault(); document.getElementById('content')?.focus();
    }}>Skip to content</a>
    <header><strong>CodeSentinel AI</strong><span>Local workspace · frontend preview</span></header>
    <div className="layout">
      <div className="rail"><nav aria-label="Workspace">
        {!offlineOnly && <a href="#workspace" aria-current={live ? 'page' : undefined}>GitHub workspace</a>}
        <a href="#review-demo" aria-current={reviews ? 'page' : undefined}>Review demo</a>
        <a href="#offline-repositories" aria-current={!showPulls && !live && !reviews ? 'page' : undefined}>Offline repositories</a>
        <a href="#pulls" aria-current={showPulls ? 'page' : undefined}>Offline pull requests</a>
      </nav>{offlineOnly ? <aside aria-label="Offline mode"><strong>Offline demo</strong>
        <p>Synthetic data stays in this browser. GitHub access and publication are disabled.</p></aside> : <BackendConnection />}</div>
      <main id="content" tabIndex={-1}>
        <RecoverableView key={page}><Suspense fallback={<p role="status">Loading workspace…</p>}>
        {reviews ? <ReviewStudio /> : live ? <Workspace /> : <><p className="label">Synthetic demo data</p>
        <h1>{showPulls ? 'Pull requests' : 'Repositories'}</h1>
        {showPulls ? <>
          <p>{selected?.name ?? 'All demo repositories'}</p>
          {visible.length ? <ul>{visible.map(pr => <li key={pr.repository + pr.number}>
            <div><small>{repositories.find(repo => repo.id === pr.repository)?.name} · #{pr.number}</small>
              <strong>{pr.title}</strong></div>
            <span className={'badge ' + pr.state}>{labels[pr.state]}</span>
          </li>)}</ul> : <p className="empty">No pull requests in this demo repository.</p>}
        </> : <ul>{repositories.map(repo => <li key={repo.id}>
          <a href={'#pulls/' + repo.id}>{repo.name}</a>
          <span>{pulls.filter(pr => pr.repository === repo.id).length} pull requests</span>
        </li>)}</ul>}</>}
        </Suspense></RecoverableView>
      </main>
    </div>
  </>;
}

const root = document.getElementById('root');
if (!root) throw new Error('Missing application root');
createRoot(root).render(<App />);
