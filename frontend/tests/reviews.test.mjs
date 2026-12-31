import assert from 'node:assert/strict';
import test from 'node:test';
import { createServer } from 'vite';

test('review demo behavior, persistence and publication safety', async t => {
  const server = await createServer({ optimizeDeps: { noDiscovery: true, include: [] }, server: { middlewareMode: true, hmr: false }, appType: 'custom' });
  t.after(() => server.close());
  const { demoReviews } = await server.ssrLoadModule('/src/reviews/demo.ts');
  const { canPublish, reviewSchema } = await server.ssrLoadModule('/src/reviews/types.ts');
  const pull = { id: 'pr-one', repository: 'example/repo', number: 1, title: 'Synthetic test', head_sha: 'a'.repeat(40) };
  const controller = new AbortController();
  const signal = controller.signal;
  function fixture(scenario = 'normal') {
    const values = new Map(); let now = 100000000;
    const storage = { getItem: key => values.get(key) ?? null, setItem: (key, value) => values.set(key, value), removeItem: key => values.delete(key) };
    const source = demoReviews(pull, scenario, { storage, now: () => now });
    return { source, values, storage, tick: value => { now += value; } };
  }
  const input = ids => ({ expected_head_sha: pull.head_sha, approved_finding_ids: ids });

  await t.test('history is scoped, immutable to callers, and persists across adapters', async () => {
    const f = fixture();
    const history = await f.source.history(pull.id, null, signal);
    assert.equal(history.items.length, 2);
    assert.equal(history.items[0].provider_mode, 'mock');
    const id = history.items[0].id;
    const changed = await f.source.read(id, signal); changed.summary = 'client change';
    assert.notEqual((await f.source.read(id, signal)).summary, 'client change');
    const reopened = demoReviews(pull, 'normal', { storage: f.storage });
    assert.equal((await reopened.read(id, signal)).id, id);
    await assert.rejects(f.source.history('another-pr', null, signal), { status: 404 });
    await assert.rejects(f.source.read('unknown', signal), { status: 404 });
  });
  await t.test('queued review progresses and terminal state does not regress', async () => {
    const f = fixture('progress');
    const id = (await f.source.history(pull.id, null, signal)).items[0].id;
    assert.equal((await f.source.read(id, signal)).state, 'pending');
    f.tick(2500); assert.equal((await f.source.read(id, signal)).state, 'in_progress');
    f.tick(2500); assert.equal((await f.source.read(id, signal)).state, 'completed');
    f.tick(-5000); assert.equal((await f.source.read(id, signal)).state, 'completed');
  });
  await t.test('same-key retries are idempotent; a second request cannot duplicate a comment', async () => {
    const f = fixture();
    const id = (await f.source.history(pull.id, null, signal)).items[0].id;
    const first = await f.source.publish(id, input(['empty-state']), 'request-one', '', signal);
    assert.equal(first.outcomes[0].status, 'published');
    assert.deepEqual(await f.source.publish(id, input(['empty-state']), 'request-one', '', signal), first);
    assert.equal((await f.source.publish(id, input(['empty-state']), 'request-two', '', signal)).outcomes[0].status, 'already_published');
    assert.equal((await f.source.read(id, signal)).publication.length, 1);
    await assert.rejects(f.source.publish(id, input(['keyboard']), 'request-one', '', signal), { status: 409 });
  });
  await t.test('invalid or stale selections never publish', async () => {
    const f = fixture();
    const id = (await f.source.history(pull.id, null, signal)).items[0].id;
    for (const ids of [[], ['unknown'], ['keyboard', 'keyboard']]) {
      await assert.rejects(f.source.publish(id, input(ids), 'bad', '', signal), { status: 400 });
    }
    await assert.rejects(f.source.publish(id, { ...input(['keyboard']), expected_head_sha: 'b'.repeat(40) }, 'stale', '', signal), { status: 409 });
    const stale = fixture('stale');
    const review = (await stale.source.history(pull.id, null, signal)).items[0];
    assert.equal(canPublish(review), false);
    await assert.rejects(stale.source.publish(review.id, input(['keyboard']), 'stale', '', signal), { status: 409 });
  });
  await t.test('partial failure preserves successful outcomes', async () => {
    const f = fixture('partial');
    const id = (await f.source.history(pull.id, null, signal)).items[0].id;
    const result = await f.source.publish(id, input(['empty-state', 'keyboard']), 'partial', '', signal);
    assert.deepEqual(result.outcomes.map(item => item.status), ['published', 'failed']);
    await f.source.publish(id, input(['keyboard']), 'retry-failed', '', signal);
    assert.deepEqual((await f.source.read(id, signal)).publication.map(item => item.status), ['published', 'failed']);
  });
  await t.test('quota, permission, expiry and outage do not become fixtures', async () => {
    for (const [scenario, status] of [['quota', 429], ['denied', 403], ['expired', 401], ['outage', 503]]) {
      const f = fixture(scenario);
      await assert.rejects(f.source.history(pull.id, null, signal), { status });
      assert.equal(f.values.size, 0);
    }
  });
  await t.test('empty review is a successful completion; failed reviewer is explicit', async () => {
    const empty = (await fixture('empty').source.history(pull.id, null, signal)).items[0];
    assert.equal(empty.state, 'completed'); assert.deepEqual(empty.findings, []);
    const failed = (await fixture('failed').source.history(pull.id, null, signal)).items[0];
    assert.equal(failed.state, 'failed'); assert.ok(failed.failure);
    assert.equal(canPublish(failed), false);
  });
  await t.test('blocked/corrupt storage surfaces a recoverable error', async () => {
    const f = fixture();
    await f.source.history(pull.id, null, signal);
    for (const key of f.values.keys()) f.values.set(key, 'corrupt');
    await assert.rejects(f.source.history(pull.id, null, signal), { code: 'demo_storage_invalid' });
    f.source.reset(); assert.equal((await f.source.history(pull.id, null, signal)).items.length, 2);
    const blocked = demoReviews(pull, 'normal', { storage: { getItem: () => { throw Error('blocked'); } } });
    await assert.rejects(blocked.history(pull.id, null, signal), { code: 'demo_storage_unavailable' });
  });
  await t.test('aborted calls do not write; duplicate findings fail validation', async () => {
    const f = fixture(); const stopped = AbortSignal.abort();
    await assert.rejects(f.source.history(pull.id, null, stopped));
    assert.equal(f.values.size, 0);
    const review = (await f.source.history(pull.id, null, signal)).items[0];
    assert.equal(reviewSchema.safeParse({ ...review, findings: [...review.findings, review.findings[0]] }).success, false);
  });
});
