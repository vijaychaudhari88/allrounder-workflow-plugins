---
name: allrounder-p7-review
description: Phase 7 (Independent Fresh-Context Review & Bounded Fix Loop): Freeze edits, spawn clean-context Goldfish/specialist reviewers, keep Spec vs Standards unmerged, prune bloat, cap at 5 rounds.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 1-3)
allowed-tools: read_file edit_file run_command invoke_subagent
---

# Phase 7: Independent Fresh-Context Review & Bounded Fix Loop (`L1–L3`)

Use this modular skill for **Lanes `1–3`** (`check-freeze`, `egm-review-loop`, `egm-resolve`, `egm-drift-report`, `interrogate`, `unslop`, `ui-unslop`, `receiving-code-review`).

## Checklist
1. **Freeze & Clean Context (`Goldfish`):** Pause edits (`check-freeze`) and spawn fresh-context reviewers (`omitClaudeMd` / clean subagent) with zero prior chat bias. If the harness caps subagent nesting (e.g., depth 1), run the review in this fresh context and record fan-out as `N/A`.
2. **Unmerged Review Axes:**
   - **Spec Compliance:** Does it fulfill `SPEC.md` / user requirements (`comprehension` test)?
   - **Engineering Standards:** Fan out specialist auditors (`structural`, `style`, `design_critic`, `security-auditor`, `accessibility-auditor`, `web-performance-auditor`). For UI changes, run the 9-pass redline audit in [ui-redline-passes.md](./references/ui-redline-passes.md) (and [rtl-checklist.md](./references/rtl-checklist.md) when RTL is supported).
3. **Evidence-Only Findings, Receipt Audit & Cleanup:** Report only `path:line` or repro-proven issues (`interrogate`), audit `proof-receipt.json` commands against `SPEC.md` acceptance criteria to catch semantic proxies (`eslint`/`tsc`/mocks) and reject rationalizations ([verification-gate.md](../allrounder-workflow/references/verification-gate.md)), and prune AI bloat (`unslop` / `comment-sicko`). Check the four behavioral anti-patterns (silent assumptions, single-caller abstractions, drive-by edits, unverifiable goals) against [behavioral-examples.md](../allrounder-p5-execute/references/behavioral-examples.md). For diffs, trace **changed files → graph nodes → 1-hop callers/callees → affected layers → risk** (complexity × blast radius) before signing off. Any edit in `P7` invalidates the `P6` receipt and requires a fresh `prove-run`.
4. **Bounded Fix Loop (`<=5` rounds):** Target 2 consecutive clean rounds (`egm-review-loop`); trigger circuit breaker at 5 rounds with `"Rulings I made"` escalation and update `Spec Delta` / `egm-drift-report`.

## Exit Gate
Fresh-context review passes both `Spec` and `Standards` within `<=5` rounds. Proceed to `allrounder-p8-security`.

## Sources and References (Vendor Provenance)
- `egm-review-loop` — `vendor/upstream/google__elephant-goldfish-model/skills/egm-review-loop/SKILL.md`
- `egm-resolve` — `vendor/upstream/google__elephant-goldfish-model/skills/egm-resolve/SKILL.md`
- `egm-drift-report` — `vendor/upstream/google__elephant-goldfish-model/skills/egm-drift-report/SKILL.md`
- `receiving-code-review` — `vendor/upstream/obra__superpowers/skills/receiving-code-review/SKILL.md`
- Diff impact analysis format — `vendor/upstream/Egonex-AI__Understand-Anything/understand-anything-plugin/skills/understand-diff/SKILL.md`

## User Narration & Commands
Summarize `Spec` vs `Standards` review findings (`path:line`) and fix rounds used, list useful commands (`/allrounder-check-freeze` lock edits during review, `/allrounder-ui-unslop` 9-pass UI + RTL polish audit, `/allrounder-unslop` prune code bloat, `/allrounder-egm-review-loop` fresh-context review cycle), and state **`Next ->`** Phase 8 (`/allrounder-p8`).
