---
description: "Phase 4 (Task Breakdown & Safe Workspace Isolation): Split big work into non-overlapping tasks, isolate git worktrees, and clear stale chat context (Lanes 2-3)"
---

Invoke the `allrounder-workflow` skill at **Phase 4: Architecture Decomposition, DAG & Worktree Isolation** (used for **Lanes `2–3`**).

### Plain-English Purpose
Break large features into clean, ordered pieces before editing files—and if multiple agents or tasks run in parallel, give each one its own file ownership and git worktree so they don't overwrite each other. Then clear planning chatter so coding starts with a sharp, clean context window.

### Step-by-Step Instructions
1. **Architect & decompose into an acyclic task graph (DAG):**
   - Run the **`architect`** discipline (`pstack`): trace every touched system, sketch **two different shapes** (types, signatures, module boundaries), and pick the shape where each piece of state has **one owner**, each task has **one way** to do it, and callers need to know **the least** (escalate large/contested designs to `arena`).
   - Break the approved spec into small, verifiable tasks (`to-tickets` / `domain-modeling`) with explicit dependencies (no circular dependencies).
   - Check module boundaries (`boundary-discipline`) and downstream impact (`blast-radius`).
2. **Assign disjoint file ownership & isolate parallel work:**
   - Give each parallel worker/subagent **disjoint write globs** (no two workers editing the same file simultaneously) and pass an explicit worker brief (`skills/allrounder-workflow/templates/SUBAGENT_BRIEF.template.md`).
   - When running parallel branches, create isolated `git worktree` directories and verify `.gitignore` excludes worktree/scratch artifacts.
3. **Anchor state & reset context before coding:**
   - Record the active plan and invariants in `CONTEXT_LEDGER.md`.
   - Issue `/clear` (or `/compact` if continuing the same session at `50%–60%` context) so Phase 5 execution does not carry stale brainstorming noise.

### Exit Gate (When Is Phase 4 Done?)
Task DAG is ordered with no cycles, file ownership/worktrees are isolated, `CONTEXT_LEDGER.md` is updated, and `/clear` (or `/compact`) has prepared a clean context for Phase 5 (`/allrounder-p5`).

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 4/9 (Architecture & Task Split, Lanes `2–3`) — structural design choice, ordered tasks, and isolated file ownership.
- **Useful Slash Commands Here:** `/allrounder-architect` (compare 2 shapes), `/allrounder-to-tickets` (split spec into ordered tasks), `/allrounder-using-git-worktrees` (isolate parallel branches), `/allrounder-handoff` (save clean reset state).
- **`Next ->`** Reset context (`/clear` or `/compact`) and proceed to Phase 5 (`/allrounder-p5`).
