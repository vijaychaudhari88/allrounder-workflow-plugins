---
description: "EGM Drift Report (from elephant-goldfish-model): Detect where implementation or docs have drifted away from SPEC.md"
---

Invoke the `allrounder-workflow` skill using **`egm-drift-report`** (from `elephant-goldfish-model`, Phases 7 & 9).

### Plain-English Purpose
Find mismatches between what `SPEC.md`/docs say and what the code actually does today.

### Step-by-Step Instructions
1. Compare `SPEC.md`, `README.md`, and `CONTEXT_LEDGER.md` against the current codebase and git diff.
2. List every drift item (`Spec says X, code does Y`) with exact `path:line` references.
3. Recommend whether to fix the code to match the spec or update the spec via a clean Spec Delta.

### User Narration & Next Step
- **Step:** Phase 7 (Spec vs Code Drift Check) — summarize what this command checked/produced.
- **`Next ->`** Update `SPEC.md` / delta spec to match reality, then proceed to Phase 8 (`/allrounder-p8`).
