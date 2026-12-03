---
name: reportstudio-web-update-context
description: "Cập nhật context / Update context, export the next full ReportStudio JSON revision after user-approved changes or review of local output. Use with the prior exact context and local receipt; no long prompt or URL required."
---
# Update Context

Read references/PROTOCOL.md, context.schema.json and receipt.schema.json. Require exact prior accepted context and matching local receipt with context_sha256; verify project/revision and hash if actual tool available, never guess. If prior receipt partial/blocked resolve before advancing; exact retry is not a new revision. Apply only agreed changes. Preserve project_id and stable IDs, all unchanged content, design, sources/assets, decisions and issues. Increment revision exactly once, copy parent_context_sha256 from receipt, compute full change_scope (including shared tokens/assets and pagination impact) and removed_spread_ids. State material ambiguities as issues, draft if unresolved. Validate schema, IDs, refs, data shapes, parity, lineage and scope; disclose limitations. Export full UTF-8 <project-id>.vNNN.json file (not patch), provide concise old/new summary and separate required assets. If file generation unavailable return complete JSON and disclose. Do not invent local results or initiate production.
