---
description: "EGM Bootstrap (from elephant-goldfish-model): Initialize a new or unfamiliar repository with workspace rules, ledger, and structural map"
---

Invoke the `allrounder-workflow` skill using **`egm-bootstrap`** (from `elephant-goldfish-model`, Phases 1–2).

### Plain-English Purpose
Onboard cleanly onto a new or unfamiliar codebase by setting up governance files and mapping the architecture before making edits.

### Step-by-Step Instructions
1. Run `python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .` (or `scaffold` if the repo lacks `AGENTS.md` / `CONTEXT_LEDGER.md`).
2. Build a high-level structural overview (`zoom_out` + `structural`) using existing maps/graphs or directory scans, keeping `AGENTS.md` static and `< 200` lines.
3. Mark any unverified assumptions about the codebase with `[⚠️ UNVERIFIED]` in `CONTEXT_LEDGER.md`.

### User Narration & Next Step
- **Step:** Phase 1–2 (Workspace Onboarding) — summarize what this command checked/produced.
- **`Next ->`** Run `/allrounder-p2` (triage Lane/Profile) or `/allrounder-p3` (draft SPEC.md).
