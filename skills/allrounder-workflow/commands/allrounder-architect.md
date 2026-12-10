---
description: "Architect (from pstack): Trace touched systems, sketch 2 design shapes, and pick the cleanest single-owner architecture before coding"
---

Invoke the `allrounder-workflow` skill using the **`architect`** pattern (from `plugins/pstack`, Phase 4).

### Plain-English Purpose
Prevent locking in a messy architecture by thinking through module shapes *before* writing implementation code.

### Step-by-Step Instructions
1. Trace every system, file, API, and state boundary this change will touch.
2. Sketch **two different structural shapes** (types, function signatures, module boundaries, data flow).
3. Pick the shape where:
   - Each piece of state has **one clear owner**.
   - Each task has **one canonical way** to be done.
   - Callers need to know **the least** about internal details.
4. If workarounds keep repeating during coding, stop patching and redesign the shape.
5. For large or contested designs, run `/allrounder-arena` instead of sketching alone.

### User Narration & Next Step
- **Step:** Phase 4 (2-Shape Architecture Selection) — summarize what this command checked/produced.
- **`Next ->`** Break down tasks via `/allrounder-to-tickets` and proceed to Phase 5 (`/allrounder-p5`).
