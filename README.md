# ReportStudio Local v0.2.1 — One-prompt setup

ReportStudio is a workspace-first publishing runtime for Windows / Codex and DesignCraft. Web owns research, content, layout, art direction and review. Local owns implementation of imported approved context, feasibility and technical proof. This patch changes onboarding, not the v1.0 context protocol or the Web plugin.

## 1. Start here (human)

Give your local agent this single prompt, substituting the real repository URL:

> Read the README at <repository URL> and execute its One-prompt Agent Setup Runbook on this Windows computer. Use D:/DesignWorkspace as the workspace. Clone the toolkit separately, inspect and repair the environment, install missing necessary dependencies after requesting permission, configure and actually test both DesignCraft MCP connections, and report readiness. Do the work yourself. Ask only for necessary permission, login, a genuine configuration conflict, or a required client restart; resume the same setup afterward. Do not start report production.

If the repository has not been published, give the agent the extracted toolkit directory instead. See [GITHUB.md](GITHUB.md) for publishing the toolkit privately. Do not publish client project data.

## 2. One-prompt Agent Setup Runbook (execute, do not merely explain)

Treat the user's setup request as authorization to perform ordinary scoped read-only discovery and safe workspace preparation. Request host approval for network access, installations, privileged writes, changes to existing configuration, restart/closing applications, or other actions requiring consent. Batch related permissions with exact commands and reasons; never bypass sandbox/UAC, accept legal terms without authorization, or request passwords/tokens in chat. Prefer user-scoped installation; do not upgrade or reinstall working tools without need. Do not ask the user to manually perform commands the host permits you to run.

### A. Acquire and verify toolkit

- Identify Windows, current agent/client, current working directory, actual workspace path (default D:/DesignWorkspace when that drive exists), and current checkout. Use a separate kit directory, e.g. D:/ReportStudio-kit. If D: does not exist, propose a concrete safe path and confirm only if it changes the user's requested destination.
- Verify the supplied repository URL and branch/tag/commit. If Git is missing, use the permission/installation policy below before cloning. Check for existing checkout and verify `git remote -v`, `git status --short`, current branch and commit; never reset, overwrite, or pull over dirty changes. Clone only the supplied repository, never a lookalike. If private access is blocked, request normal Git credential-manager/CLI login and resume. A ZIP supplied by the user is an alternative to cloning.
- Read this README and inspect `bootstrap.py`, `setup.ps1`, `requirements.txt`, `templates/AGENTS.md`, and `skills/reportstudio-setup/SKILL.md` before executing. Record the exact commit or archive hash. No project documents need to be opened or modified during setup.

### B. Discover and install missing prerequisites

Probe actual versions and paths, not just executable names. Check Git, Python (>=3.11), PowerShell, existing agent client and DesignCraft executable/CLI. Probe Node.js/npm only if the requested agent, MCP or additional utility needs it: the bundled Python CLI and native DesignCraft MCP do not themselves require Node. Check available Word/DOC processing, fonts, PDF and image capabilities. Make one consolidated missing-dependency plan. For each required missing item, prefer the approved official installer or Windows Package Manager, verify publisher and package ID on the target machine, then execute after consent. Never ask the user to install Python manually if the agent can do it with approval.

| Dependency | When to install | Candidate WinGet ID (verify with `winget show --id ID --exact --source winget`) |
|---|---|---|
| Git | Required for repository clone/update | `Git.Git` |
| Python | No usable >=3.11 interpreter | `Python.Python.3.12` |
| Node.js LTS | Required by selected agent/tool only | `OpenJS.NodeJS.LTS` |
| GitHub CLI | Required for private repo creation or chosen login flow only | `GitHub.cli` |
| Word converter | No suitable reader for required legacy DOC files | `TheDocumentFoundation.LibreOffice` (if appropriate and approved) |

Example approved installation: `winget install --id Python.Python.3.12 --exact --source winget`. Use `--accept-source-agreements` or `--accept-package-agreements` only with authorization to accept those terms. If WinGet is missing or blocked, use a verified official installer with approval; do not download and blindly execute internet scripts. Refresh process PATH or resolve actual installation location, rerun version checks, and handle requested login/restart. Stop only the blocked operation; continue independent checks. WinGet documentation: https://learn.microsoft.com/windows/package-manager/winget/install

### C. Install workspace and isolated runtime

- From the kit, run `./setup.ps1 -Workspace D:/DesignWorkspace` for discovery/dry run; no installation is performed. When Python is missing, the launcher reports it. After the dependency plan is authorized, run `./setup.ps1 -Workspace D:/DesignWorkspace -Apply -InstallDependencies -InstallMissingRuntime` (include `-RequireNode` only when necessary; include `-RequireGit` if Git is still needed). Omit `-InstallMissingRuntime` if all runtime prerequisites are already installed. This switch authorizes the launcher to install missing selected runtimes via WinGet, not to bypass the host's permission flow. Do not pass it without consent.
- If the dry run identifies existing managed files or instructions, inspect the actual diff. Add `-Upgrade` and/or `-MergeAgents` only after resolving conflicts and obtaining necessary authorization. Preserve all unrelated files. `bootstrap.py` backs up changed files; never merge conflicting Agent roles silently. Use equivalent Python commands if PowerShell launcher is unavailable. Do not change execution policy to bypass security restrictions.
- Verify installed root `AGENTS.md`, `.agents/skills/`, canonical CLI and templates, `.reportstudio/install.json` and dedicated `.venv`. Reuse only a healthy compatible venv; if broken or incompatible, ask before replacing it. Install required Python libraries into this venv only. Verify actual imports and run `python -m unittest discover -s tests -v` using the workspace venv from the kit root. Record outcomes. `doctor` is discovery, not a readiness certification.
- Check actual skill discovery and effective instructions in the selected agent. If the current session cannot load newly installed skills or MCP config, save a continuation record (below) and use supported reload/restart if authorized; otherwise ask for the one necessary restart and resume. Do not spawn an uncontrolled nested agent or change the user's global permissions.

### D. Configure and verify DesignCraft MCP

- Use existing installation, expected hint `D:/art/DesignCraft`, not a hard-coded assumption. Discover actual Desktop and CLI executables and versions. If unavailable, find the official installation source and request permission before installation; do not invent a package or download URL. Check actual CLI help/docs and the installed client's supported MCP config/location. For known configurations see [windows-setup.md](skills/reportstudio-setup/references/windows-setup.md).
- Inspect current MCP servers. Reuse compatible servers, add only missing server definitions or repair incorrect paths/arguments. Show scoped config diff and request permission before writing; back up first. Common verified pilot shape is `designcraft-cli.exe mcp` (Headless) and `designcraft-cli.exe mcp --connect 7979` (Connected). Verify this syntax against installed version. Preserve all other servers, credentials, trust and security settings. Never bind a control port publicly or create firewall exceptions.
- Check port owner and loopback. If app needs launch with verified `--control 7979`, start it only when safe; if already running without control, ask before closing/restarting and preserve unsaved work. Create a dedicated user shortcut only with consent if helpful. Reload client if needed. Test actual Headless and Connected tool calls (not just server listing/port availability). Follow the installed setup skill: inspect tool list, create isolated editable scratch document, render, inspect Connected UI/screenshot, exercise native editable text and shapes, proportional image fitting, Vietnamese glyphs, save/reopen and export PDF. Do not touch production files. If an exact test is unsupported, report it instead of fabricating a pass.

### E. Close the loop

- Verify source-reading (DOCX and legacy DOC when required, with disposable fixtures or read-only copies), PDF rendering/extraction, image processing, Vietnamese font/glyphs, and scratch export. Use actual harmless operations, not package presence as proof. Do not fetch corporate imagery or research report content.
- Write `environment/capabilities.json` with keys `headless-mcp`, `connected-mcp`, `source-reading`, `pdf-render`, `image-processing`, `vietnamese-font`, `scratch-export`. Each value has `result` (`pass`, `fail`, `not-verified`), `evidence` (actual command/tool/result/artifact), optional `checked_at`. Record human-readable `environment/environment-report.md` including runtime versions/paths, toolkit commit/hash, changes, backups, actual smoke-test results, residual blockers and mode eligibility. Do not mark PASS based only on a running process, TCP, a schema, or installation. Batch may be ready without Connected; interactive mode requires Connected. Verify using the actual gate rules, not a blanket readiness claim.
- Persist `environment/setup-progress.md` after each phase: kit path/commit, workspace path, completed steps with evidence, remaining steps, permission decisions without secrets, restart requirement. If restart is needed, tell user to reopen agent at workspace root and say `Resume ReportStudio setup from environment/setup-progress.md`. On resume recheck affected capabilities; do not reinstall everything. No background work is assumed.
- Final report: show `READY`, `PARTIAL` or `BLOCKED`, with separate batch/interactive status. Include actual report paths, checks and unresolved blockers. Stop after environment verification. A successful bootstrap is not permission to produce a report.

## 3. Project operation after setup

Import full context from any Web session. Use `reportstudio-produce` / `reportstudio-revise`. Run `prepare`, copy approved inputs, `bind`, `audit`, semantic review, actual user approval, `approve`, `gate`. Use exact paths returned by commands. See [CLI.md](skills/reportstudio-produce/references/CLI.md). Return readiness JSON and candidate to Web if blocked; do not research, invent, or redesign locally. Only after gate execute/render. `make-review` creates receipt and checks scope for production candidate. Return proof, receipt and exact staged context to Web. Revisions preserve lineage and approved scope. The plugin remains ReportStudio Web v0.2.0; context protocol unchanged.

## 4. Files and verification

`bootstrap.py` installs workspace AGENTS.md, project template, `.agents/skills/`, canonical CLI `tools/reportstudio/scripts/workspace.py`, protocol references, requirements and read-only probe. `setup.ps1` orchestrates runtime discovery, optional approved WinGet installations, bootstrap, isolated dependencies and doctor. `protocol/` holds shared schema/readiness rules. `tests/` contains portable regression tests. Actual Windows, MCP and desktop tests must be performed on the target computer; a script gate is not a security sandbox. Semantic completeness and human approval still require evidence.

## 5. GitHub

Keep toolkit in a private source repo, separate from DesignWorkspace. See [GITHUB.md](GITHUB.md). Do not commit project files, assets, credentials, local environment records or outputs. The toolkit does not create a remote repository automatically.
