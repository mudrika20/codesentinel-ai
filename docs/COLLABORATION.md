# Two-person workflow

Mudrika (`mudrika20`) owns the public repository https://github.com/mudrika20/codesentinel-ai. Shivendra (`shivendrarajsingh`) has been invited with write access; acceptance is pending. Frontend/backend assignments are pending.

1. Each person clones the same repository into their own environment.
2. Choose one frontend owner and one backend owner; record assignments here.
3. Agree on API-CONTRACT.md together before parallel implementation.
4. Work on `frontend/<topic>` or `backend/<topic>` branches and open PRs to `main`.
5. Ask the other person to review. Squash merge and delete merged branches.
6. Pull latest main before the next branch. Coordinate edits to shared docs, Compose and root configuration.

Each Codex session should read AGENTS.md and be given its assigned component and branch. Neither session should edit the other's branch or push directly to main.

Prefer one approval and required passing checks where repository plan capabilities permit. Branch protection, collaborators and GitHub App configuration must be verified remotely; local files do not enable these settings.

Main requires one approving review and dismisses stale approvals. Force pushes and deletion are disabled. Admin enforcement is off so Mudrika retains recovery access. Merged branches are deleted automatically. Required CI checks will be configured when service checks exist.
