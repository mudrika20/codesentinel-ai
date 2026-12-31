import { useEffect, useRef } from 'react';
import type { Finding, PullContext } from './types';

interface Props {
  pull: PullContext; sha: string; findings: Finding[]; demo: boolean; mock: boolean;
  busy: boolean; confirm(): void; cancel(): void;
}
export function Confirmation({ pull, sha, findings, demo, mock, busy, confirm, cancel }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const element = dialog.current;
    element?.showModal();
    return () => { element?.close(); };
  }, []);
  return <dialog ref={dialog} aria-labelledby="publication-title" aria-describedby="publication-description"
    onCancel={event => { event.preventDefault(); if (!busy) cancel(); }}
    onKeyDown={event => {
      if (event.key !== 'Tab') return;
      const buttons = Array.from(dialog.current?.querySelectorAll<HTMLButtonElement>('button:not(:disabled)') ?? []);
      if (!buttons.length) { event.preventDefault(); return; }
      const first = buttons[0], last = buttons.at(-1)!;
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }}>
    <h2 id="publication-title">{demo ? 'Confirm simulated publication' : 'Publish selected findings?'}</h2>
    <p id="publication-description">{demo ? 'This is an offline simulation. No GitHub comments will be created.' :
      'Only the findings listed below will be submitted for publication to this pull request.'}</p>
    <dl className="review-metadata"><dt>Destination</dt><dd>{pull.repository} · PR #{pull.number}</dd>
      <dt>Reviewed commit</dt><dd><code>{sha}</code></dd>
      <dt>Reviewer</dt><dd>{mock ? 'Mock reviewer — synthetic findings' : 'AI review provider'}</dd></dl>
    <ul className="confirmation-findings">{findings.map(finding => <li key={finding.id}>
      <code>{finding.path}:{finding.line}</code><p>{finding.message}</p>
    </li>)}</ul>
    <p>Approval does not guarantee publication. Permissions, quotas and commit identity are checked again.</p>
    <div className="actions">
      <button autoFocus disabled={busy} onClick={cancel}>Cancel</button>
      <button className="primary" disabled={busy} onClick={confirm}>
        {busy ? 'Submitting…' : demo ? 'Simulate publication' : 'Confirm publication'}
      </button>
    </div>
    {busy && <p role="status">Waiting for confirmation. Please keep this window open.</p>}
  </dialog>;
}
