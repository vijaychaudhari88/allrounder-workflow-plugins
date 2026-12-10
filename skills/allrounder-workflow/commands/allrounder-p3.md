---
description: "Phase 3 (Requirements Clarification & Spec Lock): Clarify ambiguities and lock a 1-page spec or >=20-case AI eval baseline before coding (Lanes 2-3)"
---

Invoke the `allrounder-workflow` skill at **Phase 3: Alignment, Adaptive Spec & Output Contracts** (used for **Lanes `2–3`**; skipped for clear Lanes `0–1`).

### Plain-English Purpose
Prevent building the wrong thing. Before writing production code on complex, ambiguous, or AI-driven tasks, align on exact requirements, what is explicitly *out of scope*, and how success will be measured.

### Step-by-Step Instructions
1. **Resolve ambiguity without endless back-and-forth:**
   - If requirements are unclear, ask **at most 2 concise rounds** of structured questions (`ask_question` / `to-questionnaire` / `grill-with-docs`).
   - Do not guess silently on major product, security, or architecture choices.
2. **For Lane 2 (Major / Greenfield / High-Risk Software) — Lock a 1-page `SPEC.md`:**
   - If no spec exists, write `SPEC.md` (use `skills/allrounder-workflow/templates/SPEC.template.md`).
   - If modifying an existing spec, write a focused delta spec (`SPEC-<change>.md`) instead of overwriting unrelated history.
   - Include:
     - **Testable acceptance criteria** using `When/If <condition>, the system shall <behavior>` (`EARS` / `Given-When-Then`).
     - **Explicit Non-Goals** (what we will *not* build).
     - **Output/API contracts** (exact data shapes, CLI flags, or UI states).
   - Treat this spec as a **`<HARD-GATE>`**: do not start Phase 5 coding until the user approves it.
3. **For Lane 3 (AI / Agents / RAG / MCP / Data) — Pin an Offline Evaluation Baseline:**
   - Create or lock a **`>=20`-case offline evaluation dataset** (`evals/cases/*.json` or equivalent) *before* editing prompts, chunking, or agent logic—so improvements can be measured objectively rather than guessed.

### Exit Gate (When Is Phase 3 Done?)
The user has approved `SPEC.md` / `SPEC-<change>.md` (Lane 2) or the `>=20`-case offline eval baseline is locked (Lane 3). End your turn cleanly after saving the spec so user approval happens before planning.

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 3/9 (Spec & Alignment, Lanes `2–3`) — surfaced assumptions, testable `EARS`/`GWT` criteria, and explicit `Non-Goals`.
- **Useful Slash Commands Here:** `/allrounder-interview-me` (structured requirement Q&A), `/allrounder-to-spec` (convert notes into `SPEC.md`), `/allrounder-plan-review` (4-verb `STRIKE/REPLACE/COMMENT/APPROVE` plan/spec review).
- **`Next ->`** Wait for user sign-off on `SPEC.md`, then proceed to Phase 4 (`/allrounder-p4`).
