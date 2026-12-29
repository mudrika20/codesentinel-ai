export type Connection = 'checking' | 'reachable' | 'unavailable';

/** Check the documented FastAPI page until the health contract is agreed. */
export async function probeBackend(base: string, signal: AbortSignal): Promise<void> {
  const url = new URL(base.replace(/\/+$/, '') + '/docs');
  if (!['http:', 'https:'].includes(url.protocol)) throw new Error('Invalid API base URL');
  const response = await fetch(url, {
    signal,
    credentials: 'omit',
    cache: 'no-store',
    redirect: 'error',
    headers: { Accept: 'text/html' },
  });
  if (!response.ok || !response.headers.get('content-type')?.includes('text/html')) {
    throw new Error('Documentation page unavailable');
  }
  const html = await response.text();
  if (!html.toLowerCase().includes('swagger-ui')) throw new Error('Unexpected documentation page');
}
