# Allrounder Workflow Slash Commands (Self-Contained Guide)

These slash commands run the **Allrounder AI Coding Workflow**—a universal, step-by-step engineering system that works for **any** kind of software project (Web apps, Android apps, macOS/iOS apps, Windows/Linux desktop apps, Backend APIs/CLIs, standalone scripts, or AI/Agent/RAG/MCP projects).

Each command is **self-contained and verbose**: you do **not** need to memorize the workflow beforehand. Every command explains what the phase does, when to use it, what every step means, and how to verify it succeeded.

## Available Formats
- **Markdown (`.md`)** — for Claude Code, Cursor, Antigravity, and Markdown-based command runners.
- **TOML (`.toml`)** — for Gemini CLI and TOML-based command runners.

## Command Index

| Command | Plain-English Purpose | When It Runs |
|---|---|---|
| [`/allrounder-setup`](./allrounder-setup.md) | **Environment Setup & Plugin Installer:** Links or copies all modular Allrounder skills and slash commands into Antigravity, Claude, Codex, DeepSeek, Cursor, Gemini, OpenCode, or Windsurf. | First-time env setup |
| [`/allrounder-init`](./allrounder-init.md) | **Project Directory Initializer:** Creates missing workflow directories/files (`.out-of-scope/`, `CONTEXT_LEDGER.md`) and idempotently updates existing `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.gitignore`, `.ignore`, and `.agentignore` in any project. | Per-project setup |
| [`/allrounder-update`](./allrounder-update.md) | **Zero-Clone Two-Plane Update System:** Checks all 40 upstream repos for changes affecting adopted mechanisms only (`UPSTREAM_DIGEST.md`) and delta-updates installed harness plugins via SHA-256 `release-manifest.json`. | Monthly / on-demand |
| [`/allrounder`](./allrounder.md) | **Full End-to-End Orchestrator:** Runs the entire workflow from initial health check to final verified release, automatically sizing the steps to your task. | Any task |
| [`/allrounder-p1`](./allrounder-p1.md) | **Phase 1 — Project & Environment Health Check:** Verifies workspace rules, ignore files, temp directories, and non-interactive tooling before touching code. | Every task |
| [`/allrounder-p2`](./allrounder-p2.md) | **Phase 2 — Task Sizing, Platform Selection & Reuse Search:** Decides how lightweight or thorough the process should be (Lane 0–3) and finds existing code to reuse. | Every task |
| [`/allrounder-p3`](./allrounder-p3.md) | **Phase 3 — Requirements Clarification & Spec Lock:** Asks concise clarifying questions and writes a 1-page specification (or pins an AI eval dataset) before coding. | Complex / new features & AI tasks (Lanes 2–3) |
| [`/allrounder-p4`](./allrounder-p4.md) | **Phase 4 — Task Breakdown & Safe Workspace Isolation:** Splits big work into independent tasks, isolates parallel edits in separate git worktrees, and clears stale chat history. | Complex / new features & AI tasks (Lanes 2–3) |
| [`/allrounder-p5`](./allrounder-p5.md) | **Phase 5 — Test-First Coding & Safe Retry Loop:** Writes a failing test or reproduction first, makes the smallest clean fix, and resets if two repair attempts fail. | Every coding task |
| [`/allrounder-p6`](./allrounder-p6.md) | **Phase 6 — Platform Runtime Verification:** Runs the real build, runtime, UI/device, or AI evaluation checks specific to your target platform (Web, Android, macOS, Desktop, Backend, Scripts, or AI). | Every task |
| [`/allrounder-p7`](./allrounder-p7.md) | **Phase 7 — Fresh-Context Independent Review:** Spawns a brand-new reviewer with no prior chat bias to check both requirements ("did we build the right thing?") and code quality ("did we build it cleanly?"). | Standard & complex tasks (Lanes 1–3) |
| [`/allrounder-p8`](./allrounder-p8.md) | **Phase 8 — Security, Secrets, Privacy & Quality Gate:** Scans for leaked secrets, deleted test assertions, prompt injections, dangerous commands, and ignored files. | Every task |
| [`/allrounder-p9`](./allrounder-p9.md) | **Phase 9 — Verified Release Receipt & Lessons Learned:** Binds verification results to the exact git commit, updates the project state ledger, and turns repeated mistakes into permanent automated checks. | Every task |

## Original Repo Slash Commands (`allrounder-` Prefixed)
All adopted slash commands from our reference repositories are preserved with the `allrounder-` prefix (both `.md` and `.toml` formats):

- **From `plugins/pstack`:** `/allrounder-architect`, `/allrounder-arena`, `/allrounder-blast-radius`, `/allrounder-figure-it-out`, `/allrounder-interrogate`, `/allrounder-ketchup`, `/allrounder-unslop`, `/allrounder-automate-me`, `/allrounder-show-me-your-work`, `/allrounder-statechart`
- **From `elephant-goldfish-model`:** `/allrounder-egm-bootstrap`, `/allrounder-egm-brainstorm`, `/allrounder-egm-draft`, `/allrounder-egm-resolve`, `/allrounder-egm-review-loop`, `/allrounder-egm-drift-report`, `/allrounder-egm-lite`
- **From `mattpocock/skills`:** `/allrounder-grill-with-docs`, `/allrounder-to-questionnaire`, `/allrounder-to-spec`, `/allrounder-to-tickets`, `/allrounder-domain-modeling`, `/allrounder-diagnosing-bugs`, `/allrounder-handoff`, `/allrounder-retro`
- **From `addyosmani/agent-skills`:** `/allrounder-interview-me`, `/allrounder-a11y`, `/allrounder-webperf`, `/allrounder-code-simplify`, `/allrounder-constraints`
- **From `obra/superpowers`:** `/allrounder-systematic-debugging`, `/allrounder-using-git-worktrees`, `/allrounder-finishing-a-development-branch`, `/allrounder-writing-skills`, `/allrounder-diagnosing-superpowers`
- **From `ponytail` & `gstack`:** `/allrounder-ponytail-debt`, `/allrounder-check-careful`, `/allrounder-check-freeze`
- **From `multica-ai/andrej-karpathy-skills`:** `/allrounder-karpathy-guidelines`
- **From `heydamir/unslop`:** `/allrounder-ui-unslop`
- **From `DeadInternetStudios/100x-engineer-skill`:** `/allrounder-prove-it`
- **From `ayghri/i-have-adhd`:** `/allrounder-focus-mode`
- **From `RinDig/icm-architect`:** `/allrounder-restructure`
- **From `elementalsouls/Claude-BugHunter`:** `/allrounder-appsec`
- **From `backnotprop/plannotator`:** `/allrounder-plan-review`
