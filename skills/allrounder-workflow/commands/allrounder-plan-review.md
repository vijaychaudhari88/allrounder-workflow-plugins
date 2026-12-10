---
description: Interactive or Markdown 4-Verb Plan & Diff Review (STRIKE / REPLACE / COMMENT / APPROVE) with round-over-round delta checks for Phase 3 specs and Phase 7 diffs.
---

# Allrounder Plan & Diff Review (`/allrounder-plan-review`)

Use this command before locking `SPEC.md` (`P3`) or approving a multi-file diff (`P7`) to keep feedback surgical, unambiguous, and token-efficient.

## Annotation Verbs (4-Verb Protocol)
When reviewing a plan, spec, or diff, classify every revision note into one of four verbs:
1. **`STRIKE` (`[STRIKE @L<start>-<end>: <reason>]`):** Cross out and remove out-of-scope sections or tasks.
2. **`REPLACE` (`[REPLACE @L<start>-<end>: "<old>" -> "<new>"]`):** Exact drop-in replacement for ambiguous criteria or contracts.
3. **`COMMENT` (`[COMMENT @L<line>: <question/concern>]`):** Targeted clarification without rewriting surrounding prose.
4. **`APPROVE` (`[APPROVE]`):** Explicit sign-off unlocking the next phase (`P4` or `P8`).

## Steps
1. **Check External `plannotator` Hook/CLI:** If `plannotator` appears in `ECOSYSTEM_TOOLS.md`, hand off `SPEC.md` / plan / `git diff` to `plannotator` for visual annotation first.
2. **Surface Round-Over-Round Plan Diff:** On revision rounds (`R >= 2`), show only what changed since the previous draft (`git diff` or delta summary) so reviewers do not re-read unchanged sections.
3. **Apply & Re-Verify:** Apply accepted `STRIKE` and `REPLACE` edits cleanly, resolve open `COMMENT` items, then verify:
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger
   ```

### User Narration & Next Step
- **Step:** Phase 3 / 7 (4-Verb Plan & Diff Review) — summarize what this command checked/produced.
- **`Next ->`** If `SPEC.md` approved -> Phase 4 (`/allrounder-p4`); if code diff approved -> Phase 8 (`/allrounder-p8`).
