# Workspace CLI
Run from installed workspace root using the Python environment with requirements installed. `python tools/reportstudio/scripts/workspace.py --help`. `--workspace <root>` goes before subcommand. Commands:
- `doctor [--port 7979]`: read-only dependency and port discovery plus report; actual MCP smoke tests still required.
- `prepare <context.json>`: validate schema/IDs and create immutable incoming candidate (not staged), project AGENTS.md, directories. Returns candidate path; use same exact path for following commands.
- `bind <candidate> source <source-id> sources/<file>`: bind original or reference file. `bind <candidate> asset <asset-id> assets/original/<file>`: bind selected original. Paths relative to project. No automatic fetching; agent may fetch only approved exact source with consent. Check expected hash if provided. Bind again only with user knowledge; changed bindings invalidate approval.
- `audit <candidate> [--mode spread-review]`: JSON and gap report. Exit 0 machine-ready, 2 missing requirements, 1 invalid input/error. Semantic review still mandatory.
- `approve <candidate> [--mode ...] --user-instruction "<actual user words>" --semantic-review "<real review evidence>"`: record scoped approval after actual user instruction, never fabricate. Returns decision path.
- `gate <candidate> <approval.json>`: re-audit, check exact fingerprints, verify lineage and stage snapshot. Run before write/resume. Returns staged path.
- `make-review <candidate> <approval.json> <pdf> <spec.json>`: re-run gate; verify actual PDF page count and receipt; production candidate additionally audits all planned spreads. Spec fields: `page_count`, `page_map`, `qa`, `blockers`, `asset_notes`, `status`; see review.schema.json. Receipt stored under qa. Actual proof and QA evidence must exist.

For example candidate path and returned approval path must be copied exactly, not guessed. `reportstudio.py` is low-level schema/lineage/receipt library; do not bypass workspace gates by invoking its direct staging or export commands. No script can enforce raw MCP calls or certify human approval by itself.
