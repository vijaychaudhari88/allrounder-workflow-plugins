---
name: allrounder-p2-triage
description: Phase 2 (Intake, Triage & Knowledge Discovery): Classify task Lane (0-3) and Target Profile (web, android, macos, desktop, backend, script, ai, game, custom), check .out-of-scope/, and locate reuse targets via maps/graphs before reading raw files.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 0-3)
allowed-tools: read_file run_command
---

# Phase 2: Intake, Triage & Knowledge Discovery (`L0–L3`)

Run this modular skill after Phase 1 to match workflow depth to task risk and prevent wasted file reads (`egm-lite`, `blast-radius`, `ketchup`).

## Checklist
1. **Classify Lane & Profile:** Run `python3 skills/allrounder-workflow/bin/allrounder.py classify --task "<summary>"`.
   - `Lane 0` (`<=100`L, `<3` files, clear) -> `P1, P2, P5, P6, P8, P9`.
   - `Lane 1` (standard feature/bug) -> `P1, P2, P5, P6, P7, P8, P9`.
   - `Lane 2` (major/greenfield/auth/payments/schema/ambiguous) -> `P1–P9`.
   - `Lane 3` (AI/Agent/RAG/MCP/Eval) -> `P1–P9` + `>=20`-case eval lock.
2. **Rejection Ledger Check:** Check `.out-of-scope/*.md` (if present) so previously rejected ideas are not re-proposed.
3. **Locate Before Reading (Strict Token-Saver Priority):** Search via installed token-saving tools listed in `ECOSYSTEM_TOOLS.md` first, when that file exists (`graphify query`, `jcodemunch`, `qmd`, `agy-fast_fast` `batch_search`/`quick_outline`, `rg --files`), use `graphify query` only when a graph exists (otherwise `rg --files`), then read only targeted `<=200`-line ranges or `# Heading` sections (`md-section`). Improvise phase execution to use any installed domain skills or MCPs (e.g., `browser_mcp`, `context7`).
4. **Impact & Uncertainty:** Map callers/dependents (`blast-radius`) and tag unconfirmed assumptions `[⚠️ UNVERIFIED]`.

## Exit Gate
Lane `0–3`, Target Profile (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`), and reuse/impact map locked. (Lanes `0–1` jump to `allrounder-p5-execute`; Lanes `2–3` go to `allrounder-p3-spec`.)

## Sources and References (Vendor Provenance)
- `egm-lite` — `vendor/upstream/google__elephant-goldfish-model/skills/egm-lite/SKILL.md`

## User Narration & Commands
Explain the chosen Lane (`0–3`), Target Profile (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`), and reuse findings (`blast-radius`), list useful commands (`/allrounder-ketchup` catch up on changes, `/allrounder-blast-radius` trace callers, `/allrounder-p2` re-triage), and state **`Next ->`** Phase 3 (`/allrounder-p3` for Lanes `2–3`) or Phase 5 (`/allrounder-p5` for Lanes `0–1`).
