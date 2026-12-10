# 02 · Core 9-Phase Lifecycle Architecture & Gates

Synthesizing all **33 cloned repositories** and both deep studies (`../../research-study/`) settles on **9 distinct Phases (`Phase 1` through `Phase 9`)** — the smallest structure where every major lifecycle function (readiness, discovery/triage, spec/contracts, decomposition/isolation, test-first execution, target verification, independent review, security/privacy, and observability/retro) owns a clean **exit gate** without splitting arbitrarily or conflating distinct checks.

- **Lane 0 (Direct / Script):** Runs **6 lightweight phases** (`P1 → P2 → P5 minimal edit → P6 syntax/smoke → P8 floor → P9 1-line note`), skipping spec, DAG/worktree, and separate review phases.
- **Lane 1 (Standard):** Runs **7 active phases** (`P1 → P2 → P5 Red-Green → P6 Profile Oracle → P7 Clean Review → P8 → P9`), skipping formal Spec & Worktree DAG ceremony.
- **Lanes 2 & 3 (Spec-Anchored / AI R&D):** Traverse **all 9 Phases** (`P1` through `P9`).

---

## 1. End-to-End 9-Phase Gate Chain

```mermaid
flowchart LR
    P1["1 · Readiness &<br/>Skill Hygiene"] --> P2["2 · Triage, Reuse<br/>& Discovery"]
    P2 -->|"Lane 0/1 fast path"| P5
    P2 -->|"Lane 2/3"| P3["3 · Adaptive Spec<br/>& Output Contracts"]
    P3 --> P4["4 · Plan DAG &<br/>Worktree Isolation"]
    P4 -->|"/clear context"| P5["5 · Test-First Build &<br/>Managed Loop"]
    P5 --> P6["6 · Real-Target Oracle<br/>& Offline Evals"]
    P6 -->|"fail (bounded)"| P5
    P6 --> P7["7 · Fresh Review &<br/>Bounded Fix Loop"]
    P7 -->|"changes (<=5x)"| P5
    P7 --> P8["8 · Egress, Privacy,<br/>Sandbox & AI-BOM"]
    P8 --> P9["9 · Receipt, Telemetry,<br/>SRE & /retro"]
    P9 -.->|"linters, types, hooks, exp pool"| P1
```

---

## 2. Phase-by-Phase Operating Contract

### Phase 1 · Substrate Readiness & Governance
- **Objective:** Prepare static boundaries, deterministic hooks, vetted skills, and non-interactive tool defaults before any agent reads code.
- **Incorporated Mechanisms:** Static `<200`-line `AGENTS.md` + `CLAUDE.md` (`skills`, `superpowers`), `CONTEXT_LEDGER.md` (`6` invariants), `MemGPT` deprecation rule, `SWE-agent` `ToolFilterConfig` (`PAGER=cat`, `GIT_PAGER=cat`, `TQDM_DISABLE=1`, blocking `vim`/`less`), `awesome-llm-apps` 5-tier skill vetting, `ponytail` cross-host byte-equality rule sync, `difyctl help --json` runtime capability discovery, and `claude-code` strict `settings`.
- **Gate:** `allrounder.py doctor --root .` reports zero missing hygiene blockers.

### Phase 2 · Intake, Triage, Rejection Memory & Discovery
- **Objective:** Classify task complexity and platform(s) accurately, reuse existing code/research, and block redundant or previously rejected work.
- **Incorporated Mechanisms:** `allrounder.py classify` (Lanes `0–3` × Profiles `A–H`), `skills` `.out-of-scope/*.md` check & unblocked fact fetching via read-only subagents, `aider` Personalized PageRank `RepoMap`, `code-review-graph` `get_minimal_context_tool` (`~100` tokens) + `graphify query`, `gpt-researcher` recursive breadth/depth fan-out (`max(2, breadth//2)` + `"report lives in files, not in chat"` `<=150`w return), `gpt-pilot` parallel client/server relevance filter, and `awesome-ai-agents` orthogonal taxonomy.
- **Gate:** Lane `0–3` and Target Profile(s) locked; existing utilities & `.out-of-scope` status verified.

### Phase 3 · Alignment, Adaptive Spec & Output Contracts *(Skip on Lane 0; 1-Para on Lane 1)*
- **Objective:** Convert ambiguous requirements and structural contracts into falsifiable assertions and typed schemas before architecture or code.
- **Incorporated Mechanisms:** `agent-skills` `interview-me` (`1-Q` + hypothesis + non-interactive fail-closed) & Phase 0 capability maps, `skills/grilling` design-tree frontier, `dify-openspec` behavior-first `EARS`/`GWT` `SPEC.md` (`openspec validate --strict`), `MetaGPT` `[CONTENT]` `ActionNode` schemas, `guidance` offline `Mock(b"...")` grammar/JSON contracts (`response_format` remote API fallback), `langchain` typed `HITLRequest`, and `Lane 3` pinned **`>=20`-case offline private eval** before prompt/retriever tuning.
- **Gate:** Compact 1-sitting `SPEC.md` approved (with `Non-Goals` + `[UNVERIFIED]` tags) or baseline eval locked.

### Phase 4 · Architecture Decomposition, DAG Topology & Worktree Isolation
- **Objective:** Design an acyclic plan with explicit reuse, isolate concurrent worktrees and sessions, and reset exploration context cleanly.
- **Incorporated Mechanisms:** `design.md` + `tasks.md` with named reuse modules; `Flowise` `wouldCreateCycle` DAG check & `waitingNodes` fan-in sync; `autogen` `has_cycles_with_exit()` termination graph; `dify` slim planner + `node_output_contracts`; `agno` `TeamMode` (`coordinate`/`route`/`broadcast`/`tasks`) + `workflow_id` step session isolation; `OpenHands` `launch_child_conversation` dedup (`claimClientToolCall`); `superpowers` `.gitignore` + superproject check (`git worktree`); `gstack-crew` `assertNoPlannedConflicts`; and **mandatory `/clear`** into `SUBAGENT_BRIEF.md` (`env -i` isolated `mktemp -d` worker dirs per `awesome-llm-apps`).
- **Gate:** Disjoint write globs confirmed; clean baseline tests; context cleared cleanly.

### Phase 5 · Test-First Execution & Managed Harness Loop
- **Objective:** Write failing assertions/reproductions first, implement via lint-guarded atomic edits, prevent runaway loops, and preserve prompt-cache stability.
- **Incorporated Mechanisms:** `superpowers` Red-Green TDD Iron Law + Two-Strike Reset; `gpt-pilot` log-injection `BugHunter` & `offline_changes_check()` + `Convo.fork()`; `SWE-agent` `WindowedFile` + `flake8` delta auto-undo (`wf.undo_edit()`) & `LastNObservations` `polling`-stride pruning; `ponytail` 6-rung smallest-change ladder & `<=2KB` symbol map; `autogen` dual-ledger `MagenticOneOrchestrator` re-planning on `_n_stalls`; `ruflo` step-level `ContinueGate` (`budget slope`, `reworkRatio`, `coherenceScore`); `dify` `OutputFailureOrchestrator` retry idempotency; `langchain` `ClearToolUsesEdit` + `_sanitize_request_for_fallback`; `agno` lossless archive compaction (`enforce_min_fold_ratio`); `agent-skills` recoverable `BLOCK_<hash>` masking; `guidance` `ff_tokens`/step rollback; `babyagi` `choose_or_create_function` AST tool synthesis; and `50%–60%` `CONTEXT_LEDGER.md` compaction.
- **Gate:** Failing tests/repro passed cleanly; zero stalls or unresolved errors.

### Phase 6 · Multi-Layer Target Verification & AI Evals
- **Objective:** Prove correctness empirically using swappable **Target Profiles** (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`) ([`03-target-profiles.md`](03-target-profiles.md)) and anti-reward-hacking layers rather than agent self-reports.
- **Incorporated Mechanisms:** Profiles `web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom` runtime oracles (`gstack/browse`, `browser-use` AX + `PROBE_JS` `MutationObserver` + batch image pruning, `Claude-Code-Game-Studios` `one-shot-driver` + multi-engine runner, `adb`/UI-tree, `MobileBuildMCP`, desktop IPC/Playwright/VM, ephemeral DBs, `$TMPDIR` scripts); held-out test suites outside workspace; `OpenHands` Stryker diff-based mutation check; `SWE-agent` `AskColleagues` / `BinaryTrajectoryComparison`; `AgentVerse` `CoverageTestExecutor` + `JsonRepair`; `langfuse` polymorphic `NUMERIC`/`BOOLEAN`/`CATEGORICAL` judge & SHA-256 deterministic sampling; `500-AI-Agents-Projects` strict JSON fence stripper + zero-temp `DebateJudge`.
- **Gate:** Fresh oracle + held-out/eval metrics pass with zero assertion tampering.

### Phase 7 · Independent Fresh-Context Review & Bounded Fix Loop
- **Objective:** Eliminate author validation bias and catch duplication (`+81%`), copy-paste (`-70%` refactoring), and silent error swallowing (`+47%`).
- **Incorporated Mechanisms:** `Elephant/Goldfish` fresh context (`omitClaudeMd`) + Stage 6 Comprehension Test; `agent-skills` `ARTIFACT+CONTRACT` stripping (no builder reasoning/claims); `awesome-llm-apps` strong-model `Advisor` Taste Pass; `skills` unmerged `Standards` vs `Spec` axes; `AgentVerse` `VerticalDecisionMaker` filtering agreeing/empty reviews; `code-review-graph` diff blast-radius risk scorer; `pstack/interrogate` repro-only findings + `comment-sicko` dead-workaround pruning + `arena` blinded cross-vendor judge; `ponytail-review` `"concrete input→wrong-result"` cards; bounded fix loop (`superpowers`: `1–3` resume → `4–5` escalate → controller breaker; `egm-review-loop`: 2 clean rounds); `dify-openspec` Spec Delta updated in same PR.
- **Gate:** Independent reviewer passes; Spec Delta reconciled; `"Rulings I made"` recorded.

### Phase 8 · Security, Privacy, Egress Firewall & AI-BOM
- **Objective:** Enforce runtime safety against destructive actions, indirect prompt injection, PII exfiltration, and untrusted skill/package supply chains.
- **Incorporated Mechanisms:** `claude-code` `.github/egress-firewall.yaml` (`mode: enforce`), `.devcontainer/init-firewall.sh` (`iptables`/`ipset`), `mods/sec-default` policy shielding, `mods/privacy` readable-ceiling egress check; `gstack` `careful` + symlink-aware `freeze` + `STRIPPED_LIVE_SECRET_ENVS`; `ruflo` `<1ms` 8-category OWASP-ASI01 `ToolOutputGuardrail`, `EnforcementGates`, & HMAC `TruthAnchorStore`; `agno` `@approval` + `PromptInjectionGuardrail`; `langchain` 128-char streaming PII redaction + `500-AI-Agents-Projects` fail-closed PII gateway; `browser-use` WHATWG/UTS46 domain guard + `<secret:name>` masking; `OpenHands` loopback `Host`/`Origin` guard, Electron `window-url-policy`, & `7`-day package cooldown; `awesome-llm-apps` `0–1000` `human_sponsor` trust score & least-privilege per-agent MCP router; `allrounder.py check-gate` + `stub-audit.py` + AI-BOM/compliance (`OWASP Agentic Top 10`, `EU AI Act`/`NIST AI RMF`).
- **Gate:** Zero secrets/stubs/assertion-deletions; egress allowlist & sandbox checks pass.

### Phase 9 · Release, Telemetry, SRE Replay & Compound Learning
- **Objective:** Ship with commit-bound cryptographic/audit proof, observe live failure/cost signals, operate SRE safely, and convert every escaped mistake into deterministic code/lints.
- **Incorporated Mechanisms:** `gstack-ship-receipt` commit-SHA binding (`product_patch_id`) + `git merge-tree` train; `langfuse` 10-kind `ObservationType`, normalized `usageDetails`/`costDetails`, `safe-regex2` pricing tiers, & isolated OTEL Replay + Rust-vs-TS shadow equivalence verifier; `agentops` `12` span kinds, `success_tokens`/`fail_tokens` attribution, & symlog failure charts; `awesome-ai-agents-2026` `model-watchdog` auto-rollback + Stage 1–3 Agentic SRE (`Replay → Shadow → Approval-Gated Mitigation`); `pstack` `show-me-your-work` TSV trail verified against transcripts; `ponytail` `shortcut: <ceiling>, <trigger>` debt ledger; `MetaGPT` `ExperienceManager` memory pool; and `skills /retro` + `pstack /correct` rule-to-enforcer hierarchy (**Architecture/Types → Deterministic Linter/Hook → Regression Test → Last resort: 1-line `AGENTS.md`**).
- **Gate:** Valid Ship Receipt (`HEAD`-bound) + retro lesson encoded deterministically.
