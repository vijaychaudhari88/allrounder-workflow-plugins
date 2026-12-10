---
description: "Karpathy Guidelines (from multica-ai/andrej-karpathy-skills): Enforce Think Before Coding, Simplicity First, Surgical Changes, and Goal-Driven Execution"
---

Invoke the `allrounder-workflow` skill using **`karpathy-guidelines`** (from `multica-ai/andrej-karpathy-skills`, Phases 2, 3, 5 & 7).

### Plain-English Purpose
Prevent the four most common AI coding mistakes: silent guessing, over-engineering, messy drive-by edits to unrelated code, and unverified "done" claims.

### Step-by-Step Rules
1. **Think Before Coding (*Don't assume. Don't hide confusion.*):** Explicitly state assumptions and surface ambiguities before editing; ask instead of guessing.
2. **Simplicity First (*Minimum code that solves the problem.*):** Reject speculative abstractions, premature helpers, or unrequested configurability.
3. **Surgical Changes (*Touch only what you must. Clean up only your own mess.*):** Match existing style, leave unrelated adjacent code and comments untouched, and remove only dead imports/code introduced by your own diff.
4. **Goal-Driven Execution (*Define success criteria. Loop until verified.*):** Convert vague requests into concrete failing tests/checks first, then iterate until verified green.

### User Narration & Next Step
- **Step:** Phase 2–7 (Surgical Diff & Simplicity Rules) — summarize what this command checked/produced.
- **`Next ->`** Continue active coding (`/allrounder-p5`) or run fresh review (`/allrounder-p7`).
