---
name: reportstudio-update-context
description: "Import a newer full context snapshot, compare version lineage and semantic changes, update affected native DesignCraft layouts and retain previous versions."
---
Read workspace protocol/PROTOCOL.md, context and receipt schemas. Load current.json, exact accepted bytes, prior receipt and actual editable base. Verify project ID, schema, next revision and parent SHA-256. Exact duplicate resumes/no-op; conflicting same revision, stale/skipped version, wrong parent or unresolved partial blocks. Never overwrite.

Compute semantic diff by stable IDs, not indexes; include field-level old/new for document, design, sources/assets, spread order/count, block text/data/placement/style, decisions and issues. Track added/removed/modified/moved; ignore JSON key order. Expand impact for global tokens, shared assets/sources and shifted page mapping. Compare computed scope with change_scope/removed_spread_ids; report conflicts before edits. Inspect base against receipt and protect manual edits; stop for material uncertainty. Write changes.md and structured changes with target path, before/after and impact. No visual change means no fabricated edits.

After actual authorization save-as new version, preserve exact context and previous document. Modify only affected pages/objects and approved reflow; inspect native previews of changed and protected pages. Verify actual page map and copy/data. Return exact context, editable version, previews, receipt and changes.md with hashes, old/new revision, changed/unchanged pages, QA and blockers. Update pointer atomically as specified in protocol; partial resumes same revision. Rollback requires new snapshot.
