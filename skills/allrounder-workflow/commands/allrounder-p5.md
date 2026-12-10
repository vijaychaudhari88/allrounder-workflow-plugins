---
description: "Phase 5 (Test-First Coding & Safe Retry Loop): Write a failing test or repro first, apply the smallest clean fix, and reset after 2 failed repair attempts (Lanes 0-3)"
---

Invoke the `allrounder-workflow` skill at **Phase 5: Test-First Execution & Managed Harness Loop** (runs on **all coding tasks**, Lanes `0–3`).

### Plain-English Purpose
Prove the bug or missing feature exists *before* changing code, make the smallest clean edit that solves it, and avoid getting stuck in endless broken retry loops.

### Step-by-Step Instructions
1. **Test / Reproduce First (Red -> Green):**
   - Write a failing unit/integration test or run a reproducible failing command *before* editing implementation code (`tdd` / `systematic-debugging`).
   - Run the test/repro to confirm it fails for the expected reason.
2. **Implement with the Smallest-Change Ladder:**
   - Prefer deleting/simplifying code over adding layers (`subtract-before-you-add`).
   - Never leave `TODO`, `FIXME`, `pass`, or placeholder stubs.
   - Never edit binary/compiled assets directly (e.g., images, `.uasset`, compiled artifacts).
   - Keep unrelated existing comments and docstrings intact.
3. **Follow the Two-Strike Reset & Budget Guard (`ContinueGate`):**
   - **Two-Strike Reset:** If **2 consecutive** edit-and-test attempts fail to fix an issue, **stop patching**. Re-read the error/root cause or `/rewind` / `/clear` and rethink the approach.
   - Respect token/time/rework limits (`ContinueGate`): checkpoint or ask before burning unbounded turns on a stalled approach.

### Exit Gate (When Is Phase 5 Done?)
The new/updated test or reproduction passes cleanly, zero `TODO`/`FIXME` stubs were introduced, and all edits stay strictly within scope. Proceed to Phase 6 (`/allrounder-p6`).

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 5/9 (Test-First Execution) — summarize failing test/repro proven first and minimal diff applied.
- **Useful Slash Commands Here:** `/allrounder-systematic-debugging` (root-cause bug trace), `/allrounder-prove-it` (planted-bug test + `verify-ledger`), `/allrounder-code-simplify` (prune complexity), `/allrounder-check-careful` (destructive shell guard).
- **`Next ->`** Phase 6 (`/allrounder-p6`) to verify against the real target runtime.
