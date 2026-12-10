---
description: "Phase 1 (Project & Environment Health Check): Verify workspace rules, ignore files, temp dirs, and tooling before touching any code"
---

Invoke the `allrounder-workflow` skill at **Phase 1: Substrate Readiness & Governance** (runs on **all tasks**, Lanes `0–3`).

### Plain-English Purpose
Before reading lots of files or writing code, make sure your workspace is healthy, safe, and won't waste AI tokens or accidentally leak large/secret files into git.

### Step-by-Step Instructions
1. **Run the workspace doctor check:**
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .
   ```
   *(If running from an external project without a local `skills/` directory, invoke your installed copy at `~/.config/opencode/skills/allrounder-workflow/bin/allrounder.py` or `~/.gemini/skills/allrounder-workflow/bin/allrounder.py`.)*
   - *What this checks:* Verifies that required workspace governance files, ignore rules, and tools exist.
   - *If starting a brand-new project:* Run `python3 skills/allrounder-workflow/bin/allrounder.py scaffold --dest <project-dir> --target <web|android|macos|desktop|backend|script|ai|custom>` to generate starter `AGENTS.md`, `CONTEXT_LEDGER.md`, `.ignore`, and `.agentignore` (Lane 1 is the default; `--lane 2` also adds `SPEC.md` and `SUBAGENT_BRIEF.md`).
2. **Verify agent instruction & state files:**
   - Confirm `AGENTS.md` (and `CLAUDE.md` if present) stays **static** during the session and **under `200` lines** (so the AI prompt cache is not invalidated).
   - Confirm `CONTEXT_LEDGER.md` exists with its **6 required sections** (`Modified Files`, `Active Modules`, `Active Errors`, `Architectural Invariants`, `Pending Tasks`, `Operational Constraints`).
3. **Verify ignore boundaries & safe environment:**
   - Confirm `.gitignore`, `.ignore`, and `.agentignore` exclude dependency/vendor trees, raw graph dumps (`**/graphify-out/`), `node_modules/`, lockfiles, and secrets.
   - Confirm commands run non-interactively (`PAGER=cat`, no interactive editors like `vim`/`less`, temp files go to `$TMPDIR`, never `/tmp`).
   - If spawning child subagents, ensure heavy `SessionStart` bootstrap hooks are skipped via `session.parentID` so subagents stay fast.

### Exit Gate (When Is Phase 1 Done?)
Report the exact output of `allrounder.py doctor --root .` and confirm all hygiene checks pass before moving to Phase 2 (`/allrounder-p2`).

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 1/9 (Workspace Health Check) — why workspace rules, ignores, and token-savers were verified.
- **Useful Slash Commands Here:** `/allrounder-init` (initialize project & scan installed tools/token-savers), `/allrounder-restructure` (organize messy folders/vaults into Sequences/Shelves/Catalogs).
- **`Next ->`** Proceed to Phase 2 (`/allrounder-p2`) to size the task (`Lane 0–3`) and locate files to reuse.
