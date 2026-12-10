---
description: Run the complete 9-phase Allrounder AI Agentic Coding Workflow from start to finish (self-contained, works for any app, script, or AI project)
---

Invoke the `allrounder-workflow` skill (`skills/allrounder-workflow/SKILL.md`) and guide the user through the **entire 9-phase Allrounder Workflow**, explaining each active step clearly without assuming prior knowledge.

### How This Workflow Adapts to Task Size (Lanes 0–3)
Before doing heavy work, automatically pick the right Lane in Phase 2:
- **Lane 0 (Quick Fix / Single Script):** Typos, small config edits, or single-file scripts (`<=100` lines, `<3` files). Skips heavy specs and runs only the fast essential phases (`P1, P2, P5, P6, P8, P9`).
- **Lane 1 (Standard Feature / Bug):** Clear multi-file change. Adds independent fresh-context review (`P1, P2, P5, P6, P7, P8, P9`).
- **Lane 2 (Major / Greenfield / High-Risk Architecture):** New apps, auth/payments, database migrations, cross-platform work, or unclear requirements. Runs all `9` phases (`P1–P9`).
- **Lane 3 (AI / Agent / RAG / MCP / Data):** Prompt, model, agent, or retrieval work. Runs all `9` phases (`P1–P9`) and locks a `>=20`-case offline evaluation dataset *before* tuning anything.

### Step-by-Step Execution Order
1. **Phase 1 — Project & Environment Health Check:** Run `python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .`. Confirm `AGENTS.md` is static and under `200` lines, `CONTEXT_LEDGER.md` has its 6 state sections, `.gitignore`/`.ignore` protect large/secret files, and non-interactive env settings (`PAGER=cat`, `$TMPDIR`) are active.
2. **Phase 2 — Task Sizing, Platform Selection & Reuse Search:** Run `python3 skills/allrounder-workflow/bin/allrounder.py classify --task "<task summary>"` to lock the **Lane (`0–3`)** and **Target Profile (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`)**. Check `.out-of-scope/` (already-rejected ideas) and search existing maps/graphs (`docs/ / README.md`, `graphify query`, `rg --files`) using targeted `<=200`-line file reads so you reuse existing code instead of reinventing it.
3. **Phase 3 — Requirements Clarification & Spec Lock (Lanes 2–3 only):** If anything is ambiguous, ask at most 2 concise rounds of questions. Then write and get approval on a 1-page `SPEC.md` (using `When/If -> The system shall` acceptance criteria + explicit `Non-Goals`), or for Lane 3 lock a `>=20`-case offline eval baseline *before* editing prompts/retrievers.
4. **Phase 4 — Task Breakdown & Safe Workspace Isolation (Lanes 2–3 only):** Break the spec into an ordered, non-circular task graph with clear file ownership (`disjoint write globs`) so parallel workers never overwrite each other. Isolate parallel work in `git worktree` folders (checking `.gitignore`), save progress in `CONTEXT_LEDGER.md`, and run `/clear` so coding starts with a clean context window.
5. **Phase 5 — Test-First Coding & Safe Retry Loop:** Write a failing test or reproducible failure *before* editing production code. Make the smallest clean change that solves the problem (no `TODO`/`FIXME` placeholders, no editing binary assets). **Two-Strike Reset:** if 2 consecutive edit attempts fail, stop patching—reset/rethink the root cause. Respect budget/rework limits (`ContinueGate`).
6. **Phase 6 — Platform Runtime Verification:** Run the real verification checks for the chosen Target Profile (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`)—e.g., browser A11y/console/Playwright for web, `./gradlew` + `adb` for android, `swift test`/`xcodebuild` for macos, strict build/headless tests for desktop/backend, `bash -n`/`--dry-run` in `$TMPDIR` for script, or paired A/B offline evals for ai. Never delete or weaken test assertions just to pass (`floor-guard`).
7. **Phase 7 — Fresh-Context Independent Review (Lanes 1–3):** Freeze edits temporarily and spawn a fresh reviewer with *no prior conversation bias* ("Goldfish" clean context). Review **requirements compliance** ("did we build what was asked?") separately from **code standards** ("is it clean, safe, and maintainable?"). Report only reproduction-proven issues, prune AI bloat (`unslop`), and cap fix-and-recheck cycles at 5 rounds.
8. **Phase 8 — Security, Privacy, Egress Firewall & Quality Gate:** Run `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger` and any repo check script if present. Verify no secrets/API keys, PII leaks, prompt injections, deleted assertions, or ignored/large directories (large/reference dirs, `**/graphify-out/`) are staged.
9. **Phase 9 — Verified Release Receipt & Compound Learning:** Record verification results bound to the exact git `HEAD` commit after the final edit, update `CONTEXT_LEDGER.md` with current state/any remaining work, and convert any recurring mistakes or manual lessons (`/retro`) into permanent automated lints, hooks, or skill checks.

Always give the user a concise **4-part update at every step**:
1. **Current Step & Why:** `Phase <N>/9 (<Name>)` [Lane `<0–3>`, Profile `<web|android|macos|desktop|backend|script|ai|game|custom>`] + 1-line purpose.
2. **Useful Slash Commands & Tools Here:** `1–3` `/allrounder-*` commands (and active `ECOSYSTEM_TOOLS.md` tools) with a short explanation of what each is for.
3. **Result / Exit Gate:** What just ran and passed.
4. **Next Step (`Next ->`):** Exact next phase/command and whether approval is needed before proceeding.
