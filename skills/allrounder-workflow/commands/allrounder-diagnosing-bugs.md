---
description: "Diagnosing Bugs (from mattpocock/skills): Systematically isolate root cause before writing a bug fix"
---

Invoke the `allrounder-workflow` skill using **`diagnosing-bugs`** (from `mattpocock/skills`, Phase 5).

### Plain-English Purpose
Find the true root cause of a bug and write a regression test before touching application code.

### Step-by-Step Instructions
1. Reproduce the failure reliably with a minimal command or test case.
2. Trace the data/control flow back to the exact root cause (do not mask symptoms).
3. Write a failing regression test, fix the root cause cleanly, and verify the test passes.

### User Narration & Next Step
- **Step:** Phase 5 (Root-Cause Bug Isolation) — summarize what this command checked/produced.
- **`Next ->`** Write a failing test, apply the smallest clean fix (`/allrounder-p5`), then verify in Phase 6 (`/allrounder-p6`).
