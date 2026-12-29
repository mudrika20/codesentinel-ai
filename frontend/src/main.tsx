import { createRoot } from 'react-dom/client';
import './styles.css';

function App() {
  return (
    <>
      <a className="skip" href="#workspace">Skip to workspace</a>
      <header><strong>CodeSentinel AI</strong><span>Signed out</span></header>
      <main id="workspace" tabIndex={-1}>
        <p className="label">Pull request reviews</p>
        <h1>Review workspace</h1>
        <section aria-labelledby="access">
          <h2 id="access">Connect with GitHub</h2>
          <p>GitHub sign-in will give you access to reviews for repositories connected to CodeSentinel.</p>
          <button disabled>Sign in with GitHub</button>
          <p className="note">Local preview. Sign-in is pending backend integration.</p>
        </section>
      </main>
    </>
  );
}

const root = document.getElementById('root');
if (!root) throw new Error('Missing application root');
createRoot(root).render(<App />);
