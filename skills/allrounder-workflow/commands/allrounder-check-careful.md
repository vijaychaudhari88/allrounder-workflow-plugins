---
description: "Check Careful (from gstack): Pre-flight destructive-command and safety guard before running risky shell or git operations"
---

Invoke the `allrounder-workflow` skill using **`check-careful`** (from `gstack`, Phase 8).

### Plain-English Purpose
Catch dangerous or irreversible commands (like `rm -rf`, `git reset --hard`, force-pushes, or DB drops) *before* they execute.

### Step-by-Step Instructions
1. Inspect any pending shell, git, or deployment command for destructive flags or broad globs.
2. Verify target paths stay inside the workspace or `$TMPDIR` (never `/tmp`, never large/reference dirs).
3. Require explicit user confirmation before executing any irreversible or destructive action.

### User Narration & Next Step
- **Step:** Phase 8 (Destructive-Command Safety Guard) — summarize what this command checked/produced.
- **`Next ->`** Proceed safely with verified commands or run Phase 8 (`/allrounder-p8`) / Phase 9 (`/allrounder-p9`).
