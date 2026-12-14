---
name: allrounder-p5-execute
description: Phase 5 (Test-First Execution & Managed Harness Loop): Write failing test/repro first, apply smallest-change ladder with zero stubs, and obey Two-Strike Reset and ContinueGate.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 0-3)
allowed-tools: read_file write_file edit_file run_command
---

# Phase 5: Test-First Execution & Managed Harness Loop (`L0–L3`)

Use this modular skill for all coding and bug-fix execution (`tdd`, `systematic-debugging`, `diagnosing-bugs`, `figure-it-out`, `code-simplify`).

## Checklist
1. **Test / Repro First (`Red -> Green` + `prove-it`):** Write a failing test or deterministic reproduction *before* editing implementation code; verify it fails for the right reason (or on a planted bug before trusting a pass). Never substitute mocks/stubs for the behavior under test; route verification runs through `allrounder.py prove-run` per [verification-gate.md](../allrounder-workflow/references/verification-gate.md); prefer `node <entry>` over `npx` shims where `/usr/bin/env` is absent. For stateful/high-risk Lanes 2–3 blocks, check the **6 formal properties** (`States`, `Transitions`, `Preconditions`, `Postconditions`, `Invariants`, `Liveness`).
2. **Smallest-Change & Surgical Ladder (`karpathy-guidelines` + `ponytail`):** Prefer deleting/simplifying (`subtract-before-you-add`) over speculative abstractions. Touch only what you must—zero drive-by refactoring, clean up only dead imports/code your own diff created, zero `TODO`/`FIXME`/`pass` stubs, never edit binary/compiled assets, and preserve unrelated existing comments/docstrings. Ask the two gate questions: *would a senior engineer call this overcomplicated?* and *does every changed line trace to the request?* Worked ❌/✅ pairs: [behavioral-examples.md](./references/behavioral-examples.md).
3. **Two-Strike Reset & `ContinueGate`:** If **2 consecutive** edit-and-test repairs fail, stop patching—rethink the root cause or `/rewind` / `/clear`. Respect token/budget/rework limits (`ContinueGate`).

## Exit Gate
Targeted tests/repro pass cleanly with zero stubs and minimal diff scope. Proceed to `allrounder-p6-verify`.

## Sources and References (Vendor Provenance)
- `test-driven-development` — `vendor/upstream/obra__superpowers/skills/test-driven-development/SKILL.md`
- `systematic-debugging` — `vendor/upstream/obra__superpowers/skills/systematic-debugging/SKILL.md`
- `diagnosing-bugs` — `vendor/upstream/mattpocock__skills/skills/engineering/diagnosing-bugs/SKILL.md`
- `code-simplify` — `vendor/upstream/addyosmani__agent-skills/skills/code-simplification/SKILL.md`

## User Narration & Commands
Explain test-first progress and minimal diff applied, list useful commands (`/allrounder-systematic-debugging` root-cause trace, `/allrounder-prove-it` planted-bug verification + `verify-ledger`, `/allrounder-code-simplify` prune complexity, `/allrounder-check-careful` destructive-cmd guard), and state **`Next ->`** Phase 6 (`/allrounder-p6`).
