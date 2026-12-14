---
name: allrounder-p1-substrate
description: Phase 1 (Substrate Readiness & Governance): Verify workspace rules, static AGENTS.md <200 lines, CONTEXT_LEDGER.md, ignore boundaries, and non-interactive shell settings before touching code.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 0-3)
allowed-tools: read_file run_command
---

# Phase 1: Substrate Readiness & Governance (`L0–L3`)

Run this modular skill at the start of any task or unfamiliar repo (`egm-bootstrap`, `diagnosing-superpowers`).

## Checklist
1. **Doctor / Scaffold:** Run `python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .` (or installed `allrounder-workflow/bin/allrounder.py`; use `scaffold --dest <dir> --target <web|android|macos|desktop|backend|script|ai|custom>` for new projects). Check `ECOSYSTEM_TOOLS.md` if present and activate detected skills/MCPs/CLI tools—**strictly using all detected token-saving CLI/MCP/skills** when installed (e.g. `rtk`, `graphify`, `qmd`, `agy-fast_fast`, `jcodemunch`).
2. **Prefix-Cache Discipline:** Keep `AGENTS.md` / `CLAUDE.md` static and strictly `< 200` lines; store mutable state only in `CONTEXT_LEDGER.md` (6 sections).
3. **Ignore Boundaries:** Verify `.gitignore`, `.ignore`, and `.agentignore` exclude large/reference dirs, `**/graphify-out/`, raw `graph.json`, `node_modules/`, lockfiles, binaries, and secrets.
4. **Non-Interactive & Subagent Hygiene:** Enforce `PAGER=cat`, `TQDM_DISABLE=1`, temp files in `$TMPDIR` (never `/tmp`), and skip heavy `SessionStart` bootstrap in child subagents via `session.parentID`. Before dispatching an exploration subagent, generate compact deterministic context (file tree, entry points, exports/imports) with a script instead of letting the agent burn tool calls exploring.
5. **ICM Layout & Restructure Mode:** Organize greenfield or messy repos using the 3 ICM primitives—**Sequences** (numbered stages), **Shelves** (uniformly-shaped files), and **Catalogs** (compact `INDEX.md`/`README.md` maps). For unstructured repos/vaults, run `/allrounder-restructure` (audit → classify → dry-run migration map → confirm → `git mv`).
6. **Derived-Artifact Freshness:** Before trusting a generated graph/mapping/receipt, compare its recorded commit to `HEAD` (`git diff --name-only <graph-commit> HEAD -- .` plus cached, working-tree, and untracked checks) and ignore generated data directories. A commit-hash mismatch alone is not stale when the project-scoped diff is empty; warn best-effort when the recorded commit cannot be resolved.

## Exit Gate
`allrounder.py doctor` passes cleanly before moving to Phase 2 (`allrounder-p2-triage`).

## Sources and References (Vendor Provenance)
- `using-git-worktrees` — `vendor/upstream/obra__superpowers/skills/using-git-worktrees/SKILL.md`
- `egm-lite` — `vendor/upstream/google__elephant-goldfish-model/skills/egm-lite/SKILL.md`
- ICM layout primitives — `vendor/upstream/RinDig__icm-architect/SKILL.md`
- Graph freshness preflight & deterministic preprocessing — `vendor/upstream/Egonex-AI__Understand-Anything/understand-anything-plugin/skills/understand-diff/SKILL.md`

## User Narration & Commands
Briefly state workspace health (`AGENTS.md`, ignore rules, active `ECOSYSTEM_TOOLS.md` token-savers), useful commands (`/allrounder-init` setup/scan project, `/allrounder-restructure` tidy messy repos/vaults, `/allrounder-p1` re-run health check), and **`Next ->`** Phase 2 (`allrounder-p2-triage` / `/allrounder-p2`).
