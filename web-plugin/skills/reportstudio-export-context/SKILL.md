---
name: reportstudio-export-context
description: "Xuất context / Export context, hand off approved report content and layout from the current ChatGPT conversation to a local DesignCraft agent. Use for initial ReportStudio JSON export; if previous accepted revision is provided and user wants changes, route to update. No long prompt required."
---
# Export Context

Read references/PROTOCOL.md and context.schema.json. Gather approved content, sources, assets, design tokens, ordered spreads, exact text/data, placement, stable IDs and acceptance criteria from this conversation and supplied files. Discuss only material gaps. Do not invent facts, rights, source evidence or approval. Use official primary sources for corporate disclosure. Mark draft and open blockers if incomplete; ready only if approved. Initial revision=1, parent null; change_scope all spreads. Validate structural and semantic rules with available trusted tools; disclose manual checks. Export complete UTF-8 JSON file <project-id>.v001.json for download; if unavailable give complete JSON and disclose. Return concise handoff and required separate asset/source files. Never imply native access or send files to local automatically. If user asks for a revision with a prior accepted context, follow the update skill or ask for exact prior snapshot and receipt.
