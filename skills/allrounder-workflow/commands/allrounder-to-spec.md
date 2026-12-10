---
description: "To Spec (from mattpocock/skills): Convert rough ideas, chats, or requirements into a structured 1-page SPEC.md"
---

Invoke the `allrounder-workflow` skill using **`to-spec`** (from `mattpocock/skills`, Phase 3).

### Plain-English Purpose
Turn scattered discussion or rough notes into a clear, testable 1-page specification.

### Step-by-Step Instructions
1. Use `skills/allrounder-workflow/templates/SPEC.template.md` (or write a delta `SPEC-<change>.md` if `SPEC.md` already exists).
2. Write concrete `When/If -> The system shall` acceptance criteria, explicit `Non-Goals`, and target verification commands.
3. Confirm approval with the user before moving to Phase 4/5.

### User Narration & Next Step
- **Step:** Phase 3 (Spec Lock) — summarize what this command checked/produced.
- **`Next ->`** Wait for user approval (or `/allrounder-plan-review`), then run Phase 4 (`/allrounder-p4`).
