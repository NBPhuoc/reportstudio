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
3. Copy AGENTS.md, protocol/, examples/, tests/SMOKE.md and skills/ into workspace. Verify the client actually discovers all three local skills after installation, not just that files exist. For Codex install skills under workspace .agents/skills/; other clients use documented discovery paths. Preserve unrelated instructions/configuration; review diff and back up existing files. With consent remove only old ReportStudio-managed scripts/skills, not projects, user runtimes or shared files. Record resolved paths, commit and progress in environment/setup.md.
4. Discover actual MCP server definitions and tools. Reuse existing connections. Historical command shapes CLI mcp, CLI mcp --connect PORT, desktop --control PORT are examples only; verify against installed version. Use loopback only, verify endpoint owner, request consent before config changes or restarting unsaved work. Reload client if needed. Test actual tools, not just port/config.
5. Open actual DesignCraft and run tests/SMOKE.md using protocol/context-example.json. Create eight editable pages, export native previews, inspect and save/reopen. PDF optional if supported. Record actual evidence PASS/PARTIAL/BLOCKED and mode. Do not touch real reports; no unrelated source reader or image/PDF utility tests. Resume from environment/setup.md if interrupted.
6. Return artifacts and exact tested capabilities. Stop setup, no production.

## Install Web once

ReportStudio Web is a standalone skills-only ChatGPT plugin. The source lives in [web-plugin/](web-plugin/); package the contents of that directory (plugin.json and skills/) as a single ZIP and create/import a private plugin in ChatGPT if supported by your account. Install or enable it explicitly, then select it in a conversation when necessary. Alternatively install the individual skill folders with their references intact in a compatible Skills library. Merely cloning GitHub or selecting a project does not install the Web plugin. Each Web skill carries the exact canonical protocol/schema so there is no need to paste links or prompts. After an update, replace the installed plugin with the matching release; existing project snapshots remain unchanged.

## Daily workflow — skill-first

| Where | Say (Vietnamese or English) | Skill |
| --- | --- | --- |
| Web | Xuất context / Export context | reportstudio-export-context |
| Web | Review thiết kế / Review design | reportstudio-review-design |
| Web | Cập nhật context / Update context | reportstudio-web-update-context |
| Local | Thực hiện context này / Apply this context | reportstudio-produce or reportstudio-update-context |

Normal conversation is enough; no exact magic phrase or long prompt is required. If automatic matching is unavailable, explicitly select the relevant skill in the client. A file attachment alone triggers inspection, not authorization to modify a document. A short explicit apply request is enough for ready approved scope.

### Web and Local handoff

Use the installed Web skill in the conversation with relevant approved content. For an update include the previous exact JSON, local receipt and any relevant previews; for review include actual previews/PDF. The export/update skill writes a downloadable full JSON. Give that JSON plus referenced assets/source files to the local agent. Local automatically routes by project_id, revision and hash. It returns native previews, receipt.json and changes.md. Send those files back to Web for review. The plugin does not remotely control DesignCraft or automatically transfer files to your machine.

### Fallback only

Without installed/discovered skills, attach the canonical protocol and schema to Web and ask for a context export; on Local open the workspace so AGENTS.md and skills are available. Do not require users to memorize long prompts.

## Repository
AGENTS.md — routing; protocol/ — canonical schema, receipt, sample; skills/ — setup, produce, update-context; web-plugin/ — installable Web plugin source (three skills); examples/ — original SVG; tests/SMOKE.md — native visual test. No CI requirement.

Keep confidential reports, context files, source assets, credentials and generated artifacts outside this public repository. No explicit license supplied; public visibility alone does not grant unrestricted reuse. Independent toolkit, no affiliation implied.
