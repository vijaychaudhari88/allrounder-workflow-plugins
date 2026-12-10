---
description: "Figure It Out (from pstack): Run structured scientific-hypothesis debugging (Phases A-E) when stuck on a hard problem"
---

Invoke the `allrounder-workflow` skill using the **`figure-it-out`** pattern (from `plugins/pstack`, Phase 5).

### Plain-English Purpose
Stop guessing blindly when something fails—use a disciplined scientific method to isolate the real cause.

### Step-by-Step Instructions
1. **Observe:** Capture the exact error, input, environment, and expected vs. actual behavior.
2. **Hypothesize:** List the top concrete, testable hypotheses for why it failed.
3. **Predict & Test:** Design the smallest falsifying experiment/command for the top hypothesis and run it.
4. **Conclude:** Keep only hypotheses backed by observed output; discard disproven ones (Two-Strike Reset if 2 fixes fail).
5. **Fix & Verify:** Apply the minimal root-cause fix and re-run the reproduction to prove it is resolved.

### User Narration & Next Step
- **Step:** Phase 5 (Hypothesis-Driven Debugging) — summarize what this command checked/produced.
- **`Next ->`** Turn confirmed root cause into a regression test and run Phase 6 (`/allrounder-p6`).
