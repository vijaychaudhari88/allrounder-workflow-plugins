# Allrounder Workflow Plugins

Universal **9-phase modular AI coding skill pack & multi-harness plugins** (`12` skills, `58` `.md`/`.toml` slash commands, `Lanes 0–3`, `Target Profiles (web, android, macos, desktop, backend, script, ai, game, custom)`).

Works across **Claude Code**, **Antigravity**, **Codex**, **Cursor**, **Gemini CLI**, **OpenCode**, **Windsurf**, **DeepSeek**, **Devin**, **Hermes**, and **Kimi CLI**.

---

## Quick Install

### Option 1 · Claude Code Plugin Marketplace
```bash
/plugin marketplace add vijaychaudhari88/allrounder-workflow-plugins
/plugin install allrounder-workflow@allrounder-marketplace
```

### Option 2 · Universal Skills CLI (`npx skills`)
```bash
npx skills add https://github.com/vijaychaudhari88/allrounder-workflow-plugins --all
```

### Option 3 · Cross-Harness Python Installer (Recommended)
```bash
git clone https://github.com/vijaychaudhari88/allrounder-workflow-plugins.git
cd allrounder-workflow-plugins
python3 skills/allrounder-setup/scripts/install-allrounder.py --target auto --dry-run
python3 skills/allrounder-setup/scripts/install-allrounder.py --target auto
```

Supports `--target antigravity|claude|codex|cursor|deepseek|devin|gemini|hermes|kimi|opencode|windsurf|all` and `--scope user|project`.

### Option 4 · Initialize Any Project & Strict Token-Saver Scan
Inside any target repository:
```bash
python3 skills/allrounder-setup/scripts/init-project.py --project-dir /path/to/your/project --interactive
```
Or invoke `/allrounder-init` inside your agent harness to detect installed CLI tools (`rtk`, `graphify`, `qmd`, `rg`, `fd`, `plannotator`), MCP servers (`agy-fast_fast`, `jcodemunch`, `qmd`), and external skills automatically.

### Zero-Clone Delta Updates (`/allrounder-update`)
```bash
python3 skills/allrounder-setup/scripts/install-allrounder.py --update --target auto
```

---

## Included Self-Contained Pack (`skills/` — Zero External Repos Needed)
All workflow code, templates, references, and attribution live directly inside `skills/`:
- `skills/allrounder-setup/` — Cross-harness installer (`install-allrounder.py`), ecosystem/token-saver scanner (`scan_ecosystem.py`), interactive project init (`init-project.py`), & runtime hooks (`scripts/hooks/{check_careful.py,check_freeze.py,session_start_map.py}`)
- `skills/allrounder-workflow/` — Master 9-phase router (`SKILL.md`), bundled CLI (`bin/{allrounder.py,upstream_watch.py}`), starter templates (`templates/`), workflow guides & 40-repo provenance matrix (`references/01..05*.md`), heading reader (`scripts/md_section.py`), `58` `.md`/`.toml` slash commands (`commands/`), & `39`-case eval suite (`evals/run_evals.py`)
- `skills/allrounder-p1-substrate` .. `skills/allrounder-p9-release` — Progressive modular phase skills with self-explaining step narration & `Next ->` guidance
- `skills/token-economy` — Locate-first, bounded-CLI, prefix-cache, & Focus Mode rules

See [skills/README.md](./skills/README.md), [skills/allrounder-workflow/README.md](./skills/allrounder-workflow/README.md), the [AI agent guide](./skills/allrounder-workflow/AGENT-GUIDE.md), and [skills/allrounder-workflow/commands/README.md](./skills/allrounder-workflow/commands/README.md) for the full catalog.

## Vendored Upstream Sources (`vendor/upstream/`)
An audit snapshot of the license-clean upstream sources adopted by the workflow, pinned by SHA with per-file blob hashes in `vendor/upstream/vendor-manifest.json` and attribution in `vendor/upstream/NOTICE.md`. It is reference material only: the installer does not copy it into user workspaces.

## Build-Time Transpiler Fidelity
Distilled `skills/` files carry self-describing provenance metadata (`semantic_hash`, `source_sha`, `source_path`, `transpiled_at`, `contract_version`) propagated from the build pipeline. The upstream source material is verified at build time in the source repository — agents in user workspaces read only the distilled skills and do not need the reference sources. See the [design document](https://github.com/vijaychaudhari88/agentic-coding-workflow/blob/main/docs/designs/build-time-transpiler-fidelity-verification.md) for details.

## Source & Maintenance
Automatically synced from [`vijaychaudhari88/agentic-coding-workflow`](https://github.com/vijaychaudhari88/agentic-coding-workflow).
