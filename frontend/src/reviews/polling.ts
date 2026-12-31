import { ReviewError, terminal, type Review, type ReviewSource } from './types';

export interface PollOptions {
  source: ReviewSource; reviewId: string; signal: AbortSignal;
  visible(): boolean; update(review: Review): void; error(error: unknown): void;
  onDelay?(milliseconds: number): void;
  wait?(milliseconds: number, signal: AbortSignal): Promise<void>;
  maxReads?: number;
}
export function wait(milliseconds: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    signal.throwIfAborted();
    const abort = () => { clearTimeout(timer); reject(signal.reason); };
    const timer = setTimeout(() => { signal.removeEventListener('abort', abort); resolve(); }, milliseconds);
    signal.addEventListener('abort', abort, { once: true });
  });
}
export async function pollReview(options: PollOptions): Promise<void> {
  const pause = options.wait ?? wait;
  let failures = 0;
  let reads = 0;
  const limit = Math.max(1, Math.min(120, options.maxReads ?? 120));
  while (!options.signal.aborted) {
    if (!options.visible()) { await pause(1000, options.signal); continue; }
    let delay = 2000;
    if (reads >= limit) { options.error(new ReviewError('polling_paused', 408)); return; }
    try {
      reads++;
      const review = await options.source.read(options.reviewId, options.signal);
      if (options.signal.aborted) return;
      options.update(review); failures = 0;
      if (terminal(review)) return;
      delay = Math.max(1000, Math.min(120000, review.next_poll_ms));
    } catch (error) {
      if (options.signal.aborted) return;
      options.error(error); failures++;
      if (error instanceof ReviewError && [401, 403, 404, 409, 429].includes(error.status)) return;
      if (failures >= 3) return;
      delay = 2000 * 2 ** failures;
    }
    options.onDelay?.(delay);
    await pause(delay, options.signal);
  }
}
