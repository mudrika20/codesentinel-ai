import assert from 'node:assert/strict';
import test from 'node:test';
import { createServer } from 'vite';

test('live browser contract uses cookies, scoped cursors and CSRF logout', async t => {
  const server = await createServer({ optimizeDeps: { noDiscovery: true, include: [] }, server:{middlewareMode:true,hmr:false},appType:'custom'});
  t.after(() => server.close());
  const {liveClient} = await server.ssrLoadModule('/src/live.ts');
  const api = liveClient('http://localhost:8000');
  const calls = [];
  const session = {user:{id:'u',github_id:1,login:'demo'},expires_at:'2027-01-01T00:00:00Z',csrf_token:'test-only'};
  const replies = [Response.json(session), Response.json({items:[],next_cursor:'second'}),
    Response.json({items:[],next_cursor:null}), Response.json({items:[],next_cursor:null}),
    new Response(null,{status:204}),new Response(null,{status:401}),new Response(null,{status:403}),
    new Response(null,{status:429,headers:{'Retry-After':'60'}}), Response.json({items:[{}]})];
  t.mock.method(globalThis,'fetch',async (url,options) => {calls.push({url,options});return replies.shift();});
  const s = new AbortController().signal;
  assert.equal(api.login,'http://localhost:8000/api/v1/auth/github/login');
  await api.session(s); await api.installations(null,s); await api.repositories('install/one','next+page',s);
  await api.pulls('repo/one',null,s); await api.logout(session.csrf_token,s);
  assert.equal(calls[2].url.searchParams.get('installation_id'),'install/one');
  assert.equal(calls[2].url.searchParams.get('cursor'),'next+page');
  assert.equal(calls[3].url.pathname,'/api/v1/repositories/repo%2Fone/pulls');
  assert.equal(calls[4].options.method,'POST');
  assert.equal(calls[4].options.headers['X-CSRF-Token'],'test-only');
  assert.ok(calls.every(call=>call.options.credentials==='include' && call.options.signal===s));
  for(const status of [401,403,429]) await assert.rejects(api.installations(null,s),{status});
  await assert.rejects(api.repositories('install/one',null,s));
});
