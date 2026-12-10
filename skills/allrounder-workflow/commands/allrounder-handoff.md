---
description: "Handoff (from mattpocock/skills): Save a clean, accurate session handoff in CONTEXT_LEDGER.md before /clear or /compact"
---

Invoke the `allrounder-workflow` skill using **`handoff`** (from `mattpocock/skills`, Phases 4 & 9).

### Plain-English Purpose
Make sure the next session (or next agent) can resume immediately without losing context or repeating already-completed work.

### Step-by-Step Instructions
1. Update all 6 sections of `CONTEXT_LEDGER.md` (`Modified Files`, `Active Modules`, `Active Errors`, `Architectural Invariants`, `Pending Tasks`, `Operational Constraints`).
2. List exact verified command results and the single next concrete action.
3. Recommend `/compact` or a fresh `/clear` session once the ledger is saved.

### User Narration & Next Step
- **Step:** Phase 4 / 9 (Clean Context Handoff) — summarize what this command checked/produced.
- **`Next ->`** Start a fresh session (`/clear`) and resume from `CONTEXT_LEDGER.md` via `/allrounder-p5` or `/allrounder`.
