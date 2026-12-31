import { z } from 'zod';

export const sha = z.string().regex(/^[0-9a-f]{40}$/);
export const findingSchema = z.object({
  id: z.string().min(1), severity: z.enum(['error', 'warning', 'info']),
  path: z.string().min(1), line: z.number().int().positive(), message: z.string(),
  suggestion: z.string().nullable(),
});
export const outcomeSchema = z.object({
  finding_id: z.string(), status: z.enum(['published', 'already_published', 'failed']),
  message: z.string(),
});
export const reviewSchema = z.object({
  id: z.string().min(1), pr_id: z.string().min(1),
  state: z.enum(['pending', 'in_progress', 'completed', 'failed']),
  reviewed_sha: sha, head_sha: sha, provider_mode: z.enum(['mock', 'live']),
  created_at: z.iso.datetime({ offset: true }), updated_at: z.iso.datetime({ offset: true }),
  summary: z.string(), failure: z.string().nullable(),
  findings: findingSchema.array(), publication: outcomeSchema.array(),
  can_publish: z.boolean(), next_poll_ms: z.number().int().min(1000).max(120000),
}).superRefine((review, context) => {
  const ids = review.findings.map(item => item.id);
  if (new Set(ids).size !== ids.length) context.addIssue({ code: 'custom', message: 'Duplicate findings.' });
  const outcomes = review.publication.map(item => item.finding_id);
  if (new Set(outcomes).size !== outcomes.length || outcomes.some(id => !ids.includes(id))) {
    context.addIssue({ code: 'custom', message: 'Invalid publication findings.' });
  }
});
export const historySchema = z.object({ items: reviewSchema.array(), next_cursor: z.string().nullable() });
export const publicationSchema = z.object({
  review_id: z.string(), reviewed_sha: sha, outcomes: outcomeSchema.array(),
});
export type Review = z.infer<typeof reviewSchema>;
export type Finding = z.infer<typeof findingSchema>;
export type Publication = z.infer<typeof publicationSchema>;
export type ReviewHistory = z.infer<typeof historySchema>;
export type Scenario = 'normal' | 'progress' | 'failed' | 'empty' | 'stale' | 'quota' |
  'denied' | 'expired' | 'outage' | 'partial' | 'unsafe';
export interface PullContext { id: string; repository: string; number: number; title: string; head_sha: string }
export interface PublishInput { expected_head_sha: string; approved_finding_ids: string[] }
export interface ReviewSource {
  mode: 'demo' | 'live';
  history(prId: string, cursor: string | null, signal: AbortSignal): Promise<ReviewHistory>;
  read(reviewId: string, signal: AbortSignal): Promise<Review>;
  publish(reviewId: string, input: PublishInput, key: string, csrf: string, signal: AbortSignal): Promise<Publication>;
}
export class ReviewError extends Error {
  constructor(readonly code: string, readonly status: number, readonly retryAfterMs = 0) {
    super(code);
  }
}
export function terminal(review: Review) { return ['completed', 'failed'].includes(review.state); }
export function isStale(review: Review) { return review.reviewed_sha !== review.head_sha; }
export function publishedIds(review: Review) {
  return new Set(review.publication.filter(item => item.status !== 'failed').map(item => item.finding_id));
}
export function canPublish(review: Review) {
  return review.state === 'completed' && !isStale(review) && review.can_publish;
}
export function explainReviewError(error: unknown): string {
  if (!(error instanceof ReviewError)) return 'The review could not be loaded. Check your connection and retry.';
  if (error.status === 401) return 'Your session expired. Sign in again to continue.';
  if (error.status === 403) return 'You do not have permission to access or publish this review.';
  if (error.status === 409) return 'The pull request changed. Load a fresh review before publishing.';
  if (error.status === 429) return 'Review quota reached. Wait before retrying; no paid fallback will be used.';
  if (error.status === 404) return 'This review is not available. Refresh the review history.';
  if (error.code === 'demo_storage_unavailable') return 'Demo history cannot be saved in this browser. Enable session storage or try a new browser session.';
  if (error.code === 'demo_storage_invalid') return 'Saved demo data is invalid. Reset the demo to continue.';
  if (error.code === 'polling_paused') return 'Automatic refresh paused to limit requests. Refresh this review to continue.';
  return 'The review service is unavailable. Your previous results have not been replaced with sample data.';
}
