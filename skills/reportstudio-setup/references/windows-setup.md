# Windows bootstrap checklist

Run the toolkit README Agent Setup Runbook. Install missing required tools yourself after obtaining host/user permission. Verify WinGet candidate IDs via `winget show --id ID --exact --source winget`: `Git.Git`, `Python.Python.3.12`, `OpenJS.NodeJS.LTS` (only if needed). Use `winget install --id ID --exact --source winget` with consent; do not silently accept agreements. Rerun real version checks and refresh PATH. Never replace a functioning runtime unnecessarily. Record progress and resume after any required restart.

1. Identify local agent's actual config and skill discovery locations. Codex commonly uses a user/project config.toml and .agents/skills; verify the installed version's supported locations and commands. Preserve all existing entries. No automatic edits to user-wide config.
2. Check `Get-ChildItem 'D:/art/DesignCraft' -Filter *.exe`; inspect executable help/version before using flags. Pilot used the CLI with `mcp` and `mcp --connect 7979`. Confirm against installed help or official documentation. Example Codex TOML (merge, never overwrite):

```toml
[mcp_servers.designcraft-headless]
command = 'D:\art\DesignCraft\designcraft-cli.exe'
args = ['mcp']
enabled = true
startup_timeout_sec = 120
tool_timeout_sec = 120

[mcp_servers.designcraft-app]
command = 'D:\art\DesignCraft\designcraft-cli.exe'
args = ['mcp','--connect','7979']
enabled = true
startup_timeout_sec = 120
tool_timeout_sec = 120
```

3. After saving existing work and obtaining permission, start the actual desktop executable using its verified control flag (pilot: `--control 7979`). Check loopback `Test-NetConnection 127.0.0.1 -Port 7979`; inspect `Get-NetTCPConnection -LocalPort 7979 -State Listen` and owning process. If binding is public, flag security concern; do not create firewall exceptions. Restart client if required; inspect real tool list and connected screenshot. `codex mcp list` alone is not proof of operation. No direct LAN/Internet exposure.
4. Run `python --version`, check `python -c "import jsonschema"`. If absent, propose an isolated venv and `python -m pip install jsonschema` with consent. Check installed PDF extraction/rendering (e.g., PyMuPDF), image inspection (Pillow), legacy Word conversion (installed Word or LibreOffice, read-only copy), and fonts. Test Vietnamese accents. Do not assume any executable or package is installed.
5. Record `environment-report.md` with date, workspace, observed versions and paths, tool namespace, test/evidence/status, capabilities and blockers. Do not include credentials. Reuse verified report only while environment remains unchanged.
