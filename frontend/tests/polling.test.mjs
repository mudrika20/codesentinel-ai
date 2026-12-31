import assert from 'node:assert/strict';
import test from 'node:test';
import { createServer } from 'vite';

test('review polling lifecycle', async t => {
  const server = await createServer({ optimizeDeps: { noDiscovery: true, include: [] }, server: { middlewareMode: true, hmr: false }, appType: 'custom' });
  t.after(() => server.close());
  const { pollReview } = await server.ssrLoadModule('/src/reviews/polling.ts');
  const { ReviewError } = await server.ssrLoadModule('/src/reviews/types.ts');
  function setup(replies) {
    let calls = 0; const updates = []; const errors = []; const delays = [];
    const controller = new AbortController();
    return { controller, updates, errors, delays, calls: () => calls,
      options: { source: { read: async () => { calls++; const reply = replies.shift(); if (reply instanceof Error) throw reply; return reply; } },
        reviewId: 'review', signal: controller.signal, visible: () => true,
        update: value => updates.push(value), error: error => errors.push(error), wait: async milliseconds => { delays.push(milliseconds); } } };
  }
  await t.test('uses server timing, serializes requests and stops at completion', async () => {
    const f = setup([{ state: 'pending', next_poll_ms: 5000 }, { state: 'in_progress', next_poll_ms: 3000 }, { state: 'completed' }]);
    await pollReview(f.options);
    assert.deepEqual(f.delays, [5000, 3000]); assert.equal(f.calls(), 3);
    assert.deepEqual(f.updates.map(item => item.state), ['pending', 'in_progress', 'completed']);
  });
  await t.test('makes no network request while hidden', async () => {
    const f = setup([{ state: 'completed' }]); let visible = false;
    f.options.visible = () => visible;
    f.options.wait = async () => { assert.equal(f.calls(), 0); visible = true; };
    await pollReview(f.options); assert.equal(f.calls(), 1);
  });
  await t.test('backs off and stops after three transient failures', async () => {
    const f = setup([Error('offline'), Error('offline'), Error('offline')]);
    await pollReview(f.options); assert.equal(f.calls(), 3);
    assert.deepEqual(f.delays, [4000, 8000]); assert.equal(f.errors.length, 3);
  });
  await t.test('permission, expired session and quotas stop automated retries', async () => {
    for (const status of [401, 403, 404, 409, 429]) {
      const f = setup([new ReviewError('fixture', status, 60000)]);
      await pollReview(f.options); assert.equal(f.calls(), 1); assert.deepEqual(f.delays, []);
    }
  });
  await t.test('cancellation prevents updates and future requests', async () => {
    const f = setup([{ state: 'pending', next_poll_ms: 1000 }]);
    f.options.wait = async () => f.controller.abort();
    await pollReview(f.options); assert.equal(f.calls(), 1);
    const aborted = setup([]); aborted.controller.abort();
    await pollReview(aborted.options); assert.equal(aborted.calls(), 0);
  });
  await t.test('limits total reads even when a job never reaches a terminal state', async () => {
    const f = setup([{ state: 'pending', next_poll_ms: 1000 }, { state: 'pending', next_poll_ms: 1000 }]);
    f.options.maxReads = 2;
    await pollReview(f.options);
    assert.equal(f.calls(), 2); assert.equal(f.errors.at(-1).code, 'polling_paused');
  });
});
