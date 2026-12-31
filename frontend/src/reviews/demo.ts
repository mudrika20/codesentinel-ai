import { z } from 'zod';
import {
  ReviewError, canPublish, publishedIds, reviewSchema, terminal, type PublishInput, type Publication,
  type PullContext, type Review, type ReviewSource, type Scenario,
} from './types';

const savedSchema = z.object({
  reviews: reviewSchema.array(), receipts: z.record(z.string(), z.object({
    fingerprint: z.string(), result: z.object({ review_id: z.string(), reviewed_sha: z.string(),
      outcomes: z.array(z.object({ finding_id: z.string(), status: z.enum(['published', 'already_published', 'failed']), message: z.string() })) }),
  })),
});
type Store = z.infer<typeof savedSchema>;
interface Options { storage: Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>; now?: () => number }
const prefix = 'codesentinel.review-demo.v1:';

function seed(pull: PullContext, scenario: Scenario, now: number): Store {
  const created = new Date(now).toISOString();
  const reviewed = scenario === 'stale' ? 'b'.repeat(40) : pull.head_sha;
  const review: Review = {
    id: `demo-${pull.id}-${scenario}`, pr_id: pull.id,
    state: scenario === 'progress' ? 'pending' : scenario === 'failed' ? 'failed' : 'completed',
    reviewed_sha: reviewed, head_sha: pull.head_sha, provider_mode: 'mock',
    created_at: created, updated_at: created, summary: 'Synthetic review of empty-result handling and keyboard feedback.',
    failure: scenario === 'failed' ? 'The mock reviewer stopped before producing results. No comments were created.' : null,
    findings: ['empty', 'failed', 'progress'].includes(scenario) ? [] : [
      { id: 'empty-state', severity: 'warning', path: 'src/search.ts', line: 12,
        message: 'Handle the empty input case before reading the first result.', suggestion: 'Return an empty-state value when results.length is zero.' },
      { id: 'keyboard', severity: 'info', path: 'src/SearchPanel.tsx', line: 38,
        message: 'Announce updated search results to keyboard and screen-reader users.', suggestion: 'Use a polite status announcement after the result count changes.' },
      ...(scenario === 'unsafe' ? [{ id: 'untrusted', severity: 'error' as const, path: '<img src=x onerror=alert(1)>.ts', line: 1,
        message: '<script>alert("untrusted model output")</script>', suggestion: '[Unsafe link](javascript:alert(1)) is displayed as text.' }] : []),
    ],
    publication: [], can_publish: true, next_poll_ms: 1000,
  };
  const older: Review = { ...review, id: `${review.id}-previous`, state: 'completed', reviewed_sha: 'c'.repeat(40),
    created_at: new Date(now - 86400000).toISOString(), updated_at: new Date(now - 86400000).toISOString(),
    summary: 'Earlier synthetic review of the previous commit.', findings: [], publication: [] };
  return { reviews: [review, older], receipts: {} };
}

export function demoReviews(pull: PullContext, scenario: Scenario, options: Options): ReviewSource & { reset(): void } {
  const key = prefix + pull.id + ':' + scenario;
  const clock = options.now ?? Date.now;
  const write = (store: Store) => {
    try { options.storage.setItem(key, JSON.stringify(store)); }
    catch { throw new ReviewError('demo_storage_unavailable', 503); }
  };
  const load = (): Store => {
    let text: string | null;
    try { text = options.storage.getItem(key); }
    catch { throw new ReviewError('demo_storage_unavailable', 503); }
    if (text === null) { const store = seed(pull, scenario, clock()); write(store); return store; }
    try { return savedSchema.parse(JSON.parse(text)); }
    catch { throw new ReviewError('demo_storage_invalid', 503); }
  };
  const check = (signal: AbortSignal) => {
    signal.throwIfAborted();
    if (scenario === 'quota') throw new ReviewError('quota_exhausted', 429, 60000);
    if (scenario === 'denied') throw new ReviewError('permission_denied', 403);
    if (scenario === 'expired') throw new ReviewError('session_expired', 401);
    if (scenario === 'outage') throw new ReviewError('service_unavailable', 503);
  };
  const find = (store: Store, id: string) => {
    const review = store.reviews.find(item => item.id === id && item.pr_id === pull.id);
    if (!review) throw new ReviewError('review_not_found', 404);
    return review;
  };
  return {
    mode: 'demo',
    async history(prId, cursor, signal) {
      check(signal);
      if (prId !== pull.id || cursor !== null) throw new ReviewError('review_not_found', 404);
      return { items: load().reviews, next_cursor: null };
    },
    async read(id, signal) {
      check(signal);
      const store = load();
      const review = find(store, id);
      if (scenario === 'progress' && review.id === store.reviews[0].id && !terminal(review)) {
        const elapsed = clock() - Date.parse(review.created_at);
        review.state = elapsed < 2000 ? 'pending' : elapsed < 4500 ? 'in_progress' : 'completed';
        review.updated_at = new Date(clock()).toISOString();
        if (review.state === 'completed') review.findings = seed(pull, 'normal', clock()).reviews[0].findings;
        write(store);
      }
      return structuredClone(review);
    },
    async publish(id, input: PublishInput, requestKey, _csrf, signal): Promise<Publication> {
      check(signal);
      const store = load();
      const review = find(store, id);
      if (!canPublish(review) || input.expected_head_sha !== review.head_sha) throw new ReviewError('stale_review', 409);
      const ids = input.approved_finding_ids;
      if (!ids.length || new Set(ids).size !== ids.length || ids.some(id => !review.findings.some(item => item.id === id))) {
        throw new ReviewError('invalid_selection', 400);
      }
      const fingerprint = JSON.stringify([id, input.expected_head_sha, [...ids].sort()]);
      const receipt = store.receipts[requestKey];
      if (receipt) {
        if (receipt.fingerprint !== fingerprint) throw new ReviewError('idempotency_conflict', 409);
        return structuredClone(receipt.result);
      }
      const published = publishedIds(review);
      const outcomes: Publication['outcomes'] = ids.map(finding_id => ({
        finding_id, status: published.has(finding_id) ? 'already_published' :
          scenario === 'partial' && finding_id === 'keyboard' ? 'failed' : 'published',
        message: scenario === 'partial' && finding_id === 'keyboard' ? 'Simulated permission failure. Nothing was posted to GitHub.' : 'Simulated only; no GitHub comment was created.',
      }));
      const result: Publication = { review_id: id, reviewed_sha: review.reviewed_sha, outcomes };
      review.publication = [...review.publication.filter(item => !ids.includes(item.finding_id)), ...outcomes];
      store.receipts[requestKey] = { fingerprint, result };
      write(store);
      return structuredClone(result);
    },
    reset() {
      try { options.storage.removeItem(key); }
      catch { throw new ReviewError('demo_storage_unavailable', 503); }
    },
  };
}
