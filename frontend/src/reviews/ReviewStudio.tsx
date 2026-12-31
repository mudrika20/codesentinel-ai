import { useMemo, useState } from 'react';
import { demoReviews } from './demo';
import { ReviewPanel } from './ReviewPanel';
import { explainReviewError, type PullContext, type Scenario } from './types';

export const demoPull: PullContext = {
  id: 'atlas-pr-42', repository: 'example/atlas-ui', number: 42,
  title: 'Handle empty search results', head_sha: 'a'.repeat(40),
};
const scenarios: Record<Scenario, string> = {
  normal: 'Completed review', progress: 'Queued → running → completed', failed: 'Failed reviewer',
  empty: 'No findings', stale: 'New commit / stale review', partial: 'Partial publication failure',
  quota: 'Quota exhausted', denied: 'Permission denied', expired: 'Expired session',
  outage: 'Service outage', unsafe: 'Untrusted text rendering',
};
export function ReviewStudio() {
  const [scenario, setScenario] = useState<Scenario>('normal');
  const [version, reset] = useState(0);
  const [notice, setNotice] = useState('');
  const source = useMemo(() => demoReviews(demoPull, scenario, { storage: {
    getItem: key => sessionStorage.getItem(key), setItem: (key, value) => sessionStorage.setItem(key, value),
    removeItem: key => sessionStorage.removeItem(key),
  } }), [scenario]);
  return <>
    <p className="label">Phases 3–5 · interactive frontend preview</p>
    <h1>From change<br />{' '}to clear feedback.</h1>
    <p className="intro">Follow a review, inspect findings, and approve exactly what would be shared. This demo stays in your browser.</p>
    <div className="demo-controls"><label>Review scenario <select value={scenario} onChange={event => {
      setScenario(event.target.value as Scenario); setNotice('');
    }}>{Object.entries(scenarios).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
      <button onClick={() => { try { source.reset(); reset(value => value + 1); setNotice(''); }
        catch (error) { setNotice(explainReviewError(error)); } }}>Reset this demo</button></div>
    {notice && <p role="alert">{notice}</p>}
    <ReviewPanel key={`${scenario}-${version}`} source={source} pull={demoPull} />
  </>;
}
