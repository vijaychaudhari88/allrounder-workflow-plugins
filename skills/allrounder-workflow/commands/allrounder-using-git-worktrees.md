---
description: "Using Git Worktrees (from obra/superpowers): Safely create an isolated git worktree with .gitignore and superproject verification"
---

Invoke the `allrounder-workflow` skill using **`using-git-worktrees`** (from `obra/superpowers`, Phase 4).

### Plain-English Purpose
Work on parallel features or risky experiments in a separate folder/branch without disturbing your main workspace.

### Step-by-Step Instructions
1. Verify the worktree location is ignored by `.gitignore` (and check superproject boundaries) so it is never accidentally committed.
2. Create the isolated worktree (`git worktree add <path> -b <branch>`).
3. Run project baseline tests in the new worktree before making edits.

### User Narration & Next Step
- **Step:** Phase 4 (Worktree Isolation) — summarize what this command checked/produced.
- **`Next ->`** Start test-first execution inside the isolated worktree via Phase 5 (`/allrounder-p5`).
