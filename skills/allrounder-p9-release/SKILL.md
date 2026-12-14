---
name: allrounder-p9-release
description: Phase 9 (Release, Telemetry, SRE Replay & Compound Learning): Emit HEAD-bound ship receipt, update CONTEXT_LEDGER.md, track shortcut debt, and convert /retro lessons into lints/hooks.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 0-3)
allowed-tools: read_file edit_file write_file run_command
---

# Phase 9: Release, Telemetry, SRE Replay & Compound Learning (`L0–L3`)

Use this modular skill to close every task cleanly (`show-me-your-work`, `finishing-a-development-branch`, `handoff`, `retro`, `ponytail-debt`).

## Checklist
1. **`HEAD`-Bound Ship Receipt (`show-me-your-work` & `CLAIM` Gate):** Enforce Step 5 (`CLAIM`) of [verification-gate.md](../allrounder-workflow/references/verification-gate.md)—never claim completion without fresh `prove-run` + `check-gate --lane <N>` confirmation, exact observed pass/fail/skip counts, and `git rev-parse --short HEAD` (plus `finishing-a-development-branch` cleanup if on a feature branch).
2. **Ledger & Debt Tracking:** Update all 6 sections of `CONTEXT_LEDGER.md` (`handoff`), materialize `verify/ledger.tsv` with `allrounder.py verify-ledger --from-artifacts --sync` before the final gate, and record any intentional shortcuts with `shortcut: <ceiling>, <trigger>` (`ponytail-debt`).
3. **Compound Learning (`/retro`):** Convert recurring friction or review catches into permanent lints, tests, pre-commit hooks, or skill rules (`encode-lessons-in-structure`).

## Exit Gate
Verification receipt is bound to current code state, `CONTEXT_LEDGER.md` is updated, and `/retro` improvements are codified.

## Sources and References (Vendor Provenance)
- `finishing-a-development-branch` — `vendor/upstream/obra__superpowers/skills/finishing-a-development-branch/SKILL.md`
- `retro` — `vendor/upstream/mattpocock__skills/skills/engineering/retro/SKILL.md`
- `ponytail-debt` — `vendor/upstream/DietrichGebert__ponytail/` (see `scripts/` and `skills/`; no `SKILL.md` at root)

## User Narration & Commands
Present the `HEAD`-bound verification receipt and updated ledger summary, list useful closing commands (`/allrounder-show-me-your-work` full proof trail, `/allrounder-retro` turn recurring catches into hooks/lints, `/allrounder-finishing-a-development-branch` merge/PR cleanup, `/allrounder-ponytail-debt` list tracked shortcuts), and state **`Next ->`** ready to commit/PR (or start next task).
