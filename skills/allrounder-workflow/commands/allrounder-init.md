---
description: "Init Project (after installing plugins): Interactively ask multiple-choice questions with recommendations, then create/update directory structure, AGENTS.md, CLAUDE.md, and ignore files"
---

Invoke the `allrounder-setup` skill (`skills/allrounder-setup/SKILL.md`) to **initialize the current project directory** for the Allrounder Workflow.

### Plain-English Purpose
After installing the Allrounder plugin/skills into your environment (`/allrounder-setup`), run **`/allrounder-init`** inside any project folder. The agent first inspects the repo quickly, asks all necessary setup choices using an interactive multiple-choice UI with recommended defaults, and then creates or safely updates the project files.

### Step 1 — Ask All Necessary Questions First (Interactive UI + Recommendations)
Do **not** ask which harness is running—auto-detect your active harness automatically (or let `--target auto` resolve it). Unless the user has already provided all choices explicitly, **use your interactive multiple-choice UI (`ask_question` / `AskUserQuestion`) all at once** with the `(Recommended)` option listed first:

1. **Target Project Profile (`--profile`):**
   - `Auto-detect from project files (Recommended)` *(mention detected profile if visible, e.g. `web`, `android`, `backend`)*
   - `Web / SaaS / PWA (web)`
   - `Android (android)` / `macOS / Apple (macos)`
   - `Desktop / Backend / CLI / Scripts (desktop / backend / scripts)`
   - `AI / Agent / RAG / MCP / Eval (ai)`
2. **Specification Template (`SPEC.md`):**
   - `Yes — Create starter SPEC.md if missing (Recommended)`
   - `No — Skip SPEC.md for now (create ledger & rules only)`
3. **Project-Local Harness Installation (`--target auto` & `--mode`):**
   - `Use global/environment plugin only — keep repo clean (Recommended)`
   - `Symlink project-local skills & commands for auto-detected harness`
   - `Copy standalone skills & commands into project`
4. **Update Mode & Preview:**
   - `Create missing files & safely merge Allrounder block into existing AGENTS.md / CLAUDE.md / GEMINI.md / ignore files (Recommended)`
   - `Run --dry-run preview first before writing any files`

### Step 2 — Run the Initializer Script
Translate the user's selections into `init-project.py` (never using interactive terminal prompts inside agent shells; pass flags directly):
```bash
python3 skills/allrounder-setup/scripts/init-project.py --project-dir . [--profile <p>] [--with-spec] [--with-hooks] [--target <t> --mode <symlink|copy>] [--dry-run]
```

### Step 3 — Report & Verify
- Run `python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .` (or installed `skills/allrounder-workflow/bin/allrounder.py` in external repos).
- Report `ECOSYSTEM_TOOLS.md` findings (strict token-saving CLI/MCP/skills and phase-routed tools/skills) alongside `Created`, `Updated`, and `Unchanged` files, confirming existing user rules in `AGENTS.md` / `CLAUDE.md` / `.gitignore` were preserved.
- **`Next ->`** Start working with `/allrounder` (end-to-end adaptive pipeline) or `/allrounder-p1` (health check), `/allrounder-restructure` (organize messy directories), or `/allrounder-p2` (task triage).
