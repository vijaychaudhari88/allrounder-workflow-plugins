---
description: "Retro (from mattpocock/skills): Convert recurring mistakes or review catches into permanent lints, hooks, or tests"
---

Invoke the `allrounder-workflow` skill using **`retro`** (from `mattpocock/skills`, Phase 9).

### Plain-English Purpose
Don't just promise "I'll remember next time"—turn lessons learned into automated checks that catch the mistake forever.

### Step-by-Step Instructions
1. Review any bugs, rework, or review findings from the current task.
2. Identify which ones could be caught automatically (via a linter rule, unit test, pre-commit hook, or `SKILL.md` check).
3. Implement the smallest deterministic check (or document a `shortcut:` entry) and verify `repo check script if present` passes.

### User Narration & Next Step
- **Step:** Phase 9 (Compound Learning) — summarize what this command checked/produced.
- **`Next ->`** Ensure new hooks/lints/evals pass (`allrounder-p8`) before closing via `/allrounder-p9`.
