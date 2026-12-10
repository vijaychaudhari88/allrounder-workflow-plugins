---
description: "Show Me Your Work (from pstack): Produce a verifiable execution trail of files read, commands run, and observed outputs"
---

Invoke the `allrounder-workflow` skill using the **`show-me-your-work`** pattern (from `plugins/pstack`, Phases 6–9).

### Plain-English Purpose
Eliminate "trust me, it works" claims by providing an auditable trail of every check actually executed and its real output.

### Step-by-Step Instructions
1. List every file read/modified (`path:line`) and every command executed *after* the final edit.
2. Record exact exit codes, test counts (passed/failed/skipped), and any caveats (e.g., mocked or filtered runs).
3. Never extrapolate, use `"should"`/`"Done!"` without fresh `prove-run` / `check-gate --lane <N>` output, or claim checks that were not actually run in the current state (see [verification-gate.md](../../allrounder-workflow/references/verification-gate.md)).

### User Narration & Next Step
- **Step:** Phase 9 (HEAD-Bound Proof Trail) — summarize what this command checked/produced.
- **`Next ->`** Include receipt in final summary (`/allrounder-p9`) and commit/push when ready.
