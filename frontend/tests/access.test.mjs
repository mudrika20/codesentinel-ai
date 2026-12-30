import assert from 'node:assert/strict';
import test from 'node:test';
import { createServer } from 'vite';

test('offline account lifecycle and repository access', async t => {
  const server = await createServer({ optimizeDeps: { noDiscovery: true, include: [] },  server: { middlewareMode: true, hmr: false }, appType: 'custom' });
  t.after(() => server.close());
  const { offlineAccess } = await server.ssrLoadModule('/src/access.ts');
  const values = new Map();
  const previous = Object.getOwnPropertyDescriptor(globalThis, 'sessionStorage');
  Object.defineProperty(globalThis, 'sessionStorage', { configurable: true, value: {
    getItem: key => values.get(key), setItem: (key, value) => values.set(key, value),
    removeItem: key => values.delete(key),
  } });
  t.after(() => {
    if (previous) Object.defineProperty(globalThis, 'sessionStorage', previous);
    else delete globalThis.sessionStorage;
  });
  const access = offlineAccess('normal');
  assert.equal(await access.session(), null);
  await access.signIn();
  assert.equal(await offlineAccess('normal').session(), 'Demo contributor');
  const [first, empty] = await access.repositories();
  assert.ok((await access.pullRequests(first.id)).length);
  assert.deepEqual(await access.pullRequests(empty.id), []);
  assert.deepEqual(await offlineAccess('empty').repositories(), []);
  await assert.rejects(access.pullRequests('unlisted'), {kind:'denied'});
  for (const kind of ['denied', 'limited', 'expired']) {
    await assert.rejects(offlineAccess(kind).repositories(), {kind});
  }
  assert.equal(await access.session(), null);
  await access.signIn();
  await access.signOut();
  await assert.rejects(access.repositories(), {kind:'expired'});
});
