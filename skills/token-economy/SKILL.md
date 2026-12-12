---
name: token-economy
description: Apply deterministic token-economy and context-hygiene practices in autonomous coding workflows (ignore boundaries, locate-before-reading, bounded CLI output, ledger anchoring, and zero-stub verification).
allowed-tools: read_file edit_file write_file run_command
---

# Token Economy & Context Hygiene

Use this procedure on multi-turn coding or codebase-research tasks to cut total tokens-per-completed-task without starving context or degrading quality.

## 1. Establish Ignore & Prefix Hygiene
- Verify `.ignore`, `.agentignore`, and `.gitignore` exclude dependencies (`node_modules/`), lockfiles (`*-lock.yaml`, `package-lock.json`), build outputs (`dist/`), and large generated dumps (`graph.json`, raw extracts).
- Keep root `AGENTS.md` / `CLAUDE.md` under 200 lines and static across turns (never embed timestamps or mutable state).

## 2. Locate Before Reading (Strict Token-Saver Priority)
- If `ECOSYSTEM_TOOLS.md` exists (created by `init-project.py`), **strictly use every detected token-saving CLI/MCP/skill** before fallback tools (`rtk` for noisy shell commands, `graphify`/`jcodemunch` for code graphs/outlines, `qmd` for indexed notes, `agy-fast_fast` for batched searches/outlines/edits/checks, `rg` for targeted line lookup).
- Query structural maps first (`README.md`, `docs/`, `graphify query`, AST skeletons, `./scripts/md_section.py`, or `rg --files` / symbol search).
- Read only targeted line ranges (`StartLine`/`EndLine`, `<= 200` lines per call) instead of loading entire large files.
- Delegate multi-file noisy exploration or bulk image/log audits to isolated subagents returning concise `path:line` summaries.

## 3. Bound Terminal & Tool Output (No Destructive Truncation)
- Let CLI filters (`rtk`) strip progress bars, ANSI codes, and passing-test noise while keeping failing stack traces.
- **Command-aware shaping:** for known commands (`git status/log`, `ls`, test runners, package installs) drop only hints, progress, and passing-test lines; never drop failures, warnings, summaries, or stack traces, and leave already-filtered output alone.
- **Elide with error salvage:** keep head (command context) + tail (result), keep every error-looking line from the elided middle verbatim, and write the full original to a spill file before eliding.
- **Dedup:** replace a tool output byte-identical to that tool's immediately previous output with a one-line marker.
- **Safety:** never compress read/edit/write tool output (it feeds exact-match edits); skip segments piped into anything but `head`/`tail`; keep a filtered result only if it is shorter.
- **MCP hosts that cannot rewrite tool results:** wrap stdio MCP servers in a proxy that compresses only `tools/call` text blocks and forwards everything else byte-identical.
- For noisy unfiltered commands, keep output bounded (head + tail summary + full raw log saved in `$TMPDIR`) so root causes are never truncated away.
- Prefer `git diff --stat` before inspecting targeted hunks.

## 4. Anchor State & Compact Early
- Maintain `CONTEXT_LEDGER.md` with the six invariants (modified files, active modules, active errors, architectural invariants, pending tasks, operational constraints).
- Compact at `50%–60%` effective context utilization rather than waiting for `90%+`, preventing lost-in-the-middle regressions and ghost reverts.

## 5. Enforce Quality Deterministically
- Never allow token pressure to produce `TODO`/`FIXME` stubs, omitted imports, or weakened assertions.
- Run `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger` (and any repo-local workspace check script if present) before declaring a task complete.

## 6. Opt-In Focus Mode (Human-Facing Output Economy, from `ayghri/i-have-adhd`)
When the user invokes `/allrounder-focus-mode` (or requests concise/action-first output):
- Lead line 1 with the next action/answer; no preamble, recap, or polite closers.
- Number multi-step tasks, cap lists at `<= 5` items, suppress tangents, and end with one concrete next step.
- Restate current state briefly each turn, highlight passing checks, report errors matter-of-factly, and use concrete minute estimates instead of vague timing words.

## Sources and References (Vendor Provenance)
- Focus mode (`/allrounder-focus-mode`) — `vendor/upstream/ayghri__i-have-adhd/skills/` (focus/output-economy patterns)
- Output compression (command-aware filters, scrub/elide, dedup, MCP proxy) — `vendor/upstream/JayPokale__Chisle/hooks/` (adopted for P5)
