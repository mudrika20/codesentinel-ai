import type { PullContext } from './types';

export function LiveReviews({ pull }: { pull: PullContext }) {
  return <section className="callout" aria-label="Live review availability">
    <h3>Reviews for this pull request</h3>
    <p>{pull.repository} · PR #{pull.number}</p>
    <p>Review processing and comment publication are not connected yet. No review or comment has been created by this view.</p>
    <a href="#review-demo">Explore the separate synthetic review demo</a>
  </section>;
}
