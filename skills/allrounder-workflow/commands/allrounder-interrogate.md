---
description: "Interrogate (from pstack): Filter review/debug findings so only reproduction-proven, file:line-verified issues are reported"
---

Invoke the `allrounder-workflow` skill using the **`interrogate`** pattern (from `plugins/pstack`, Phase 7).

### Plain-English Purpose
Eliminate false-positive review comments and unverified speculation—only report issues you can prove in the actual code or runtime.

### Step-by-Step Instructions
1. Inspect every suspected bug or review finding against the actual file lines and runtime behavior.
2. Verify whether the failure is genuinely reachable (not guarded by an upstream check or dead path).
3. Drop any unverified guess; present only findings backed by exact `path:line` evidence or a failing reproduction.

### User Narration & Next Step
- **Step:** Phase 7 (Evidence-Only Findings Filter) — summarize what this command checked/produced.
- **`Next ->`** Fix verified `file:line` issues and proceed to Phase 8 (`/allrounder-p8`).
