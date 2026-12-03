# ReportStudio — Context-first publishing

Plan reports in ChatGPT Web, export a versioned JSON context, and build editable reports with a local AI agent and DesignCraft MCP. ReportStudio is an independent, public toolkit, not a renderer or a remote-control service.

## Quick start

**1. Set up the local workspace once.** Paste this prompt into an agent with terminal, filesystem and MCP access:

```text
Set up ReportStudio from https://github.com/NBPhuoc/reportstudio.
Read README.md, docs/SETUP.md and AGENTS.md and execute the setup runbook.
Detect my environment, reuse compatible tools, request permission for missing
dependencies/configuration, and create a separate workspace.
Run the real DesignCraft visual smoke test and return the actual artifacts and limitations.
Preserve existing projects and settings.
```

**2. Install the Web plugin once.** Package [web-plugin/](web-plugin/) (its plugin.json and skills/ contents, not the parent folder) as a ZIP and import it as a private plugin in ChatGPT if your account supports it. Alternatively install the individual skills with their references intact in a compatible Skills library. Enable/select the installed skills when needed. The source repository is public; an imported plugin may be private to your account. Cloning does not install the Web plugin.

**3. Use short natural requests in your daily workflow.**

| Where | Say | Skill |
| --- | --- | --- |
| Web | Xuất context / Export context | reportstudio-export-context |
| Web | Review thiết kế / Review design | reportstudio-review-design |
| Web | Cập nhật context / Update context | reportstudio-web-update-context |
| Local | Thực hiện context này / Apply this context | reportstudio-produce or reportstudio-update-context |

Transfer the complete JSON and referenced files to Local. Local routes by project ID, revision and hash and returns editable output, native previews, receipt.json and changes.md. Send the exact context, receipt and relevant previews back to Web for review or revision. An attachment alone permits inspection, not edits. If matching is unavailable, select the appropriate skill or load its instructions directly.

## Requirements and configuration

- **Web:** compatible ChatGPT plugin/Skills access. No Python, Node or local DesignCraft required for Web.
- **Local:** a terminal/filesystem-capable agent and actual compatible DesignCraft MCP tools. Supported production modes and platforms depend on the installed DesignCraft version and client; Windows, macOS and Linux are not automatically certified. Git is needed only if cloning; Node only if the chosen client requires it. No bundled runtime, bootstrap script or Python production dependency.
- **Contributors:** Python 3.11+ and optional development dependencies for protocol tests. CI is not part of user setup or production.

Choose paths explicitly in your setup request or use these optional environment variables. They are inputs interpreted by the setup agent, not flags to a ReportStudio CLI.

| Variable | Purpose |
| --- | --- |
| REPORTSTUDIO_CHECKOUT | Existing toolkit checkout or desired checkout path |
| REPORTSTUDIO_WORKSPACE | Separate writable production workspace |
| REPORTSTUDIO_DESIGNCRAFT_PATH | Existing DesignCraft executable or installation location |

Explicit request > environment variable > verified previous setup record > discovery and a user-approved writable default. Never assume a drive letter, home path, executable or control port. See [setup runbook](docs/SETUP.md) for details.

## Documentation

| File | Purpose |
| --- | --- |
| [docs/SETUP.md](docs/SETUP.md) | Agent setup, discovery, configuration and repair |
| [AGENTS.md](AGENTS.md) | Local routing and operating instructions |
| [protocol/PROTOCOL.md](protocol/PROTOCOL.md) | Canonical JSON contract and revision rules |
| [skills/](skills/) / [web-plugin/](web-plugin/) | Local and Web skills |
| [tests/SMOKE.md](tests/SMOKE.md) | Native DesignCraft visual acceptance test |
| [GITHUB.md](GITHUB.md) | Contribution and automated test instructions |
| [SECURITY.md](SECURITY.md) | Public repository and private data policy |

After updating the toolkit, refresh installed Web skills/plugin and local managed instructions from the same revision; preserve accepted project snapshots. Without installed Web skills, attach the canonical protocol and schema and ask for an export.

## Development tests

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

GitHub Actions runs portable protocol tests on Windows, macOS and Linux. Native DesignCraft rendering, MCP compatibility and visual QA remain separate manual checks.

## License

ReportStudio source and original synthetic examples are provided under the [MIT License](LICENSE). Third-party tools, fonts, assets and client content retain their respective licenses; DesignCraft is separate.
