# Subagent Execution / Review Brief

Use this template for every delegated worker or independent `Goldfish` reviewer (subagents do not automatically inherit parent slash-command skills or full chat history).

---

## Mode (`Implementation Worker` | `Research Auditor` | `Goldfish Reviewer`)
- **Rule for `Goldfish Reviewer`:** Inspect ONLY `Artifact + Spec/Contract + Diff + Raw Oracle Output`. Do **not** inherit the builder's narrative reasoning or pass/fail self-report.

## Scope & Boundaries
- **Allowed Paths / Worktree:** `<exact repo/worktree path and disjoint globs>`
- **Disallowed Actions:** Do not spawn nested subagents, push branches, edit unrelated files, or weaken/delete test assertions.
- **Target Profile & Environment:** `<platform, OS/Termux constraints, exact run/test commands>`

## Acceptance Contract
- `<AC-1, AC-2, or exact review rubric / Standards + Spec axes>`

## Required Output Format
1. Write full verbose logs or detailed findings to `<artifact_output_path>` (or `$TMPDIR` log).
2. Return to the orchestrator **under 15 lines**:
   - Status (`PASS` | `FAIL` | `BLOCKED`)
   - Concrete `path:line` evidence or failing test reproduction
   - `Ruling:` / unresolved `shortcut:` or `[UNVERIFIED]` items (if any)
