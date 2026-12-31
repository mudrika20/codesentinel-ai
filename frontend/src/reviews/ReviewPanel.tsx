import { useEffect, useId, useRef, useState } from 'react';
import { Confirmation } from './Confirmation';
import { pollReview } from './polling';
import {
  ReviewError, canPublish, explainReviewError, isStale, publicationSchema, publishedIds,
  type Publication, type PullContext, type Review, type ReviewSource,
} from './types';

interface Props { pull: PullContext; source: ReviewSource; csrf?: string; sessionExpired?(): void }
const labels = { pending: 'Queued', in_progress: 'In progress', completed: 'Completed', failed: 'Failed' };
const date = (value: string) => new Intl.DateTimeFormat('en', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value));

export function ReviewPanel({ pull, source, csrf = '', sessionExpired }: Props) {
  const fieldId = useId();
  const [history, setHistory] = useState<Review[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState('');
  const [cursors, setCursors] = useState<(string | null)[]>([null]);
  const [next, setNext] = useState<string | null>(null);
  const [reviewId, setReviewId] = useState('');
  const [review, setReview] = useState<Review | null>(null);
  const [notice, setNotice] = useState('');
  const [revision, refresh] = useState(0);
  const [selected, select] = useState<string[]>([]);
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [confirmation, setConfirmation] = useState<string[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Publication | null>(null);
  const [retryAt, setRetryAt] = useState(0);
  const [clock, setClock] = useState(Date.now());
  const mutation = useRef<AbortController | null>(null);
  const requestKeys = useRef(new Map<string, string>());
  const trigger = useRef<HTMLButtonElement>(null);
  const onExpired = useRef(sessionExpired);
  onExpired.current = sessionExpired;
  const cursor = cursors.at(-1) ?? null;
  const remaining = Math.max(0, Math.ceil((retryAt - clock) / 1000));

  function report(error: unknown) {
    setNotice(explainReviewError(error));
    if (error instanceof ReviewError && error.status === 429) {
      setRetryAt(Date.now() + Math.max(1000, error.retryAfterMs || 60000));
      setClock(Date.now());
    }
    if (error instanceof ReviewError && error.status === 401) onExpired.current?.();
  }
  useEffect(() => {
    if (!retryAt) return;
    const timer = window.setInterval(() => {
      setClock(Date.now());
      if (Date.now() >= retryAt) setRetryAt(0);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [retryAt]);
  useEffect(() => {
    const controller = new AbortController();
    setHistoryLoading(true); setHistoryError('');
    source.history(pull.id, cursor, controller.signal).then(page => {
      if (controller.signal.aborted) return;
      if (page.items.some(item => item.pr_id !== pull.id)) throw new ReviewError('review_scope_mismatch', 502);
      setHistory(page.items); setNext(page.next_cursor);
      setReviewId(current => page.items.some(item => item.id === current) ? current : page.items[0]?.id ?? '');
    }).catch(error => {
      if (!controller.signal.aborted) { setHistoryError(explainReviewError(error)); report(error); }
    }).finally(() => { if (!controller.signal.aborted) setHistoryLoading(false); });
    return () => controller.abort();
  }, [pull.id, source, cursor, revision]);

  useEffect(() => {
    if (!reviewId) { setReview(null); return; }
    const controller = new AbortController();
    setReview(null); select([]); setResult(null); setNotice(''); setConfirmation(null);
    void pollReview({ source, reviewId, signal: controller.signal,
      visible: () => !document.hidden,
      update: snapshot => {
        if (snapshot.pr_id !== pull.id || snapshot.id !== reviewId) throw new ReviewError('review_scope_mismatch', 502);
        setReview(snapshot); setNotice('');
        setHistory(previous => previous.map(item => item.id === snapshot.id ? snapshot : item));
      }, error: report,
    }).catch(error => { if (!controller.signal.aborted) report(error); });
    return () => { controller.abort(); mutation.current?.abort(); mutation.current = null; };
  }, [pull.id, reviewId, source, revision]);

  const published = review ? publishedIds(review) : new Set<string>();
  const eligible = !!review && canPublish(review) && remaining === 0;
  const findings = review?.findings.filter(item => (filter === 'all' || item.severity === filter) &&
    `${item.path} ${item.message}`.toLowerCase().includes(search.toLowerCase())) ?? [];
  function closeConfirmation() {
    setConfirmation(null);
    requestAnimationFrame(() => trigger.current?.focus());
  }
  async function publish() {
    if (!review || !confirmation || mutation.current) return;
    const controller = new AbortController();
    mutation.current = controller; setBusy(true); setNotice('');
    const ids = [...confirmation];
    const input = { expected_head_sha: review.head_sha, approved_finding_ids: ids };
    let submitted = false;
    const fingerprint = JSON.stringify([review.id, input.expected_head_sha, [...ids].sort()]);
    let key = requestKeys.current.get(fingerprint);
    if (!key) { key = crypto.randomUUID(); requestKeys.current.set(fingerprint, key); }
    try {
      const fresh = await source.read(review.id, controller.signal);
      if (controller.signal.aborted) return;
      if (fresh.pr_id !== pull.id || fresh.id !== review.id || fresh.head_sha !== review.head_sha || isStale(fresh)) {
        if (fresh.id === review.id && fresh.pr_id === pull.id) setReview(fresh);
        throw new ReviewError('stale_review', 409);
      }
      if (!fresh.can_publish) throw new ReviewError('permission_denied', 403);
      if (!canPublish(fresh)) throw new ReviewError('review_not_ready', 409);
      submitted = true;
      const publication = publicationSchema.parse(await source.publish(review.id, input, key, csrf, controller.signal));
      if (controller.signal.aborted) return;
      const returned = publication.outcomes.map(item => item.finding_id);
      if (publication.review_id !== review.id || publication.reviewed_sha !== review.reviewed_sha ||
          returned.length !== ids.length || new Set(returned).size !== ids.length || returned.some(id => !ids.includes(id))) {
        throw new ReviewError('invalid_publication_response', 502);
      }
      setResult(publication);
      requestKeys.current.delete(fingerprint);
      setReview({ ...fresh, publication: [...fresh.publication.filter(item => !ids.includes(item.finding_id)), ...publication.outcomes] });
      select(publication.outcomes.filter(item => item.status === 'failed').map(item => item.finding_id));
    } catch (error) {
      if (!controller.signal.aborted) {
        report(error);
        if (submitted && (!(error instanceof ReviewError) || error.status >= 500)) {
          setNotice('Publication could not be confirmed. Refresh this review to check recorded outcomes before retrying.');
        }
      }
    }
    finally {
      if (!controller.signal.aborted) { setBusy(false); closeConfirmation(); }
      if (mutation.current === controller) mutation.current = null;
    }
  }

  return <section className="review-workspace" aria-label="Pull request reviews">
    <div className="section-heading"><div><p className="label">{source.mode === 'demo' ? 'Offline review simulation' : 'Repository review'}</p>
      <h2>Review workspace</h2><p>{pull.repository} · PR #{pull.number} · {pull.title}</p></div>
      <button disabled={busy || remaining > 0} onClick={() => refresh(value => value + 1)}>Refresh reviews</button></div>
    {source.mode === 'demo' && <p className="callout">Synthetic findings and simulated publication. Nothing here creates a GitHub comment or calls an AI provider.</p>}
    {notice && <div className="notice error" role="alert"><p>{notice}</p>
      {remaining > 0 && <p>Retry available in {remaining} seconds.</p>}
      <button disabled={remaining > 0 || busy} onClick={() => refresh(value => value + 1)}>Retry review request</button></div>}
    <div className="review-layout"><section className="history-panel" aria-labelledby="review-history-heading">
      <h3 id="review-history-heading">Review history</h3>
      {historyLoading && <p role="status">Loading history…</p>}
      {!historyLoading && !history.length && !historyError && <p>No reviews yet. A review will appear after the review service processes this pull request.</p>}
      <ol className="history-list">{history.map(item => <li key={item.id}>
        <button disabled={busy} aria-pressed={item.id === reviewId} onClick={() => setReviewId(item.id)}>
          <span className={'badge ' + item.state}>{labels[item.state]}</span>
          <strong>{date(item.created_at)}</strong><code>{item.reviewed_sha.slice(0, 8)}</code>
        </button></li>)}</ol>
      <div className="actions">{cursors.length > 1 && <button disabled={busy} onClick={() => setCursors(value => value.slice(0, -1))}>Previous reviews</button>}
        {next && <button disabled={busy} onClick={() => setCursors(value => [...value, next])}>Older reviews</button>}</div>
    </section>
    <section className="review-detail" aria-labelledby="review-detail-heading"><h3 id="review-detail-heading">Findings and publication</h3>
      {reviewId && !review && !notice && <p role="status">Loading review…</p>}
      {!reviewId && !historyLoading && <p>Select a review when it becomes available.</p>}
      {review && <>
        <div className="review-status" role="status"><span className={'badge ' + review.state}>{labels[review.state]}</span>
          <span>{review.provider_mode === 'mock' ? 'Mock reviewer' : 'AI review provider'}</span>
          <span>Updated {date(review.updated_at)}</span></div>
        <dl className="review-metadata"><dt>Reviewed commit</dt><dd><code>{review.reviewed_sha}</code></dd>
          <dt>Current commit</dt><dd><code>{review.head_sha}</code></dd></dl>
        {isStale(review) && <p className="notice error" role="alert">This review is for an older commit. Publication is blocked. Select a current review.</p>}
        {review.state === 'failed' ? <p className="notice error" role="alert">{review.failure || 'The reviewer failed before completing this review.'}</p> :
          review.state !== 'completed' ? <p>Review work is running in the background. This page refreshes while visible and stops when the review finishes.</p> : <p>{review.summary}</p>}
        {review.state === 'completed' && <>
          <div className="finding-filters"><div className="filter-field"><label htmlFor={`${fieldId}-severity`}>Severity</label>
            <select id={`${fieldId}-severity`} value={filter} onChange={event => setFilter(event.target.value)}>
            <option value="all">All severities</option><option value="error">Error</option><option value="warning">Warning</option><option value="info">Info</option>
          </select></div><label>Find in findings <input type="search" value={search} onChange={event => setSearch(event.target.value)} placeholder="File or message" /></label></div>
          {!review.findings.length ? <p className="empty">Review completed with no findings. No comments need approval.</p> :
            !findings.length ? <p>No findings match these filters.</p> : <>
              <button disabled={!eligible || busy} onClick={() => select(previous => [...new Set([...previous, ...findings.filter(item => !published.has(item.id)).map(item => item.id)])])}>Select visible findings</button>
              <ul className="finding-list">{findings.map(item => <li key={item.id} className="finding-card">
                <div className="finding-heading"><label><input type="checkbox" checked={selected.includes(item.id)}
                  disabled={!eligible || busy || published.has(item.id)} onChange={event => select(previous => event.target.checked ? [...previous, item.id] : previous.filter(id => id !== item.id))} />
                  Select finding in <code>{item.path}:{item.line}</code></label><span className={'severity ' + item.severity}>{item.severity}</span></div>
                <p>{item.message}</p>{item.suggestion && <pre className="suggestion">{item.suggestion}</pre>}
                {published.has(item.id) && <p>{source.mode === 'demo' ? 'Simulated publication recorded' : 'Publication recorded'}</p>}
              </li>)}</ul>
            </>}
          {!review.can_publish && <p role="status">Publication is unavailable for your current permissions.</p>}
          <div className="approval-bar"><span>{selected.length} selected across all filters</span>
            <button disabled={!selected.length || busy} onClick={() => select([])}>Clear selection</button>
            <button ref={trigger} className="primary" disabled={!eligible || !selected.length || busy}
              onClick={() => setConfirmation([...selected])}>Review selected comments</button></div>
        </>}
      </>}
      {result && <section className="publication-result" aria-label="Publication outcomes" aria-live="polite">
        <h4>{source.mode === 'demo' ? 'Simulated publication outcomes' : 'Publication outcomes'}</h4>
        <ul>{result.outcomes.map(item => <li key={item.finding_id}><strong>{item.finding_id}: {item.status.replaceAll('_', ' ')}</strong><p>{item.message}</p></li>)}</ul>
      </section>}
    </section></div>
    {confirmation && review && <Confirmation pull={pull} sha={review.reviewed_sha}
      findings={review.findings.filter(item => confirmation.includes(item.id))} demo={source.mode === 'demo'}
      mock={review.provider_mode === 'mock'} busy={busy} cancel={closeConfirmation} confirm={() => void publish()} />}
  </section>;
}
