---
description: "Phase 2 (Task Sizing, Platform Selection & Reuse Search): Decide workflow depth (Lane 0-3), pick target platform (web, android, macos, desktop, backend, script, ai, game, custom), and find existing code to reuse"
---

Invoke the `allrounder-workflow` skill at **Phase 2: Intake, Triage & Knowledge Discovery** (runs on **all tasks**, Lanes `0–3`).

### Plain-English Purpose
Avoid over-engineering simple tasks (and avoid under-planning risky ones). Pick the exact workflow size (**Lane**), the exact platform verification rules (**Target Profile**), and search existing project maps first so you don't reinvent code or waste tokens reading irrelevant files.

### Step-by-Step Instructions
1. **Classify the task into a Lane (`0–3`) and Target Profile:**
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py classify --task "<describe the user request>"
   ```
   - **Lanes:**
     - `Lane 0` — Quick fix / single script (`<=100` lines, `<3` files, clear goal). Skips Phases 3, 4, and 7.
     - `Lane 1` — Standard multi-file feature or bug fix. Skips Phases 3 and 4, keeps Phase 7 review.
     - `Lane 2` — Major architecture, greenfield app, auth/payments, DB schema, or ambiguous requirements. Runs all 9 phases (`P1–P9`).
     - `Lane 3` — AI / Agent / RAG / MCP / Data eval work. Runs all 9 phases (`P1–P9`) with offline eval gating.
   - **Target Profiles:** `web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`.
2. **Check already-rejected ideas (`.out-of-scope/`):**
   - Look for `.out-of-scope/*.md` (if present) so you do not re-propose features or approaches that were already explicitly ruled out.
3. **Locate before reading (Token-Economy Rule):**
   - Search structural maps (`docs/ / README.md`, `graphify query`, or `rg --files`) first.
   - Read only targeted line ranges (`<=200` lines per `read_file` call) or single markdown sections (`md-section`) instead of loading whole files.
   - Map dependencies/impact (`blast-radius`) and mark any unconfirmed guess with `[⚠️ UNVERIFIED]`.

### Exit Gate (When Is Phase 2 Done?)
State the chosen **Lane (`0–3`)**, **Target Profile (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`)**, **existing files/patterns to reuse**, and any **`[⚠️ UNVERIFIED]` assumptions**. *(Note: if outside the source repo, run `skills/allrounder-workflow/bin/allrounder.py classify`.)*

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 2/9 (Triage & Discovery) — locked Lane (`0–3`), Target Profile (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`), and files to reuse.
- **Useful Slash Commands Here:** `/allrounder-ketchup` (summarize recent changes), `/allrounder-blast-radius` (map downstream callers before editing), `/allrounder-p2` (re-classify task).
- **`Next ->`** Phase 3 (`/allrounder-p3`) for Lanes `2–3`, or jump straight to Phase 5 (`/allrounder-p5`) for Lanes `0–1`.
