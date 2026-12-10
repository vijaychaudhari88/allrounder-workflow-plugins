---
description: "EGM Lite (from elephant-goldfish-model): Run lightweight adaptive gating for small/low-risk changes (Lane 0-1)"
---

Invoke the `allrounder-workflow` skill using **`egm-lite`** (from `elephant-goldfish-model`, Phases 2 & 5–9).

### Plain-English Purpose
Skip heavy spec/worktree ceremony for small, clear changes while still keeping essential testing, security, and verification gates.

### Step-by-Step Instructions
1. Confirm the task qualifies for Lane `0` or `1` (`allrounder.py classify`).
2. Write/run a targeted test or repro first, apply the smallest clean change, and run runtime checks.
3. Run `allrounder.py check-gate --root . --strict-ledger` and any repo check script if present before finishing.

### User Narration & Next Step
- **Step:** Phase 2 (Adaptive Light Triage) — summarize what this command checked/produced.
- **`Next ->`** Jump directly to `/allrounder-p5` (test-first implementation) for verified low-risk changes.
