# Two-person workflow

Mudrika (`mudrika20`) owns the public repository https://github.com/mudrika20/codesentinel-ai and the backend implementation. Shivendra (`shivendrarajsingh`) owns frontend implementation. He was invited with write access; acceptance has not yet been verified.

1. Each person clones the same repository into their own environment.
2. Mudrika works in backend/; Shivendra works in frontend/. Coordinate shared files together.
3. Agree on API-CONTRACT.md together before parallel implementation.
4. Work on `frontend/<topic>` or `backend/<topic>` branches and open PRs to `main`.
5. Ask the other person to review. Squash merge and delete merged branches.
6. Pull latest main before the next branch. Coordinate edits to shared docs, Compose and root configuration.

Use docs/DEVELOPMENT-PHASES.md as the shared five-phase plan. Each phase assigns separate backend and frontend jobs and ends with an integrated localhost demo and an evidence-based increment report. Neither contributor should mark a phase complete from their own component alone.

Each Codex session should read AGENTS.md and be given its assigned component and branch. Neither session should edit the other's branch or push directly to main.

Both contributors should receive plain-language explanations before and after changes, including line-by-line code/configuration walkthroughs and validation results. See AGENTS.md.

Prefer one approval and required passing checks where repository plan capabilities permit. Branch protection, collaborators and GitHub App configuration must be verified remotely; local files do not enable these settings.

Main requires one approving review and dismisses stale approvals. Force pushes and deletion are disabled. Admin enforcement is off so Mudrika retains recovery access. Merged branches are deleted automatically. Required CI checks will be configured when service checks exist.
