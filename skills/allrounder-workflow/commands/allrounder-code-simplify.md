---
description: "Code Simplify (from addyosmani/agent-skills): Simplify complex logic while preserving exact behavior and honoring BLOCK_<hash> ignores"
---

Invoke the `allrounder-workflow` skill using **`code-simplify`** (from `addyosmani/agent-skills`, Phases 5 & 7).

### Plain-English Purpose
Make working code easier to read and maintain by reducing nesting, duplication, and complexity without changing behavior.

### Step-by-Step Instructions
1. Inspect the modified files (`git diff`), respecting any `simplify-ignore` / `BLOCK_<hash>` markers.
2. Replace duplicated blocks with shared helpers, use early returns to flatten deep nesting, and remove unnecessary abstractions.
3. Re-run all relevant tests after simplifying to prove identical behavior.

### User Narration & Next Step
- **Step:** Phase 5 (Behavioral Simplification) — summarize what this command checked/produced.
- **`Next ->`** Re-run verification tests via Phase 6 (`/allrounder-p6`) to prove zero regressions.
