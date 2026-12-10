---
description: "Prove It (from DeadInternetStudios/100x-engineer-skill): 6-property contract check, planted-bug proof, and hash-anchored verify/ledger.tsv"
---

Invoke the `allrounder-p5-execute` skill using the **`prove-it` + 6-property + `verify/ledger.tsv`** pattern (from `DeadInternetStudios/100x-engineer-skill`, Phases 5–9).

### Plain-English Purpose
Prevent "almost works" code and tautological tests by verifying critical blocks against 6 formal properties, proving tests fail on a planted bug before trusting a pass, and tracking file hashes in `verify/ledger.tsv` so later edits automatically flag old verifications as stale.

### Step-by-Step Instructions
1. **6-Property Contract Check** (for stateful/high-risk blocks in Lanes 2–3):
   - **States:** All valid states and bounds are explicit.
   - **Transitions:** Only valid state changes and module seam handoffs are allowed.
   - **Preconditions:** Entry assumptions are checked/enforced.
   - **Postconditions:** Exit guarantees hold on every return path.
   - **Invariants:** Properties that must *never* break hold across every step.
   - **Liveness:** No deadlocks, stuck states, or unbounded loops.
2. **Planted-Bug / Mutation Proof:**
   - Before accepting a critical test or property check as passing evidence, confirm it fails on the unfixed bug or a temporarily planted bug (revert the planted bug immediately after).
3. **Direct Proof Capture & Hash-Anchored Ledger (`prove-run` + `verify/ledger.tsv`):**
   - Execute verification commands directly via `python3 skills/allrounder-workflow/bin/allrounder.py prove-run --root . --lane <N> -- <cmd...>` (never rely on proxies, mtimes, or `"it compiles"`; see [verification-gate.md](../../allrounder-workflow/references/verification-gate.md)).
   - Record or sync verified files with `python3 skills/allrounder-workflow/bin/allrounder.py verify-ledger --root . --sync`.
   - Check for stale or missing verifications before release with `python3 skills/allrounder-workflow/bin/allrounder.py verify-ledger --root .`.
4. **Evidence-Bundle Sign-Off:**
   - Do not sign off until diff + test output + runtime/ledger verification are all observed.

### User Narration & Next Step
- **Step:** Phase 5 / 9 (Planted-Bug & Ledger Proof) — summarize what this command checked/produced.
- **`Next ->`** Proceed to Phase 6 (`/allrounder-p6`) runtime checks and Phase 8 (`/allrounder-p8`) gates.
