---
name: allrounder-setup
description: Install, link, verify, or uninstall the Allrounder modular skill pack and slash commands across Antigravity, Claude Code, Codex, Cursor, DeepSeek, Devin, Gemini CLI, Hermes, Kimi, OpenCode, and Windsurf.
license: MIT
compatibility: Platform-independent AAIF Skill; zero-dependency Python 3 installer
allowed-tools: read_file run_command write_file edit_file
---

# Allrounder Skill Pack Setup (`install-allrounder.py`)

Use this skill when setting up, linking, or verifying the **Allrounder Modular Skill Pack** on a new machine, project, or AI coding harness.

## 1. Run Safe Dry-Run First (Auto-Detects Current Harness)
By default `--target auto` automatically detects the running harness (`antigravity`, `claude`, `codex`, `cursor`, `deepseek`, `devin`, `gemini`, `hermes`, `kimi`, `opencode`, `windsurf`) via environment variables and config dirs. Preview before changing disk state:
```bash
python3 skills/allrounder-setup/scripts/install-allrounder.py --dry-run
```

## 2. Supported Targets & Modes
- `--target`: `auto` (default), `antigravity`, `claude`, `codex`, `cursor`, `deepseek`, `devin`, `gemini`, `hermes`, `kimi`, `opencode`, `windsurf`, or `all`
- `--scope`: `user` (default, installs under `$HOME` harness config) or `project` (installs inside `--project-dir`)
- `--mode`: `symlink` (default on POSIX/Termux, stays auto-synced) or `copy` (standalone copy installs also sync `allrounder.py` & `upstream_watch.py` under `allrounder-workflow/bin/`)
- `--uninstall`: cleanly removes only `allrounder-*` and `token-economy` links/copies created by this pack
- **Executable Runtime Hooks (`scripts/hooks/`):**
  - `check_careful.py` — `PreToolUse` / CLI destructive-command guard (`rm -rf /`, `git reset --hard`, `git push --force`)
  - `session_start_map.py` — `<=2KB` `SessionStart` context banner that automatically skips child subagents when `session.parentID` is set

## 3. Initialize a Target Project Directory (`/allrounder-init`)
Before running `init-project.py` interactively inside an agent chat, **ask all 4 setup questions at once via `ask_question`** (putting `(Recommended)` first):
1. **Target Profile:** `Auto-detect (Recommended)`, `Web`, `Android/macOS`, `Desktop/Backend/CLI/Scripts`, or `AI/MCP`.
2. **Starter `SPEC.md`:** `Yes — Create if missing (Recommended)` or `No — Skip`.
3. **Project-Local Harness Links:** `Environment plugin only (Recommended)`, `Symlink into project`, or `Copy standalone files into project` (+ target harness if selected).
4. **Apply vs Preview:** `Create missing & safely merge existing files (Recommended)` or `Dry-run preview first`.

Then execute with the matching flags (or `--interactive` in a human terminal):
```bash
python3 skills/allrounder-setup/scripts/init-project.py --project-dir <path> --dry-run
python3 skills/allrounder-setup/scripts/init-project.py --project-dir <path> [--profile <p>] [--with-spec] [--target <t>]
```
- **Creates if missing:** `.out-of-scope/README.md`, `docs/adr/README.md`, `GLOSSARY.md`, `SCOPE.md`, `CONTEXT_LEDGER.md`, `ECOSYSTEM_TOOLS.md`, optional `SPEC.md` (`--with-spec`), and `evals/cases/` (when `--profile ai`).
- **Scans & integrates installed ecosystem:** Automatically discovers installed external skills, CLI tools, and MCP servers—routing them into appropriate workflow phases (`P1–P9`) inside `ECOSYSTEM_TOOLS.md` and enforcing strict priority use of any detected token-saving CLI/MCP/skills (`rtk`, `graphify`, `qmd`, `agy-fast_fast`, `jcodemunch`, etc.).
- **Creates or idempotently updates:** `AGENTS.md`, existing non-symlink `CLAUDE.md` / `GEMINI.md`, `.gitignore`, `.ignore`, and `.agentignore` using managed `allrounder-workflow` blocks without deleting existing user rules.
- **Optional project harness install:** Pass `--target <harness|all>` to also link project-local skills and slash commands.

## 4. Zero-Clone Plugin Updates (`/allrounder-update`)
- **Plugin Users (Default — Delta-Update Without Repo Clone):** Check (`--check`) or download only SHA-256-changed skill/command/runtime files from `vijaychaudhari88/allrounder-workflow-plugins`:
  ```bash
  python3 skills/allrounder-setup/scripts/install-allrounder.py --check --target auto --prune
  python3 skills/allrounder-setup/scripts/install-allrounder.py --update --target auto --prune
  ```
- **Maintainer Mode (Optional — Zero-Clone Upstream Watch):** Probe `skills/allrounder-workflow/upstream-sources.json` via `git ls-remote` / compare API; flag **only** changes touching adopted mechanisms:
  ```bash
  python3 skills/allrounder-workflow/bin/allrounder.py check-upstream --root . --force
  python3 scripts/vendor_upstream.py  # refresh the pinned adopted-source snapshot
  ```

## 5. Post-Install Verification
1. Verify all modular skills and links pass:
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root .
   ```
2. Run the workspace doctor check in the target project:
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .
   ```

## 6. Self-Explaining Guidance to the User
After setup or init, summarize concisely:
- **What Ran:** Which harness skills/commands were linked/updated or what project files + `ECOSYSTEM_TOOLS.md` were configured.
- **Slash Commands & What Each Is For:**
  - `/allrounder` — Run the full adaptive 9-phase workflow on a task.
  - `/allrounder-init` — Scan workspace tools/token-savers and initialize project rules & ledger.
  - `/allrounder-p1` .. `/allrounder-p9` — Run an individual phase step-by-step.
  - `/allrounder-update` — Zero-clone monthly upstream check and SHA-256 delta update.
- **Next Step (`Next ->`):** Run `/allrounder-init` (if workspace isn't initialized yet) or `/allrounder-p1` / `/allrounder` on your first task.

## Sources and References (Vendor Provenance)
- `vendor_upstream.py` — local script: `scripts/vendor_upstream.py` (refreshes `vendor/upstream/` snapshot)
- Zero-clone plugin updates — `vijaychaudhari88/allrounder-workflow-plugins` (external, not vendored)
