---
description: "EGM Resolve (from elephant-goldfish-model): Systematically resolve conflicting review feedback, spec ambiguities, or [⚠️ UNVERIFIED] tags"
---

Invoke the `allrounder-workflow` skill using **`egm-resolve`** (from `elephant-goldfish-model`, Phases 3 & 7).

### Plain-English Purpose
Clear remaining blockers, open questions, and conflicting review items one by one until none remain.

### Step-by-Step Instructions
1. Collect all open `[⚠️ UNVERIFIED]` tags, spec ambiguities, and review disagreements.
2. Verify each item against the codebase or ask the user a crisp multiple-choice question.
3. Convert resolved items into verified facts or `[⏳ ACK]` rulings and update the spec/ledger.

### User Narration & Next Step
- **Step:** Phase 7 (Review Resolution) — summarize what this command checked/produced.
- **`Next ->`** Re-run runtime checks (`/allrounder-p6`) and proceed to Phase 8 (`/allrounder-p8`).
