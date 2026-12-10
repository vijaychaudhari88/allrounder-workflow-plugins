# 01 · Triage Router, Execution Lanes & Context Boundaries

The single biggest failure in agentic coding is applying the wrong workflow weight: heavy multi-agent ceremony on a one-file script burns tokens and time; ad-hoc prompting on a multi-surface product creates architectural drift and broken deployments.

---

## 1. Decision Tree: Selecting Lane `0–3`

Classify every request **before writing code or specs** (run [`bin/allrounder.py`](../bin/allrounder.py) `classify` for deterministic routing):

```mermaid
flowchart TD
    Q1{"1. Is this an AI / LLM / RAG / Agent / Prompt / Eval / Data-ML R&D task?"}
    Q1 -->|Yes| L3["Lane 3 · AI / R&D & Eval Track<br/>Baseline 20-case eval → Cache/Sandbox audit → Paired A/B"]
    Q1 -->|No| Q2{"2. Crosses components, public API, auth/payments, schema migration, or ambiguous spec?"}
    Q2 -->|Yes| L2["Lane 2 · Spec-Anchored Architecture Track<br/>Elicit → 1-page SPEC → Plan+Reuse → /clear → Worktrees → 5-Layer Verify → Fresh Review"]
    Q2 -->|No| Q3{"3. Estimated diff &lt;= 100 non-test lines AND &lt; 3 files AND zero boundary ambiguity?"}
    Q3 -->|Yes| L0["Lane 0 · Direct / Script Track<br/>6-rung minimal check → Repro/Assert → Edit → Syntax+Smoke Gate"]
    Q3 -->|No| L1["Lane 1 · Standard Engineering Track<br/>Reuse map check → Failing test → Isolated branch/worktree → Verify + Review"]
```

---

## 2. The Four Execution Lanes

| Lane | Fits These Tasks | Pre-Code Align | Workspace Mode | Required Gates Before Done | Bypass / Abort Rule |
|---|---|---|---|---|---|
| **Lane 0 · Direct / Script** | Bug fixes (`<=100` non-test lines, `<3` files), standalone CLI/Bash/Python scripts, typos, config fixes, isolated refactors with existing tests | None (skip spec; apply `ponytail` 6-rung check: reuse existing utils/stdlib first) | Current branch or clean scratch dir | Syntax (`bash -n`/`ast.parse`/typecheck) + 1 live assertion or `--dry-run` in `$TMPDIR` + zero-stub check | Escalate immediately to **Lane 1/2** if touching unexpected files, async concurrency, schemas, or auth/security paths |
| **Lane 1 · Standard Track** | Unambiguous single-component features, multi-file bug fixes, UI bug fixes, SDK extensions | Brief `1`-turn file/reuse plan naming callers, tests, and failure modes | Feature branch or single `git worktree` | Red repro/test first → target profile oracle (build + unit + web/mobile/API test) → diff audit + review pass | **Two-Strike Reset:** after 2 failed fix attempts, `/rewind` or discard bad patch, `/clear`, and re-plan |
| **Lane 2 · Spec-Anchored Architecture** | Multi-component features, cross-platform apps (`Web+Android+macOS+Backend`), DB migrations, auth/payments, greenfield systems | **Interviewer Pattern** (cap at `1–2` rounds) → 1-page [`SPEC.template.md`](../templates/SPEC.template.md) (`EARS` or `GWT`) + `design.md` + `tasks.md` | Approve plan → **`/clear` context** → parallel per-task `git worktree`s | Failing acceptance tests → all 5 verification layers (profile-adapted) → fresh Goldfish / cross-family review + spec delta merge check | Non-interactive/CI mode forbids guessing ambiguity (`agent-skills` rule: halt or fail closed cleanly); throwaway spikes cannot be kept without re-entering Lane 2 gate |
| **Lane 3 · AI / ML / Agentic / Eval Track** | Agents, `SKILL.md` packs, MCP servers, RAG pipelines, LLM routers, constrained output parsers, data ETL, fine-tuning/prompt tuning | Problem hypothesis + metric contract + pinned **`>=20`-case offline private eval** (or `figure-it-out` Phase A–E scientific log) | Isolated `git worktree` + network-egress allowlist sandbox | Static schema/`SKILL.md`/cache audit → baseline vs candidate paired A/B eval → trace/transcript match + injection red-team check → cost-per-durable-outcome calculation | Never tune prompts or routers blindly without a pinned baseline eval; never evaluate multi-agent outputs by self-report alone |

---

## 3. Adaptive Interrogation Protocol (Zero Interrogation Fatigue)

Different tasks require different question styles:
1. **Unambiguous / CI / Non-Interactive Run (`skip`):** Proceed silently if confidence `>= 95%`, never invent requirements in headless mode (abort with the missing decision clearly logged).
2. **Scoped Missing Facts (`grilling` subagent rule):** Never ask the human a factual question that the agent can answer by reading the repo or running a read-only subagent first.
3. **Architecture / Ambiguous Feature (`1`-turn frontier or `1`-question loop):**
   - For bounded decisions with clear branches: present numbered open frontier questions with a `recommended default` (`skills/grilling` style).
   - For murky greenfield design (`egm-brainstorm` / `interview-me`): ask **one concise open question at a time** (do not steer with biased multiple-choice lists on core problem framing), track explicit open assumptions `[UNVERIFIED]`, and stop the moment acceptance criteria are falsifiable in **one sitting**.
4. **Reversible Implementation Detail (`poteto-mode` bias):** Do not block on formatting, private helper naming, or internal data-structure tweaks if reversible; pick the simplest option that satisfies the spec, record `Ruling: <decision>` in `CONTEXT_LEDGER.md` or the session log, and move forward. Pause **only** on external deploys, destructive deletion, public API breakage, security/privacy trade-offs, or broken/contradictory specs.

---

## 4. Context-Boundary State Machine (Preserving the "Smart Zone")

At every phase transition (and never mid-edit), evaluate context health top-down (`skills` `PHASE-BOUNDARIES.md` + `token-economy-optimization`):

| Priority | Action | When to Use | What Carries Forward |
|---|---|---|---|
| **1** | **Continue** | Context `< 50%` utilized and the next step directly builds on inspected source files | Full prefix cache preserved |
| **2** | **`/clear` + Ledger** | Transitioning from Exploration/Plan → Implementation (`Lane 2`), switching tickets, or triggering the **Two-Strike Reset** | Only `AGENTS.md`, approved `SPEC.md` / `tasks.md`, and `CONTEXT_LEDGER.md` |
| **3** | **Worktree + Subagent** | Parallel independent tasks (`Lane 2`), noisy large/reference dirs/log audits, bulk screenshot QA, or isolated `Goldfish` code review | Strict [`SUBAGENT_BRIEF.template.md`](../templates/SUBAGENT_BRIEF.template.md); returns `<15`-line summary + report file |
| **4** | **`/handoff`** | Changing host runtime (IDE → CLI/SSH), passing to a human/different model family, or spinning off a side experiment | Crisp handoff note naming git SHA, uncommitted state, failing check, and next command |
| **5** | **`/compact`** | Active single-thread session crosses `50%–60%` utilization before reaching a natural boundary | Update all 6 invariant sections of `CONTEXT_LEDGER.md` first, mask old raw tool blobs, preserve prompt rules |

> **Never use subagents merely as a lazy garbage collector** for poorly scoped prompts, and never use `/compact` past `85%–90%` saturation after the RoPE middle-context trough has already caused ghost reverts.
