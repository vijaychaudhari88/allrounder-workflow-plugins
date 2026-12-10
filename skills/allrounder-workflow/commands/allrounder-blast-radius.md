---
description: "Blast Radius (from pstack): Map every caller, dependency, and downstream impact before editing shared code"
---

Invoke the `allrounder-workflow` skill using the **`blast-radius`** pattern (from `plugins/pstack`, Phase 2).

### Plain-English Purpose
See everything that could break *before* you change a shared function, schema, config, or API.

### Step-by-Step Instructions
1. Search all callers, importers, tests, and config references for the target symbol/file (`rg` / `graphify query` / AST map).
2. List direct and indirect dependents, cross-platform impacts, and public contract boundaries.
3. Identify what must be tested or migrated together, then scope your edits strictly to the safe boundary.

### User Narration & Next Step
- **Step:** Phase 2 (Impact & Caller Mapping) — summarize what this command checked/produced.
- **`Next ->`** Proceed to `/allrounder-p3` (Lanes 2–3 spec) or `/allrounder-p5` (Lanes 0–1 execute).
