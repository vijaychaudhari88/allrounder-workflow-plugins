---
description: "Phase 7 (Fresh-Context Independent Review): Spawn an unbiased clean-slate reviewer to check requirements vs code quality separately (Lanes 1-3)"
---

Invoke the `allrounder-workflow` skill at **Phase 7: Independent Fresh-Context Review & Bounded Fix Loop** (used for **Lanes `1–3`**; skipped for Lane `0`).

### Plain-English Purpose
An AI that just wrote code has "tunnel vision" from its own chat history. Spawn a **fresh, clean-context reviewer** ("Goldfish" mode—no prior chat baggage) to objectively audit the diff from two separate angles.

### Step-by-Step Instructions
1. **Freeze edits during review (`check-freeze`):**
   - Inspect the diff cleanly before making further changes.
2. **Spawn fresh-context reviewers (`omitClaudeMd` / clean subagent) with two unmerged axes:**
   - **Axis 1 — Spec Compliance ("Did we build the right thing?"):** Compare the diff against `SPEC.md` / user requirements (`comprehension` Goldfish test: can a fresh agent explain how it works without prior chat history?).
   - **Axis 2 — Engineering Standards ("Did we build it cleanly?"):** Fan out specialist personas as needed (`structural`, `style`, `design_critic`, `security-auditor`, `accessibility-auditor`, `web-performance-auditor`).
3. **Filter findings & prune AI bloat:**
   - Report only **reproduction-proven or file:line-verified** issues (`interrogate`), not hypothetical nitpicks.
   - Prune unnecessary comments, dead wrappers, and over-engineering (`unslop` / `comment-sicko`).
4. **Cap the fix loop at 5 rounds (`egm-review-loop`):**
   - Fix confirmed issues -> re-verify -> target 2 consecutive clean rounds.
   - **Hard cap of 5 fix rounds:** if still not converging after 5 rounds, trigger the circuit breaker and report `"Rulings I made"` + remaining blockers to the user.
   - Update any spec drift (`Spec Delta` / `egm-drift-report`).

### Exit Gate (When Is Phase 7 Done?)
Fresh-context review passes both **Spec Compliance** and **Engineering Standards** within `<=5` rounds, and any spec drift is documented. Proceed to Phase 8 (`/allrounder-p8`).

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 7/9 (Fresh-Context Review, Lanes `1–3`) — summarize Spec vs Standards findings (`path:line`) and fix rounds used.
- **Useful Slash Commands Here:** `/allrounder-check-freeze` (write lock during review), `/allrounder-ui-unslop` (9-pass UI + RTL polish audit), `/allrounder-unslop` (prune code bloat), `/allrounder-egm-review-loop` (fresh Goldfish review).
- **`Next ->`** Phase 8 (`/allrounder-p8`) to run security and workspace gates.
