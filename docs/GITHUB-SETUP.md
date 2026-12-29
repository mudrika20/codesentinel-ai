# GitHub setup checklist

Confirmed: owner `mudrika20`, collaborator `shivendrarajsingh`, public visibility. Authenticated GitHub access and remote setup verification are pending.

Confirmed repository name: `codesentinel-ai`. Create it under Mudrika's personal account, with default branch main, then push this prepared workspace. Invite Shivendra with write access; he must accept the invitation.

Prefer GitHub CLI browser authentication (`gh auth login`) in Mudrika's environment. Do not paste a personal access token into chat, commit it, or include it in a remote URL. The GitHub CLI is not currently installed in this workspace environment.

After installing and authenticating the CLI, the repository creation command is:

```powershell
# Run while authenticated as mudrika20 after confirming the repository does not already exist.
gh repo create mudrika20/codesentinel-ai --public --source . --remote origin --push
```

Then invite the confirmed collaborator through GitHub repository Settings > Collaborators. Verify both accounts can access the repository. Configure PR review requirements and branch protection where the selected GitHub plan supports them. Choose a license together before adding one; none is selected here.

The development GitHub credential and the future application's GitHub App credentials serve different purposes. Do not use a developer PAT for production repository review access. Register OAuth/App credentials later, after callback and webhook URLs are known.
