---
description: "Unslop (from pstack): Prune AI-generated bloat, dead wrappers, redundant comments, and over-engineering"
---

Invoke the `allrounder-workflow` skill using the **`unslop`** + **`comment-sicko`** pattern (from `plugins/pstack`, Phase 7).

### Plain-English Purpose
Clean up unnecessary complexity, unused helpers, speculative abstractions, and noisy comments after implementation works.

### Step-by-Step Instructions
1. Review the current diff (`git diff`) line by line.
2. Remove dead code, unused imports/variables, single-use wrappers, and redundant "what" comments (keep non-obvious "why" comments and existing unrelated docstrings).
3. Flatten unnecessary nesting and unify duplicated branches without changing intended behavior.
4. Re-run the test/verification suite after cleanup to prove nothing broke.

### User Narration & Next Step
- **Step:** Phase 7 (Code Bloat Removal) — summarize what this command checked/produced.
- **`Next ->`** Re-run tests (`/allrounder-p6`) and proceed to Phase 8 (`/allrounder-p8`) gates.
