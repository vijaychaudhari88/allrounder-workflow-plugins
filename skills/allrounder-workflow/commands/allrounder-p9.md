---
description: "Phase 9 (Verified Release Receipt & Lessons Learned): Bind verification to git HEAD, update state ledger, and turn mistakes into permanent checks (Lanes 0-3)"
---

Invoke the `allrounder-workflow` skill at **Phase 9: Release, Telemetry, SRE Replay & Compound Learning** (runs on **all tasks**, Lanes `0–3`).

### Plain-English Purpose
Close the task cleanly with verifiable proof tied to the exact final code state, save what happened so future sessions can pick up seamlessly, and turn any lessons learned into permanent automated guardrails.

### Step-by-Step Instructions
1. **Emit a `HEAD`-bound Verification / Ship Receipt:**
   - Record the exact commands run *after the last edit*, their observed pass counts, and the current git `HEAD` commit hash (`git rev-parse --short HEAD`).
   - If wrapping up a feature branch, run the branch-completion checklist (`finishing-a-development-branch`: verify clean status, merge/PR readiness, clean temporary worktrees).
2. **Update State Ledger & Debt Tracking:**
   - Update `CONTEXT_LEDGER.md` (`Modified Files`, `Active Modules`, `Active Errors`, `Pending Tasks`) so the next session or `/compact` has accurate ground truth.
   - If any intentional shortcut was taken, document it with `shortcut: <ceiling>, <trigger>` so it is never forgotten.
   - If handing off to a future session, prepare a crisp `/handoff` summary.
3. **Compound Learning (`/retro` -> Permanent Guardrails):**
   - Review any friction, bugs, or review catches from this task (`reflect` / `/retro`).
   - Convert recurring mistakes into deterministic lints, pre-commit hooks, test cases, or skill rules (`encode-lessons-in-structure`)—never just a mental note.

### Exit Gate (When Is Phase 9 Done?)
Final verification receipt is tied to current code/commit state, `CONTEXT_LEDGER.md` is up to date, and any `/retro` improvements are codified or tracked.

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 9/9 (Release Receipt & Compound Learning) — present exact `HEAD` commit hash, observed test counts, and updated ledger state.
- **Useful Slash Commands Here:** `/allrounder-show-me-your-work` (full proof trail), `/allrounder-retro` (convert repeated friction into permanent lints/hooks), `/allrounder-finishing-a-development-branch` (branch/PR cleanup), `/allrounder-ponytail-debt` (audit tracked shortcuts).
- **`Next ->`** Ready to commit/push/merge (or start your next task with `/allrounder`).
