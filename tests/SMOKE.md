# Native visual smoke test

Open actual DesignCraft and create one disposable editable document from protocol/context-example.json and supplied SVG via ordinary production skill. No external assets or custom renderers. Eight A4 pages:
| Pages | Layout test |
| --- | --- |
| 1 | Full-bleed cover, asymmetric layered vector |
| 2 | Chapter opener, Vietnamese text, crop-to-fill |
| 3 | Interlude, contain-fit illustration |
| 4–5 | Three-column editorial spread, KPI band, timeline |
| 6–7 | Grouped bar chart, financial table, numeric alignment |
| 8 | Asymmetric risk cards, matrix, hierarchy diagram |

Use native editable objects, installed Vietnamese-capable sans fallback allowed only for fixture. Inspect all page previews against acceptance; verify correct data, hierarchy, gutters, aspect ratio, connectors, typography and no unintended overlap. Save unique scratch .designcraft, reopen actual app and verify page count/editability. Native PDF optional. PASS only if app opens, document created/saved/reopened, all eight native previews inspected and no material layout defects. PARTIAL for unverified visual features or modes; BLOCKED if app cannot open or document cannot be created. Report paths, actual tool evidence, mode and defects in environment/setup.md. This is a native manual integration test; portable contributor CI is separate and does not require DesignCraft. No Python or unrelated source reading or PDF/image processing is required for this native test.

## Skill discovery and routing
Record actual discovered skills or client evidence. Supply the synthetic context and ask only "Thực hiện context này" (or "Apply this context") to run the same native test. No duplicated test document is necessary. Verify attachment-only inspection is non-mutating, and explain how a newer matching revision routes to update-context (exercise actual routing with a disposable candidate if available, without writing production files). Do not label hypothetical tests as executed.
