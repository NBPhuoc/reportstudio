# ReportStudio — Context-first publishing

A shared JSON protocol and instruction-first workflow between ChatGPT Web and a local AI agent using DesignCraft MCP. No bundled Python utilities, virtualenv, custom CLI or required CI. DesignCraft creates, edits, renders and exports.

## Quick start — one prompt

Paste into a local agent with terminal/filesystem and MCP access:

```text
Set up ReportStudio from https://github.com/NBPhuoc/reportstudio.
Read README.md and AGENTS.md and execute the setup runbook.
Detect my OS, existing DesignCraft and MCP configuration; reuse compatible tools,
install only missing required dependencies with permission, and provision a separate workspace.
Open DesignCraft and create the native visual smoke-test document from protocol/context-example.json.
Do the work yourself; ask only for permissions, authentication, restart or real blockers.
Preserve existing projects and settings. Return actual test artifacts and limitations.
```

### Agent setup runbook
1. Detect OS, architecture, shell, client, working directory and writable paths. Clone/reuse verified repository or approved archive. Record origin/ref/commit; never reset local changes. Choose separate checkout and workspace.
2. Discover installed DesignCraft Desktop/CLI and supported arguments; check official https://github.com/storytold/designcraft if missing. Install only actual required tools with permission (Git if cloning, Node only if selected client requires it). No ReportStudio Python requirement. Never blindly execute downloads or assume platform, ports or paths.
3. Copy AGENTS.md, protocol/, examples/, tests/SMOKE.md and skills/ into workspace. For Codex install skills under workspace .agents/skills/; other clients use documented discovery paths. Preserve unrelated instructions/configuration; review diff and back up existing files. With consent remove only old ReportStudio-managed scripts/skills, not projects, user runtimes or shared files. Record resolved paths, commit and progress in environment/setup.md.
4. Discover actual MCP server definitions and tools. Reuse existing connections. Historical command shapes CLI mcp, CLI mcp --connect PORT, desktop --control PORT are examples only; verify against installed version. Use loopback only, verify endpoint owner, request consent before config changes or restarting unsaved work. Reload client if needed. Test actual tools, not just port/config.
5. Open actual DesignCraft and run tests/SMOKE.md using protocol/context-example.json. Create eight editable pages, export native previews, inspect and save/reopen. PDF optional if supported. Record actual evidence PASS/PARTIAL/BLOCKED and mode. Do not touch real reports; no unrelated source reader or image/PDF utility tests. Resume from environment/setup.md if interrupted.
6. Return artifacts and exact tested capabilities. Stop setup, no production.

## Daily workflow

Web: discuss content, research, layout, visual direction and approvals. Use [Web skill](web-plugin/skills/reportstudio-web/SKILL.md) or attach [protocol](protocol/PROTOCOL.md) and [schema](protocol/context.schema.json). Prompt: "Export approved content and visual direction from this conversation as a downloadable ReportStudio context JSON, schema 2.0." Repository access is not automatic skill installation; attach files if URL access unavailable.

Local: provide JSON and source/assets. Prompt: "Import this context and implement it in DesignCraft. Preserve prior versions and return native previews, receipt and change log." Explicit request authorizes scope; ask only for blockers. Use native tools.

Revision: upload exact prior context, receipt and previews to Web; discuss changes, export full next snapshot with parent hash. Local uses reportstudio-update-context to compute diff, validate lineage, create new version, update affected pages and preserve unaffected content. Return changes.md and receipt.json.

## Repository
AGENTS.md — routing; protocol/ — canonical schema, receipt, sample; skills/ — setup, produce, update-context; web-plugin/ — standalone Web skill source; examples/ — original SVG; tests/SMOKE.md — native visual test. No CI requirement.

Keep confidential reports, context files, source assets, credentials and generated artifacts outside this public repository. No explicit license supplied; public visibility alone does not grant unrestricted reuse. Independent toolkit, no affiliation implied.
