# ReportStudio

**Context-driven publishing for AI agents and DesignCraft.**

ReportStudio separates editorial planning and review from local document production. Use an AI assistant on the web to develop content, research sources, approve visual direction and review PDF proofs. Use a local agent with DesignCraft MCP to implement that approved context, validate the result and export a new proof.

The toolkit includes workspace instructions, reusable skills, a context protocol, readiness checks, revision tracking and setup utilities. It does not require a cloud backend or access to a remote DesignCraft control port.

## Quick start — one prompt

Open a local coding agent with terminal and filesystem access (Codex is the reference client). Copy the following prompt. No personal paths or port numbers need to be supplied.

```text
Set up ReportStudio on this computer using the repository:
https://github.com/NBPhuoc/reportstudio

Read its README.md and execute the One-prompt Agent Setup Runbook.
Detect my operating system, architecture, agent client, existing workspace,
installed runtimes, DesignCraft installation and MCP configuration.
Clone or safely reuse the repository, choose an appropriate writable workspace,
install only missing required dependencies with permission, provision instructions
and skills, configure MCP and perform real smoke tests.

Do the work yourself. Ask me only for necessary permission, authentication,
a genuine configuration conflict, a required restart or an unresolved blocker.
Preserve existing projects and settings. Save progress so setup can resume.
Report batch and interactive readiness separately. Do not start report production.
```

The agent should perform the commands, not return a tutorial for you to follow. You can optionally specify your workspace path or existing DesignCraft installation. Public HTTPS cloning does not require a GitHub account. The agent still needs network access and permission to install software or modify configuration.

## How it works

```mermaid
flowchart LR
  A["Web: research and planning"] --> B["Versioned context JSON"]
  B --> C["Local: readiness audit"]
  C --> D{"Approved and ready?"}
  D -->|No| E["Gap report"]
  E --> A
  D -->|Yes| F["DesignCraft MCP production"]
  F --> G["PDF proof + receipt + context"]
  G --> A
```

| Web / editorial assistant | Local / publishing agent |
| --- | --- |
| Research and verify content | Inspect imported context and actual files |
| Develop layout, design system and visual direction | Check environment and implementation feasibility |
| Approve content and assets with the user | Request missing inputs; execute approved instructions |
| Review proofs and export revised context | Render, preflight, checkpoint and export |

The local agent must not invent corporate content, independently choose replacement visuals or redesign an approved layout. Unresolved editorial decisions return to the web workflow.

## Platform and client compatibility

| Component | Status |
| --- | --- |
| Python bootstrap, schema and readiness CLI | Intended to be portable; Python 3.11+ required |
| Windows / Codex | Reference setup path; PowerShell launcher and Windows probe supplied |
| macOS | Agent-driven Python setup; DesignCraft availability and client compatibility must be verified on the target machine |
| Linux | Agent-driven Python setup; DesignCraft availability and client compatibility must be verified on the target machine |
| Other local MCP clients | Conditional on support for MCP stdio servers, workspace instructions, skills and actual tool execution |

Windows-specific scripts are not required on other operating systems. The repository does not certify end-to-end support for macOS/Linux or every agent client. In particular, installing the Python toolkit does not install or prove availability of DesignCraft. Check the [official DesignCraft repository](https://github.com/storytold/designcraft) and the actual installed version before proceeding. If an OS has no supported native DesignCraft build, report the relevant production capability as blocked rather than assuming compatibility.

## One-prompt Agent Setup Runbook

**For local agents: execute this section, not merely summarize it.**

Use the current checkout as the source of truth for commands and schemas. Verify the supplied repository URL and selected commit before running code. This is a setup-only task; do not read unrelated client documents or begin publishing.

### A. Discover the target environment and acquire the toolkit

1. Detect the actual OS, architecture, shell, local agent/client version, current directory, home directory and writable locations. If running in WSL, a container or remote host, distinguish it from the host running DesignCraft; do not assume that loopback or native executables are shared.
2. Choose the workspace in this order: explicit user path; an existing recognized ReportStudio workspace in the current working context; otherwise a new directory such as `~/ReportStudioWorkspace` resolved to the actual home directory. Keep the source checkout separate, e.g. `~/reportstudio-toolkit`. Record resolved absolute paths. Never assume a drive letter, installation directory, username or control port. Ask only if a real location ambiguity or conflict remains.
3. Check Git availability before cloning. Install it only if necessary, following phase B. Clone `https://github.com/NBPhuoc/reportstudio.git` into the chosen toolkit directory, or reuse an existing checkout after verifying its origin, branch, commit and clean/dirty state. Do not reset, overwrite or pull over local changes. Honor a user-specified tag or commit; otherwise use the repository default branch and record the exact resolved commit.
4. Read `bootstrap.py`, `requirements.txt`, `templates/AGENTS.md` and `skills/reportstudio-setup/SKILL.md`. On Windows, also inspect `setup.ps1` and the Windows-specific reference. Historical path and port examples in skills or references are not machine requirements. Use the detected values instead. A user-supplied ZIP is an alternative to Git.

### B. Discover and install missing dependencies

Inspect real versions and executable paths. Prepare a consolidated installation plan for missing *required* tools, request permission where necessary, execute approved installations and verify each result. Reuse compatible installations.

| Dependency | Required when |
| --- | --- |
| Git | Cloning or updating via Git |
| Python 3.11+ with venv/pip | Running the workspace installer and CLI |
| Node.js LTS / npm | The selected agent, MCP server or additional utility needs it; not required by the bundled Python/native MCP stack |
| DesignCraft Desktop / CLI | The requested publishing capabilities require it |
| Word reader/converter | Source-reading smoke tests or actual input formats require it |
| Vietnamese-compatible fonts | Required glyphs cannot be rendered with installed fonts |
| GitHub CLI | Only for an optional authenticated GitHub workflow |

Choose the installation mechanism appropriate to the detected platform:

| OS | Candidate mechanism |
| --- | --- |
| Windows | WinGet or verified official installer |
| macOS | Homebrew if already available and approved, or verified official installer |
| Linux | The detected distribution's package manager or verified official installer |

Verify current package IDs, availability, architecture and publisher using the actual package manager or official documentation. On Windows, candidate WinGet IDs include `Git.Git`, `Python.Python.3.12`, `OpenJS.NodeJS.LTS` and `TheDocumentFoundation.LibreOffice`; verify them with `winget show --id ID --exact --source winget` before installing. On other platforms choose a compatible Python release and verify venv/pip support rather than assuming package names or versions.

Request host/user consent for network access, installations, elevated privileges, configuration writes and restarts as required. Prefer user-scoped installs. Never bypass sandbox/UAC/security controls, silently accept license agreements, install an entire package manager unnecessarily, or request passwords/tokens in chat. Do not download and blindly execute remote scripts. Refresh PATH or resolve executable locations after installation and verify actual versions. Continue independent safe checks if an operation is blocked.

### C. Provision the workspace

Use the resolved workspace path for all commands. The commands below use placeholders for values the agent has discovered; substitute them before execution and quote paths correctly for the detected shell.

From the toolkit root, using the verified Python interpreter:

```text
<python> bootstrap.py "<workspace>"
<python> bootstrap.py "<workspace>" --apply
```

The first command is a dry run. Inspect proposed changes and conflicts before applying. Use `--upgrade` or `--merge-agents` only when needed and authorized after reviewing differences. Preserve existing projects and unrelated instructions. The installer backs up changed files; never merge contradictory agent roles silently.

Create a dedicated virtual environment at `<workspace>/.venv` if none exists; verify compatibility before reusing it. Resolve the actual venv interpreter (`.venv/Scripts/python.exe` on Windows, `.venv/bin/python` on typical POSIX systems).

```text
<python> -m venv "<workspace>/.venv"
<venv-python> -m pip install -r "<workspace>/tools/reportstudio/requirements.txt"
<venv-python> -c "import jsonschema, fitz, PIL"
<venv-python> -m unittest discover -s tests -v
```

Run tests from the toolkit root. Do not replace a broken existing environment without permission.

**Optional Windows shortcut:** the bundled launcher performs discovery, bootstrap and optional dependency installation. From the toolkit root in PowerShell:

```powershell
.\setup.ps1 -Workspace $workspace
.\setup.ps1 -Workspace $workspace -Apply -InstallDependencies -ControlPort $controlPort
```

Here `$workspace` and `$controlPort` are the resolved workspace and verified/selected control port. Add `-InstallMissingRuntime` only after authorizing the required installations, `-RequireNode` / `-RequireGit` only when needed, and `-Upgrade` / `-MergeAgents` only after conflict review. If the port is not yet known, use the portable Python bootstrap path and run the port check after phase D. Do not run the Windows launcher or probe on an unsupported OS.

Verify root `AGENTS.md`, project instructions template, `.agents/skills/`, canonical tools, requirements and `.reportstudio/install.json`. Confirm the selected client actually reads those instructions and discovers the skills. If the client uses other paths or formats, adapt only with its documented mechanisms and preserve existing configuration. Do not claim skill discovery just because files exist.

### D. Discover, configure and test DesignCraft MCP

1. Discover the real Desktop and CLI executables, using current MCP configuration, PATH, platform application locations and existing installed software. Verify their versions and actual supported arguments with help or official documentation. If absent, verify a compatible official release and obtain installation permission. Do not invent a package ID, executable location or unsupported command.
2. Inspect the actual agent client's MCP configuration and already registered servers. Reuse compatible servers. Add only missing definitions or fix invalid entries; show a scoped diff, obtain permission and back up the file. The intended two logical connections are Headless and Connected. The following is an illustrative command shape only, subject to verification:

   ```text
   <designcraft-cli> mcp
   <designcraft-cli> mcp --connect <verified-port>
   <designcraft-desktop> --control <verified-port>
   ```

3. Discover an existing valid local control endpoint and its owning process. Reuse it if compatible. Otherwise choose a free, supported loopback port and record it; the historical default 7979 is only a fallback candidate, not a requirement. Ensure launch arguments, Connected MCP config and diagnostics use the same port. Never expose the control endpoint publicly, add firewall exceptions or assume that a different host shares loopback.
4. Start the desktop app with its verified control option if necessary. Ask before closing/restarting any running application and preserve unsaved work. Reload the MCP client if required. Keep unrelated MCP servers and security settings intact. Use the client's native config format, not a Windows TOML example on every client.
5. Run the canonical doctor with the detected port:

   ```text
   <venv-python> "<workspace>/tools/reportstudio/scripts/workspace.py" --workspace "<workspace>" doctor --port <verified-port>
   ```

   If no usable Connected endpoint exists, record that blocker; a port probe is not proof of MCP connectivity.
6. Discover actual exposed tools and make harmless calls to both MCP connections. Create disposable scratch documents, test native editable text and shapes, Vietnamese glyph rendering, proportional image placement, render, save/reopen and PDF export. Verify real Connected UI inspection and screenshot, not a Headless render. Do not touch production files. Mark unsupported operations as unverified or failed, never invent tool names or evidence.

### E. Verify readiness and persist setup state

Test document source reading (DOCX and legacy DOC when required), PDF rendering/extraction, image processing, Vietnamese font rendering and scratch export with actual disposable fixtures. Check all necessary capabilities, not merely package imports or listening ports.

Write `environment/capabilities.json` with the exact keys used by the readiness CLI: `headless-mcp`, `connected-mcp`, `source-reading`, `pdf-render`, `image-processing`, `vietnamese-font`, `scratch-export`. Each entry has `result` (`pass`, `fail`, or `not-verified`), `evidence` (actual command/tool/result/artifact) and optional `checked_at`.

Write `environment/environment-report.md` with actual platform, architecture, toolkit commit, client, workspace, runtimes, resolved DesignCraft paths, port, backups, smoke-test results and residual blockers. Use the readiness rules to determine batch and interactive eligibility separately. Batch may be ready without Connected MCP; page/spread review requires it.

Persist `environment/setup-progress.md` after every phase: resolved paths, commit, completed checks with evidence, remaining work, non-secret permission decisions and any restart requirement. If restart is necessary, instruct the user to reopen the agent in the workspace and say:

```text
Resume ReportStudio setup from environment/setup-progress.md.
```

On resume, recheck affected capabilities instead of reinstalling everything. Finish with READY, PARTIAL or BLOCKED, evidence/report paths and unresolved blockers. A successful bootstrap alone is not readiness. Stop; do not begin production.

## Workspace layout

The installer creates or updates the following structure without requiring a fixed absolute path:

```text
<workspace>/
  AGENTS.md
  .agents/skills/
  .reportstudio/
  .venv/
  environment/
  tools/reportstudio/
  inbox/
  projects/
    <project-id>/
      AGENTS.md
      incoming/
      context/
      sources/
      bindings/
      assets/
      working/
      checkpoints/
      previews/
      qa/
      decisions/
      exports/
```

The project directories are created during project preparation. The source checkout is not the production workspace.

## Use after setup

1. On the web, discuss and verify content, layout, design and assets. Export a full context JSON conforming to the [context protocol](protocol/PROTOCOL.md) and [schema](protocol/context.schema.json). The [Web skill source](web-plugin/skills/reportstudio-web/SKILL.md) describes planning, review and handoff; users can package/install it in a compatible ChatGPT skill/plugin environment, or use its instructions manually. Repository access does not grant access to a maintainer's private plugin.
2. Give the local agent the context and source/asset files. Ask it to import the context, check readiness and report missing content, layout decisions, visual plans or assets. Use `reportstudio-produce`. Follow `prepare`, `bind`, `audit`, semantic review, explicit user approval, `approve` and `gate` in [CLI.md](skills/reportstudio-produce/references/CLI.md). Use actual paths returned by the commands.
3. Choose page-review, spread-review or batch after context approval. Local executes the approved scope with DesignCraft MCP, renders and runs QA. The gate binds the approved revision to actual inputs and environment records; it is a workflow guard, not a security sandbox.
4. Export a PDF proof, review receipt and exact staged context using `make-review`. Upload them to a web session for review. The web assistant can import an existing context from any session instead of starting over. Local uses `reportstudio-revise` to apply the next revision while preserving lineage and approved scope.

Read the [readiness rules](protocol/READINESS.md) for required content and approval checks. A structurally valid JSON file is not necessarily ready for production. Final publishing also requires content, rights, design and technical QA.

## Repository guide

| Path | Purpose |
| --- | --- |
| `bootstrap.py` | Workspace installer; dry run by default |
| `setup.ps1` | Optional Windows setup launcher |
| `requirements.txt` | Isolated Python dependencies |
| `templates/` | Workspace and project instructions |
| `skills/` | Setup, produce and revise workflows |
| `protocol/` | Context/review schemas and readiness rules |
| `web-plugin/` | Web planning and review skill source |
| `tests/` | Regression tests for portable toolkit logic |
| [GITHUB.md](GITHUB.md) | Safe contribution and repository guidance |

## Public repository, privacy and contributions

This repository is intended for sharing toolkit source and non-confidential examples. Keep client workspaces, source documents, proprietary assets, local configurations, credentials, environment reports and exports outside Git. Review staged files and history before publishing; `.gitignore` is not a substitute for secret scanning or an asset-rights review.

Report reproducible bugs through [GitHub Issues](https://github.com/NBPhuoc/reportstudio/issues). Include OS, architecture, toolkit commit, relevant version information and sanitized error logs. Do not attach confidential reports or tokens. Contributions should preserve the context protocol and approval safeguards; document platform-specific assumptions and add tests for behavioral changes.

The toolkit is at v0.2.1; the bundled context protocol remains 1.0. Portable regression tests do not prove native DesignCraft or cross-platform integration. Verify the actual environment on each computer. ReportStudio is an independent toolkit and does not imply an affiliation with DesignCraft or OpenAI.

**License:** No explicit repository license is currently supplied. Public visibility alone does not grant unrestricted reuse or redistribution rights. Check with the maintainer before redistributing or using the source beyond applicable permissions.
