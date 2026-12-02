# Create a private GitHub toolkit repository (local)

Run inside extracted toolkit directory only, NOT the DesignWorkspace. Review files first. Use authenticated `gh` and `git` installed locally. Do not upload company data. If `reportstudio` already exists, stop and ask before using it. Do not force push.

```powershell
gh auth status
# If necessary, authenticate interactively: gh auth login
git init -b main
git status --short
git add -- .gitignore README.md GITHUB.md bootstrap.py setup.ps1 requirements.txt templates protocol skills tests web-plugin
git diff --cached --stat
git diff --cached --name-only
git commit -m "ReportStudio workspace-first v0.2.1"
gh repo create reportstudio --private --source . --remote origin --push
```

If authentication, account permissions or existing remote prevent creation, report blocker. Confirm actual repository URL via `gh repo view --json url,visibility`; never claim created before result. Keep source repository separate from client project data and local workspace config.

For one-prompt onboarding on other computers, use the verified repository URL and the prompt in README.md. The agent executes the runbook after cloning.
