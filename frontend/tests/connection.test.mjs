import assert from 'node:assert/strict';
import test from 'node:test';
import { probeBackend } from '../src/connection.ts';

test('recognizes docs, rejects an unrelated HTML shell, and recovers after failure', async t => {
  const replies = [
    new Response(null, {status: 503}),
    new Response('<html>Frontend</html>', {headers: {'content-type': 'text/html'}}),
    new Response('<div id="swagger-ui"></div>', {headers: {'content-type': 'text/html'}}),
  ];
  const signal = new AbortController().signal;
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url.href, 'http://localhost:8000/docs');
    assert.equal(options.credentials, 'omit');
    assert.equal(options.signal, signal);
    return replies.shift();
  });
  await assert.rejects(probeBackend('http://localhost:8000/', signal), /unavailable/);
  await assert.rejects(probeBackend('http://localhost:8000/', signal), /Unexpected/);
  await probeBackend('http://localhost:8000/', signal);
});

test('network errors propagate without substituting demo data', async t => {
  t.mock.method(globalThis, 'fetch', async () => { throw new TypeError('Connection refused'); });
  await assert.rejects(probeBackend('http://localhost:8000', new AbortController().signal), /Connection refused/);
});
