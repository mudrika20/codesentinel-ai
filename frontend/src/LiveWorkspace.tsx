import { useEffect, useRef, useState } from 'react';
import { HttpError, liveClient, type Pull, type Session } from './live';
import { LiveReviews } from './reviews/LiveReviews';

const api = liveClient(import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000');
type Context = { id: string; name: string };
type Row = Context & { pull?: Pull };
type Page = { rows: Row[]; next: string | null };
type Location = { installation?: Context; repository?: Context; history: (string | null)[] };
const start: Location = { history: [null] };

function explain(error: unknown) {
  if (error instanceof HttpError) {
    if (error.status === 403) return 'Access denied. Check your GitHub permissions and installation selection.';
    if (error.status === 429) return 'GitHub request limit reached. Retry after ' + (error.retryAfter ? error.retryAfter + ' seconds.' : 'the limit resets.');
    if (error.status === 404) return 'Live GitHub access is unavailable. Check the backend live-mode configuration.';
  }
  return 'Could not load the live workspace. Check the connection and retry.';
}

export function LiveWorkspace() {
  const [session, setSession] = useState<Session | null>(null);
  const [location, setLocation] = useState(start);
  const [page, setPage] = useState<Page | null>(null);
  const [selection, select] = useState<Pull | null>(null);
  const [notice, setNotice] = useState('');
  const [signedOut, setSignedOut] = useState(false);
  const [version, reload] = useState(0);
  const [loggingOut, setLoggingOut] = useState(false);
  const wasSignedIn = useRef(false);
  const mutation = useRef<AbortController | null>(null);

  function clearAccount(message: string) {
    setSession(null); setLocation(start); setPage(null); select(null);
    setSignedOut(true); setNotice(message); wasSignedIn.current = false;
  }
  useEffect(() => () => mutation.current?.abort(), []);
  useEffect(() => {
    if (signedOut || loggingOut) return;
    const controller = new AbortController();
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(12000)]);
    async function load() {
      const current = await api.session(signal);
      if (signal.aborted) return;
      setSession(current); wasSignedIn.current = true;
      const cursor = location.history.at(-1) ?? null;
      let result: Page;
      if (location.repository) {
        const data = await api.pulls(location.repository.id, cursor, signal);
        result = { rows: data.items.map(pull => ({id:pull.id,name:'#' + pull.number + ' · ' + pull.title,pull})), next:data.next_cursor };
      } else if (location.installation) {
        const data = await api.repositories(location.installation.id, cursor, signal);
        result = { rows:data.items.map(item => ({id:item.id,name:item.full_name})), next:data.next_cursor };
      } else {
        const data = await api.installations(cursor, signal);
        result = { rows:data.items.map(item => ({id:item.id,name:item.account_login})), next:data.next_cursor };
      }
      if (!signal.aborted) setPage(result);
    }
    load().catch(error => {
      if (controller.signal.aborted) return;
      if (error instanceof HttpError && error.status === 401) clearAccount(wasSignedIn.current ? 'Your session expired.' : 'Signed out.');
      else { setPage(null); select(null); setNotice(explain(error)); }
    });
    return () => controller.abort();
  }, [location, version, signedOut, loggingOut]);

  useEffect(() => {
    if (!session) return;
    const expiry = Date.parse(session.expires_at);
    const check = () => { if (Date.now() >= expiry) clearAccount('Your session expired.'); };
    const timer = window.setInterval(check, 1000);
    window.addEventListener('focus',check);
    check();
    return () => { window.clearInterval(timer); window.removeEventListener('focus',check); };
  }, [session]);

  function navigate(next: Location) {
    setPage(null); select(null); setNotice(''); setLocation(next); reload(v => v + 1);
  }
  async function logout() {
    if (!session || mutation.current) return;
    const controller = new AbortController();
    mutation.current = controller; setLoggingOut(true); setPage(null); select(null); setNotice('');
    try {
      await api.logout(session.csrf_token, AbortSignal.any([controller.signal, AbortSignal.timeout(12000)]));
      if (!controller.signal.aborted) clearAccount('Signed out.');
    } catch (error) {
      if (!controller.signal.aborted) {
        if (error instanceof HttpError && error.status === 401) clearAccount('Your session expired.');
        else setNotice('Sign-out could not be confirmed. Retry sign-out.');
      }
    } finally {
      mutation.current = null;
      if (!controller.signal.aborted) setLoggingOut(false);
    }
  }
  if (signedOut) return <section><p role="status">{notice}</p><a href={api.login}>Sign in with GitHub</a></section>;
  return <section aria-label="Live GitHub account">
    {session && <p>Signed in as <strong>{session.user.login}</strong>{' '}
      <button disabled={loggingOut} onClick={() => void logout()}>Sign out</button></p>}
    {notice && <p role="alert">{notice} <button onClick={() => navigate(start)}>Retry from installations</button></p>}
    {location.installation && <button onClick={() => navigate(start)}>Back to installations</button>}
    {location.repository && <button onClick={() => navigate({installation:location.installation,history:[null]})}>Back to repositories</button>}
    {!notice && !page && <p role="status">{loggingOut ? 'Signing out…' : 'Loading live workspace…'}</p>}
    {page && <><h2>{location.repository?.name ?? location.installation?.name ?? 'GitHub App installations'}</h2>
      {selection ? <article><h3>#{selection.number} · {selection.title}</h3><p>{selection.state} · Commit <code>{selection.head_sha}</code></p>
        <LiveReviews key={selection.id} pull={{ id: selection.id, repository: location.repository?.name ?? 'Selected repository',
          number: selection.number, title: selection.title, head_sha: selection.head_sha }} />
        <button onClick={() => select(null)}>Back to pull requests</button></article> : <>
        {page.rows.length ? <ul>{page.rows.map(row => <li key={row.id}><button onClick={() => {
          if (row.pull) select(row.pull);
          else if (location.installation) navigate({installation:location.installation,repository:row,history:[null]});
          else navigate({installation:row,history:[null]});
        }}>{row.name}</button></li>)}</ul> : <p>{location.repository ? 'No open pull requests.' : location.installation
          ? 'No accessible repositories. In GitHub installation settings, select the repositories to share.'
          : 'No installations found. Ask the account owner to install the configured CodeSentinel GitHub App and select the repositories to share.'}</p>}
        {location.history.length > 1 && <button onClick={() => navigate({...location,history:location.history.slice(0,-1)})}>Previous page</button>}
        {page.next && <button onClick={() => navigate({...location,history:[...location.history,page.next]})}>Next page</button>}
      </>}
    </>}
  </section>;
}
