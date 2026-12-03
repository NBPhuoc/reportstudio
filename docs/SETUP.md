# Local agent setup and repair runbook

This is the detailed setup procedure referenced by the public README and reportstudio-setup skill. Execute it on the user's machine, not inside ChatGPT Web. Do not require a user to repeat these steps manually. Stop after the disposable test; do not start production.

## 1. Resolve environment and paths

Detect OS, architecture, shell, client, working directory and writable locations. Resolve each of checkout, workspace and DesignCraft location in this order:

1. Explicit user-supplied path in the setup request.
2. Optional environment variables: REPORTSTUDIO_CHECKOUT, REPORTSTUDIO_WORKSPACE, REPORTSTUDIO_DESIGNCRAFT_PATH.
3. Verified prior setup record (if repairing/resuming).
4. Discover installed tools; propose an appropriate writable path relative to the user's home or selected parent directory when necessary.

Environment variables are conventions consumed by the agent, not a CLI interface. Expand home/relative paths with the actual OS, normalize and validate them before use. Fail clearly on invalid explicit overrides instead of silently substituting. Checkout and workspace must be separate and not nested in each other; do not write into a DesignCraft installation or unrelated existing project. Never assume Windows, a fixed drive letter or port. Examples of setting variables before launching the agent:

PowerShell:
```powershell
$env:REPORTSTUDIO_CHECKOUT = Join-Path $HOME "reportstudio"
$env:REPORTSTUDIO_WORKSPACE = Join-Path $HOME "ReportStudioWorkspace"
# Optional: $env:REPORTSTUDIO_DESIGNCRAFT_PATH = "<verified executable or installation directory>"
```

POSIX shell:
```sh
export REPORTSTUDIO_CHECKOUT="$HOME/reportstudio"
export REPORTSTUDIO_WORKSPACE="$HOME/ReportStudioWorkspace"
# Optional: export REPORTSTUDIO_DESIGNCRAFT_PATH="<verified executable or installation directory>"
```

## 2. Clone/reuse and discover dependencies

Use the public origin https://github.com/NBPhuoc/reportstudio (or an approved archive/fork). Verify origin and current ref/commit. Never reset or overwrite local changes. Discover installed DesignCraft Desktop/CLI and supported arguments; consult https://github.com/storytold/designcraft if missing. Install only actual missing tools with permission (Git if cloning, Node only if the selected client requires it). No ReportStudio Python production requirement. Never blindly execute downloads. If DesignCraft is unavailable on the detected platform, report BLOCKED rather than pretending a native test passed.

## 3. Provision workspace and skills

Copy AGENTS.md, protocol/, examples/, tests/SMOKE.md and skills/ into the workspace. Verify actual discovery of all three local skills; for Codex install under workspace .agents/skills/, other clients use documented discovery paths. Preserve unrelated configuration/instructions; review diff and back up existing files. With consent remove only superseded ReportStudio-managed scripts/skills, not projects or runtimes. Record resolved paths, origin/ref/commit, platform, client and progress in environment/setup.md (local only). Resume from that record after interruption.

## 4. Connect MCP

Discover actual MCP server definitions and native tools. Reuse verified existing connections. Historical command shapes (CLI mcp, CLI mcp --connect PORT, desktop --control PORT) are examples only; verify installed version and endpoint owner. Use loopback only and dynamically discover or configure an available supported port. Request permission before configuration changes or restarts, especially unsaved work. Reload the client if necessary. Test actual tools, not just a port or configuration file.

## 5. Native visual smoke test

Open actual DesignCraft and run tests/SMOKE.md using protocol/context-example.json. Create eight editable pages, export native previews, inspect and save/reopen. PDF optional if supported. Verify skill routing and record actual tool evidence, paths, mode and PASS/PARTIAL/BLOCKED in environment/setup.md. Do not touch real reports or run unrelated image/PDF utilities. Automated contributor tests do not substitute for this test.

## 6. Return evidence

Return actual artifacts, exact tested capabilities, resolved configuration, decisions and blockers. Stop setup; no production. Do not claim cross-platform native support without evidence. Web plugin installation is a separate user action described in README.md.
