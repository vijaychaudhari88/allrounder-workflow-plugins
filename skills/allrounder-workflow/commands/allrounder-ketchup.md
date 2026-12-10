---
description: "Ketchup (from pstack): Quickly catch up on recent project state, git history, and CONTEXT_LEDGER.md when returning to a project"
---

Invoke the `allrounder-workflow` skill using the **`ketchup`** pattern (from `plugins/pstack`, Phases 1–2).

### Plain-English Purpose
Get back up to speed in seconds after a break, `/compact`, or context switch without re-reading the entire codebase.

### Step-by-Step Instructions
1. Read `CONTEXT_LEDGER.md` first (active files, modules, errors, pending tasks).
2. Inspect recent git status/log (`git status -sb` and `git log -n 10 --oneline`) to see what changed most recently.
3. Summarize the current state, any open blockers, and the exact next recommended step in plain English.

### User Narration & Next Step
- **Step:** Phase 2 (Context Catch-Up) — summarize what this command checked/produced.
- **`Next ->`** Run `/allrounder-p2` (lock Lane/Profile) or `/allrounder-p5` (start coding).
