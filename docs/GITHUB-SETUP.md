# GitHub setup checklist

Verified 2026-12-29: https://github.com/mudrika20/codesentinel-ai is public, owned by `mudrika20`, with default branch `main`. Setup commits are pushed. `shivendrarajsingh` has a pending invitation with write permission; he must accept before contributing.

Confirmed repository name: `codesentinel-ai`. Create it under Mudrika's personal account, with default branch main, then push this prepared workspace. Invite Shivendra with write access; he must accept the invitation.

Prefer GitHub CLI browser authentication (`gh auth login`) in Mudrika's environment. Do not paste a personal access token into chat, commit it, or include it in a remote URL. The portable GitHub CLI was used for setup; the system-wide installer did not complete. Install GitHub CLI normally for continued development. Docker is not installed, so local Compose validation remains pending.

After installing and authenticating the CLI, the repository creation command is:

```powershell
# Run while authenticated as mudrika20 after confirming the repository does not already exist.
gh repo create mudrika20/codesentinel-ai --public --source . --remote origin --push
```

Then invite the confirmed collaborator through GitHub repository Settings > Collaborators. Verify both accounts can access the repository. Configure PR review requirements and branch protection where the selected GitHub plan supports them. Choose a license together before adding one; none is selected here.

The development GitHub credential and the future application's GitHub App credentials serve different purposes. Do not use a developer PAT for production repository review access. Register OAuth/App credentials later, after callback and webhook URLs are known.

Verified repository settings: one approving PR review, stale approvals dismissed, force pushes and branch deletion blocked on main, admin recovery access retained, and merged branch deletion enabled. No required CI checks exist yet. No hosting or AI services have been provisioned.
