---
description: "To Tickets (from mattpocock/skills): Break SPEC.md into small, ordered, independently verifiable tasks"
---

Invoke the `allrounder-workflow` skill using **`to-tickets`** (from `mattpocock/skills`, Phase 4).

### Plain-English Purpose
Split a large feature spec into concrete, ordered tasks with clear file ownership and verification criteria.

### Step-by-Step Instructions
1. Break `SPEC.md` into small, dependency-ordered tasks (no circular dependencies).
2. Assign disjoint file write scopes and a clear verification check to every task.
3. Record the active task list in `CONTEXT_LEDGER.md` (`Pending Tasks`).

### User Narration & Next Step
- **Step:** Phase 4 (Acyclic Task Graph) — summarize what this command checked/produced.
- **`Next ->`** Optional worktrees (`/allrounder-using-git-worktrees`), then `/clear` and Phase 5 (`/allrounder-p5`).
