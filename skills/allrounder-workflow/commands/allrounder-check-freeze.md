---
description: "Check Freeze (from gstack): Lock workspace writes during Phase 7 review/verification so audits inspect a stable diff"
---

Invoke the `allrounder-workflow` skill using **`check-freeze`** (from `gstack`, Phase 7).

### Plain-English Purpose
Keep the codebase frozen during review and verification so reviewers don't audit a moving target.

### Step-by-Step Instructions
1. Pause all code/file edits while fresh-context review or final verification is running.
2. Check for unexpected symlink escapes or untracked modifications (`git status --short`).
3. Lift the freeze only when entering an approved fix round or closing Phase 9.

### User Narration & Next Step
- **Step:** Phase 7 (Write-Lock Control) — summarize what this command checked/produced.
- **`Next ->`** Run clean review (`/allrounder-p7`), remove lock when done, and proceed to Phase 8 (`/allrounder-p8`).
