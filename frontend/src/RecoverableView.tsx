import { Component, type ReactNode } from 'react';

export class RecoverableView extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    if (this.state.failed) return <section role="alert"><h2>This view could not be displayed.</h2>
      <p>Reload the workspace to recover. No publication has been confirmed by this message.</p>
      <button onClick={() => window.location.reload()}>Reload workspace</button></section>;
    return this.props.children;
  }
}
