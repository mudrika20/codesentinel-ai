export type ReviewState = 'pending' | 'in_progress' | 'completed' | 'failed';
export interface DemoRepository { id: string; name: string }
export interface DemoPullRequest {
  number: number;
  repository: string;
  title: string;
  state: ReviewState;
}

export const repositories: DemoRepository[] = [
  { id: 'atlas', name: 'example/atlas-ui' },
  { id: 'ledger', name: 'example/ledger-api' },
];
export const pulls: DemoPullRequest[] = [
  { number: 42, repository: 'atlas', title: 'Handle empty search results', state: 'completed' },
  { number: 39, repository: 'atlas', title: 'Refresh the settings form', state: 'in_progress' },
  { number: 36, repository: 'atlas', title: 'Add keyboard shortcuts', state: 'pending' },
  { number: 33, repository: 'atlas', title: 'Update navigation labels', state: 'failed' },
];
