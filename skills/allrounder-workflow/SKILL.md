---
name: allrounder-workflow
description: Apply the universal Allrounder AI agentic coding workflow across any target (web, Android, macOS, PC desktop, backend/CLI, standalone scripts, or AI/RAG/MCP/eval tasks) using adaptive Lanes 0-3, swappable target profiles, and deterministic verification.
license: MIT
compatibility: Platform-independent AAIF Skill; supports Claude Code, Codex, OpenCode, Cursor, Gemini CLI, and Antigravity
allowed-tools: read_file edit_file write_file run_command
---

# Allrounder AI Agentic Coding Workflow

Use this workflow to handle **any software, app, script, or AI engineering task** with minimum wasted tokens and maximum deterministic verification.

## 1. Classify Lane (`0–3`) & Target Profile First
Run or follow [`./references/01-triage-and-lanes.md`](./references/01-triage-and-lanes.md) (self-contained in this plugin—no external repos required):
- **Lane 0 · Direct / Script:** Single-file scripts, typos, `<=100`-line & `<3`-file unambiguous fixes -> 6-rung smallest-change ladder -> assertion/dry-run -> syntax/stub gate. Skip spec ceremony.
- **Lane 1 · Standard:** Clear multi-file feature/bug -> reuse check -> failing test first -> worktree/branch edit -> target oracle + diff audit.
- **Lane 2 · Spec-Anchored Architecture:** Cross-component, auth/payments, schema migration, multi-platform app, or ambiguous greenfield -> `<=2`-round interrogation -> 1-page `SPEC.md` (`EARS`/`GWT`) -> plan + reuse list -> **`/clear`** -> isolated `git worktree`(s) -> Red-Green build -> 5-layer verification -> fresh Goldfish / cross-family review + spec delta merge.
- **Lane 3 · AI / Agentic / RAG / MCP / Data:** Lock a **`>=20`-case offline eval** *before* tuning prompts/retrievers -> static `SKILL.md`/schema/prefix-cache check -> egress-safe sandbox -> paired A/B eval + transcript check.

## 2. Select Swappable Target Profile ([`./references/03-target-profiles.md`](./references/03-target-profiles.md))
Keep the **9 inclusive phases** ([`./references/02-core-lifecycle-and-gates.md`](./references/02-core-lifecycle-and-gates.md)) fixed; swap only the profile commands & Layer 4 runtime oracle:
- **Web/SaaS:** Typecheck + build + Playwright A11y tree + `browser_eval_js` bounds/contrast + console/network telemetry + permanent `.spec` tests.
- **Android:** `./gradlew` lint/unit + single-owner `adb` / UI-tree check + manifest permission diff audit.
- **macOS/Apple:** `swift test` / `xcodebuild` + `MobileBuildMCP` (or remote macOS runner from Linux/Termux) + XCTest/entitlements audit.
- **PC Desktop (Win/Linux):** Strict build + headless logic/IPC tests + Playwright WebView (Electron/Tauri) + VM/display smoke checklist.
- **Backend/CLI/Libs:** Strict compiler/types + ephemeral DB integration + held-out tests + targeted mutation testing.
- **Scripts/DevOps:** `bash -n`/`shellcheck`/`ast.parse` + `--dry-run` in `$TMPDIR` + idempotency + destructive-command safety check.
- **AI/Agents/RAG/MCP:** Static frontmatter/schema validation + fixed prompt prefix (pin 1 model per thread; delegate dirty exploration to subagents) + offline eval + injection/egress check.

## 3. Non-Negotiable Execution Invariants
1. **Locate before reading:** Use structural maps (`README.md`, `graphify query`, `rg --files`) and ranged reads (`<=200` lines/call) or `./scripts/md_section.py`. Never load raw `node_modules/`, lockfiles, or giant AST dumps.
2. **Preserve prefix & compact early:** Keep static `AGENTS.md < 200` lines; update mutable state only in `CONTEXT_LEDGER.md` (6 sections) and `/compact` at `50%–60%`.
3. **Two-Strike Reset, Surgical Diffs & Bounded Fix Loop:** Surface assumptions before coding and keep diffs surgical (no drive-by refactors; clean up only your own diff's dead code). After 2 failed edit repairs, `/rewind` or `/clear` and rethink; cap review fix loops at 5 rounds before controller escalation.
4. **Zero-Slop Deterministic Gates:** Never leave `TODO`/`FIXME` stubs, skip security checks, or trust self-reported passes without fresh verification output (`python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger`).

## 4. Modular Sub-Skills, Bundled Sources & Multi-Harness Packaging
- **100% Self-Contained Skill Pack (`skills/`):** Every distilled mechanism from all `40` source repositories (see [`./references/05-source-provenance.md`](./references/05-source-provenance.md)) is already packaged directly inside this plugin—**zero external source repos need to be installed**.
- **Modular Phase Skills:** [`allrounder-setup`](../allrounder-setup/SKILL.md) plus [`allrounder-p1-substrate`](../allrounder-p1-substrate/SKILL.md) through [`allrounder-p9-release`](../allrounder-p9-release/SKILL.md) and [`token-economy`](../token-economy/SKILL.md), with the installed command catalog at [`commands/README.md`](./commands/README.md).
- **Bundled Slash Commands & Templates (`./commands/`, `./templates/`):** All `58` `.md`/`.toml` slash commands (`allrounder-architect`, `allrounder-egm-bootstrap`, `allrounder-to-spec`, `allrounder-diagnosing-bugs`, `allrounder-unslop`, `allrounder-ui-unslop`, `allrounder-prove-it`, `allrounder-appsec`, `allrounder-plan-review`, `allrounder-restructure`, `allrounder-focus-mode`, etc.), templates (`SPEC.template.md`, `SPEC-DELTA.template.md`, `CONTEXT_LEDGER.template.md`, `AGENT_RULES.template.md`, `SUBAGENT_BRIEF.template.md`), CLI (`./bin/allrounder.py`, `./bin/upstream_watch.py`), and evals (`./evals/run_evals.py`) ship inside this directory.

## 5. Bundled Runtime Guardrails, Receipts & Context Hygiene
- **Pre-Tool & Session Hooks (`../allrounder-setup/scripts/hooks/`):** `check_careful.py` (destructive command guard), `check_freeze.py` (Phase 7 edit write-lock), and `session_start_map.py` (`<=2KB` SessionStart map that skips child subagents when `session.parentID` is set)—wired via `init-project.py --with-hooks`.
- **Token-Saving Utilities & Evals:** `./scripts/md_section.py` (heading-scoped doc reader), `../allrounder-setup/scripts/scan_ecosystem.py` (strict CLI/MCP/skill token-saver scanner), `./evals/run_evals.py` (`38` deterministic checks), and `verify-ledger` (`SHA-256` invariant ledger).

## 6. Self-Explaining Step Narration (Required at Every Step)
Never leave the user guessing where the workflow is or which command to invoke. At every active phase/step, include a concise **4-part status update** (respecting `/allrounder-focus-mode` brevity when enabled):
1. **Current Step (`Phase N/9 — <Name>` · Lane `<0–3>` · Profile `<web|android|macos|desktop|backend|script|ai|game|custom>`):** 1-sentence plain-English explanation of what this step does and why.
2. **Relevant Slash Commands & Tools (What to Use & For What):** List `1–3` `/allrounder-*` commands (plus any active `ECOSYSTEM_TOOLS.md` tool) relevant to this step with a short description of what each does.
3. **Result / Exit Gate:** Observed outcome of the step's checks or artifact.
4. **Next Step (`Next ->`):** State the exact next phase/command in the active Lane and whether user input or approval is required before continuing.

> **Standalone CLI Path Note:** When working in an external repository that does not have a local `skills/` directory, invoke the user-scope or plugin-installed binary (`${CLAUDE_PLUGIN_ROOT:-~/.claude}/skills/allrounder-workflow/bin/allrounder.py`, `~/.gemini/skills/...`, or `~/.agent/skills/...`) and rely on `check-gate --root .`.

## 7. Cross-Cutting Contracts (Single Source of Truth)

The following four contracts are owned by this workflow skill and referenced by every phase skill (P1–P9). They are normative; the CLI (`allrounder.py`) is the authoritative implementation.

### 7.1 Ledger Contract (Owner: Orchestrator)
- **Orchestrator owns `CONTEXT_LEDGER.md`**. Phase agents emit a `Ledger delta` block in their artifact (modified files, active modules, errors, pending tasks) and **never edit the ledger themselves**.
- **Apply point:** Orchestrator applies the delta and writes `CONTEXT_LEDGER.md` *after* the phase artifact is written and *before* the next phase starts.
- **Strict check (`check-gate --strict-ledger`):** Runs only after apply. Validates: (a) no unfilled `<...>` placeholders in required sections, (b) `Modified Files` not empty unless phase legitimately has no changes (explicit `None` marker allowed), (c) each completed phase artifact is referenced in the ledger (structured table: `phase | artifact_path | status`).
- **Reconcile mode:** `verify-ledger --from-artifacts` reads all `workflow-run/P<N>-*.md` artifacts, reconstructs the expected ledger, and diffs against `CONTEXT_LEDGER.md` (for crash recovery).
- **Idempotent deltas:** Phase artifacts include a `Ledger delta` with explicit `phase` field; applying the same delta twice is a no-op.
- `--strict-ledger` fails on template state; `--legacy-ledger` downgrades to a warning for one release.

### 7.2 Artifact Schema, Severity & Round State
- **Template:** `skills/allrounder-workflow/templates/PHASE-ARTIFACT.template.md` defines the schema (status, round, exit criteria table with `Oracle` column, evidence, findings with `Severity`/`Disposition`, accepted risks, ledger delta, next-phase inputs).
- **Enums (case-normalized by validator):**
  - `Status` ∈ {`PASS`, `CONDITIONAL`, `FAIL`, `BLOCKED`}
  - `Result` ∈ {`PASS`, `PARTIAL`, `FAIL`, `N/A`}; `Oracle` ∈ {`real`, `dom-fallback`, `static`, `n/a`}
  - `Severity` ∈ {`blocker`, `major`, `minor`, `info`}; `Disposition` ∈ {`fixed`, `deferred`, `accepted-risk`}
- **Cross-field rules:**
  - `PASS` requires: no criterion `Result=FAIL` AND no open `blocker`/`major` findings AND no `PARTIAL` criteria unless an `Accepted risks` entry exists with `Approver`, `Rationale`, `Expiry`.
  - `BLOCKED` requires: a blocked criterion OR a `DECISIONS NEEDED` section.
  - `fixed` finding → must name a `File:line` that exists.
- **Accepted-risk policy:** Entries require `Approver` (name/id), `Rationale` (string), `Expiry` (ISO date or `never`). Vocabulary: `blocker` > `major` > `minor` > `info`. Reuses 5-round fix-loop cap (`Round` field).
- **PARTIAL gate policy:** Any criterion with `Oracle != real` → `Result` MUST be `PARTIAL` (never `PASS`). `PARTIAL` blocks release unless covered by an `Accepted risks` entry.
- **Validator:** `allrounder.py check-gate --artifact --root . [--phase P<N>] [--lane N]` validates required sections, enums, cross-field rules, and that every `fixed` finding names a file; fails with `ARTIFACT_INVALID` / `ARTIFACT_MISSING` when a Lane≥2 phase artifact is missing or invalid.

### 7.3 Capability Probe (No Unshipped Tool Mandates)
- **Registry in `allrounder.py`:** Objects `{id, type, check, fallback}` where `type ∈ {command, skill, mcp}`. `run_doctor --json` emits `capabilities: [{id, type, available: bool, path?: string, fallback?: string}]`.
  - `command`: `shutil.which(id)` on PATH
  - `skill`: `WORKFLOW_ROOT.parent / "skills" / id / "SKILL.md"` exists
  - `mcp`: `os.environ.get("MCP_SERVERS", "").split(",")` or config file presence
- P1 runs `allrounder.py doctor --json` and writes `workflow-run/P1-capabilities.md` with `available`, `absent`, `optional` lists derived from the registry.
- Phase skills say "if available, use X; otherwise use the shipped fallback Y or record N/A with a reason". **No phase may mandate a tool that is not shipped.**
- Registry entries cover all currently mandated tools (all shipped): `check-freeze`, `egm-*`, `staged-secret-scan` → `check-gate`, `skill_scanner` → `check-gate`, `floor-guard` → `check-gate`, `qmd` (optional), `prove-run`, `verify-ledger`, `check-gate` (all built-in via `allrounder.py`).

### 7.4 Non-Interactive Contract (Subagent-Safe)
- **Machine-readable `DECISIONS NEEDED` block** emitted to stdout and written to `workflow-run/P<N>-state.json` when a phase stops for input in non-interactive mode:
  ```json
  {"phase": "P3", "status": "BLOCKED", "exit_code": 3,
   "decisions_needed": [{"id": "P3-Q1", "question": "Which profile?", "options": ["web", "backend"], "impact": "changes oracle", "recommendation": "web"}],
   "last_good_state": {"completed_criteria": [1,2], "artifacts_written": ["workflow-run/P3-spec.md"]}}
  ```
- Phase skills check `sys.stdin.isatty()` and `os.environ.get("CI")` — if non-interactive, emit the block, write state, exit 3.
- Orchestrator or next invocation reads `P<N>-state.json`, applies answers (via CLI args or env), and continues from `last_good_state`.
- `/clear` reworded: "reset context if the harness has a reset mechanism; fresh-subagent execution already satisfies this".
- P3 records delegated approval explicitly: `Approved by: delegated (orchestrator)` when the user has delegated; delegation recorded in ledger before P3 may use it.
- Auxiliary `workflow-run/` files are outside the phase-artifact schema: `P<N>-capabilities.md` (tool matrix), `P<N>-state.json` (non-interactive state), `P4-tickets.json` (ticket DAG), `briefs/P<N>-brief.md` (subagent briefs). `check-gate --artifact` validates only canonical `P<N>-<slug>.md` artifacts.
- P7 `interrogate` gets a non-interactive path (emits `DECISIONS NEEDED` for redline items instead of prompting).
- Harness limits are recorded, not fought: if subagent nesting is capped (e.g., depth 1) or a browser cannot attach inside subagents, run the phase in one fresh context and record the step as `N/A` (with an accepted risk when it is the L4 oracle).
- Platform notes (Termux/Android): no `/usr/bin/env` (prefer `node <entry>` over `node_modules/.bin` shims), `/tmp` may be unwritable (use `$TMPDIR`), and background processes are subject to Android limits.

### 7.5 Receipt Lifecycle (Summary)
- `prove-run` and `check-gate` share `_compute_workspace_fingerprint(root, excludes)`. Default excludes: `workflow-run/**`, `verify/**`, `.git/allrounder/**`, `.allrounder-freeze`, `CONTEXT_LEDGER.md`, `SPEC.md`, `SPEC-*.md` (generated output, verification ledger, receipt storage, lockfile, and orchestrator-owned docs); `dirty` means dirty outside the excludes.
- Receipt schema v2 persists `excludes` and `artifact_hashes` under `schema_version: "2.0.0"`. v1 reads with implicit empty excludes.
- `RECEIPT_STALE` prints changed paths (v2) or generic message (v1).
- P6 records oracle commands with `prove-run` after browser checks, then writes artifact.
- Cross-worktree: `prove-run` runs in each worktree; receipts merged by orchestrator.
