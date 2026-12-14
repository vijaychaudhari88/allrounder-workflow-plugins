---
name: allrounder-p4-architect
description: Phase 4 (Architecture Decomposition, DAG & Worktree Isolation): Sketch 2 shapes (architect), model domain/statecharts, split into disjoint write globs/worktrees, and /clear before coding.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 2-3)
allowed-tools: read_file write_file edit_file run_command
---

# Phase 4: Architecture Decomposition, DAG & Worktree Isolation (`L2–L3`)

Use this modular skill for **Lanes `2–3`** (`architect`, `arena`, `domain-modeling`, `statechart`, `to-tickets`, `using-git-worktrees`, `handoff`).

## Checklist
1. **Architect (`pstack`):** Trace every touched system, sketch **two structural shapes** (types, signatures, module boundaries), and pick the shape with single-owner state, one canonical way per task, and minimal caller coupling (escalate contested designs to `arena`).
2. **Domain & Statecharts:** Make illegal states unrepresentable (`domain-modeling`) and verify state transitions/error paths (`statechart`). When mapping code to business behavior, use the 3-level hierarchy **Domain → Flow → Step** (one level per artifact, no skipped levels, each step traceable to a code entry point).
3. **Acyclic DAG & Disjoint Isolation:** Break work into non-circular tasks (`to-tickets`), confirm each ticket's write globs cover everything it builds or imports and record dependency edges implied by imports (not just task text), assign **disjoint write globs** with explicit worker briefs (`SUBAGENT_BRIEF.template.md`), and isolate parallel branches in `git worktree`s (`.gitignore` verified). Verify commands must run without `node_modules/.bin` shims: prefer `node <entry>` or direct interpreters (Termux has no `/usr/bin/env`).
4. **Anchor & Clear:** Emit a `Ledger delta` in the P4 artifact (the orchestrator owns and updates `CONTEXT_LEDGER.md`) and run `/clear` (or `/compact` at `50%–60%`) before Phase 5.

## Exit Gate
Acyclic DAG ready, disjoint write globs/worktrees isolated, ledger anchored, and clean context prepared for `allrounder-p5-execute`.

## Sources and References (Vendor Provenance)
- `domain-modeling` — `vendor/upstream/mattpocock__skills/skills/engineering/domain-modeling/SKILL.md`
- `to-tickets` — `vendor/upstream/mattpocock__skills/skills/engineering/to-tickets/SKILL.md`
- `using-git-worktrees` — `vendor/upstream/obra__superpowers/skills/using-git-worktrees/SKILL.md`
- ICM layout / architect — `vendor/upstream/RinDig__icm-architect/SKILL.md`
- Domain → Flow → Step hierarchy — `vendor/upstream/Egonex-AI__Understand-Anything/understand-anything-plugin/agents/domain-analyzer.md`

## User Narration & Commands
Explain chosen structural shape, task split, and worktree isolation, list useful commands (`/allrounder-architect` compare 2 shapes, `/allrounder-to-tickets` break down tasks, `/allrounder-using-git-worktrees` isolate branches, `/allrounder-handoff` save clean reset state), and state **`Next ->`** `/clear` (if heavy context) and Phase 5 (`/allrounder-p5`).
