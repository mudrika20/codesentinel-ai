import { z } from 'zod';

const session = z.object({
  user: z.object({ id: z.string(), github_id: z.number(), login: z.string() }),
  expires_at: z.iso.datetime({ offset: true }), csrf_token: z.string().min(1),
});
const install = z.object({ id: z.string(), account_login: z.string() });
const repo = z.object({ id: z.string(), full_name: z.string() });
const pull = z.object({ id: z.string(), number: z.number().int(), title: z.string(), state: z.string(), head_sha: z.string() });
const page = <T>(item: z.ZodType<T>) => z.object({ items: item.array(), next_cursor: z.string().nullable() });
export type Session = z.infer<typeof session>;
export type Pull = z.infer<typeof pull>;

export class HttpError extends Error {
  constructor(readonly status: number, readonly retryAfter: string | null) { super('HTTP ' + status); }
}

export function liveClient(base: string) {
  const root = new URL(base.replace(/\/+$/, '') + '/api/v1/');
  if (!['http:', 'https:'].includes(root.protocol) || root.username || root.password || root.search || root.hash) {
    throw new Error('Invalid public API address');
  }
  async function request(path: string, signal: AbortSignal, query: Record<string,string> = {}, csrf?: string) {
    const url = new URL(path, root);
    for (const [key, value] of Object.entries(query)) url.searchParams.set(key, value);
    const response = await fetch(url, {
      signal, credentials: 'include', cache: 'no-store', redirect: 'error',
      method: csrf === undefined ? 'GET' : 'POST',
      headers: csrf === undefined ? {} : { 'X-CSRF-Token': csrf },
    });
    if (!response.ok) throw new HttpError(response.status, response.headers.get('Retry-After'));
    return response;
  }
  const cursorQuery = (cursor: string | null): Record<string,string> => cursor ? {cursor} : {};
  return {
    login: new URL('auth/github/login', root).href,
    async session(signal: AbortSignal) {
      return session.parse(await (await request('auth/session', signal)).json());
    },
    async logout(token: string, signal: AbortSignal) {
      const response = await request('auth/logout', signal, {}, token);
      if (response.status !== 204) throw new Error('Unexpected logout response');
    },
    async installations(cursor: string | null, signal: AbortSignal) {
      return page(install).parse(await (await request('installations', signal, cursorQuery(cursor))).json());
    },
    async repositories(id: string, cursor: string | null, signal: AbortSignal) {
      return page(repo).parse(await (await request('repositories', signal, {installation_id:id, ...cursorQuery(cursor)})).json());
    },
    async pulls(id: string, cursor: string | null, signal: AbortSignal) {
      return page(pull).parse(await (await request('repositories/' + encodeURIComponent(id) + '/pulls', signal, cursorQuery(cursor))).json());
    },
  };
}
