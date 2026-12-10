---
description: "Arena (from pstack): Run a blinded multi-option / cross-vendor evaluation rubric to pick the best design or solution"
---

Invoke the `allrounder-workflow` skill using the **`arena`** pattern (from `plugins/pstack`, Phases 4 & 6).

### Plain-English Purpose
When a design or AI solution has competing approaches, compare them fairly using a **blinded rubric** instead of gut feeling.

### Step-by-Step Instructions
1. Define 2+ candidate designs, prompts, or implementations for the same task.
2. Strip identifying labels so the evaluation is **blinded** against bias.
3. Score every candidate against explicit criteria (correctness, simplicity, maintainability, runtime/token cost, edge-case safety).
4. Pick the winner with documented evidence and record why alternatives were rejected.

### User Narration & Next Step
- **Step:** Phase 4 (Blinded Design Evaluation) — summarize what this command checked/produced.
- **`Next ->`** Record winning architecture, update `SPEC.md`/ADR, and proceed to Phase 5 (`/allrounder-p5`).
