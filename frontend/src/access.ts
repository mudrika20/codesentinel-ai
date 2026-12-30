import { pulls, repositories, type DemoPullRequest, type DemoRepository } from './fixtures';

// UI-facing operations. The backend transport and its response schemas are pending.
export interface WorkspaceAccess {
  session(): Promise<string | null>;
  signIn(): Promise<void>;
  signOut(): Promise<void>;
  repositories(): Promise<DemoRepository[]>;
  pullRequests(repository: string): Promise<DemoPullRequest[]>;
}

export type Scenario = 'normal' | 'empty' | 'expired' | 'denied' | 'limited';
export class AccessError extends Error {
  constructor(readonly kind: 'expired' | 'denied' | 'limited') {
    super(kind);
  }
}

export function offlineAccess(scenario: Scenario): WorkspaceAccess {
  const sessionKey = 'codesentinel.offline-demo.signed-in';
  const signedIn = () => sessionStorage.getItem(sessionKey) === 'yes';
  function checkAccess() {
    if (!signedIn() || scenario === 'expired') {
      sessionStorage.removeItem(sessionKey);
      throw new AccessError('expired');
    }
    if (scenario === 'denied' || scenario === 'limited') throw new AccessError(scenario);
  }
  return {
    async session() { return signedIn() ? 'Demo contributor' : null; },
    async signIn() { sessionStorage.setItem(sessionKey, 'yes'); },
    async signOut() { sessionStorage.removeItem(sessionKey); },
    async repositories() { checkAccess(); return scenario === 'empty' ? [] : repositories; },
    async pullRequests(repository) {
      checkAccess();
      if (scenario === 'empty' || !repositories.some(item => item.id === repository)) {
        throw new AccessError('denied');
      }
      return pulls.filter(item => item.repository === repository);
    },
  };
}
