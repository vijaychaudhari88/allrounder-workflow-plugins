---
description: "To Questionnaire (from mattpocock/skills): Turn ambiguous requirements into a crisp, fast multiple-choice questionnaire"
---

Invoke the `allrounder-workflow` skill using **`to-questionnaire`** (from `mattpocock/skills`, Phase 3).

### Plain-English Purpose
Instead of writing a wall of text when requirements are unclear, ask crisp multiple-choice questions with a recommended default.

### Step-by-Step Instructions
1. Identify the 2–4 decisions that actually block design or implementation.
2. Phrase each as a concise multiple-choice question with a `(Recommended)` option first (using `ask_question` when interactive).
3. Record the user's answers directly into `SPEC.md` or `CONTEXT_LEDGER.md`.

### User Narration & Next Step
- **Step:** Phase 3 (Structured Questionnaire) — summarize what this command checked/produced.
- **`Next ->`** Feed user answers into `/allrounder-to-spec` to lock `SPEC.md`.
