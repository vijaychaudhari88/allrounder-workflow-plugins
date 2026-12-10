---
description: "Systematic Debugging (from obra/superpowers): 4-phase root-cause debugging before proposing any fix"
---

Invoke the `allrounder-workflow` skill using **`systematic-debugging`** (from `obra/superpowers`, Phase 5).

### Plain-English Purpose
Never guess at fixes—follow 4 disciplined phases to find the real root cause and verify it stays fixed.

### Step-by-Step Instructions
1. **Root-Cause Investigation:** Read full error messages, reproduce consistently, and trace backward to the origin.
2. **Pattern Analysis:** Compare working vs. failing cases and isolate changed variables/dependencies.
3. **Hypothesis & Testing:** Test one minimal hypothesis at a time (apply Two-Strike Reset if 2 fixes fail).
4. **Implementation:** Write a failing regression test first, fix the root cause, and run the full test suite.

### User Narration & Next Step
- **Step:** Phase 5 (4-Phase Root-Cause Debugging) — summarize what this command checked/produced.
- **`Next ->`** Fix cleanly within 2 attempts (`Two-Strike Reset`), then run Phase 6 (`/allrounder-p6`).
