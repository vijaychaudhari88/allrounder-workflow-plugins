---
description: "Phase 8 (Security, Secrets, Privacy & Quality Gate): Scan for leaked secrets, deleted assertions, prompt injections, dangerous commands, and ignored files (Lanes 0-3)"
---

Invoke the `allrounder-workflow` skill at **Phase 8: Security, Privacy, Egress Firewall & AI-BOM** (runs on **all tasks**, Lanes `0–3`).

### Plain-English Purpose
Run deterministic automated safety gates before anything can be considered done or committed—catching leaked API keys, weakened tests, unsafe shell commands, prompt injections, or accidentally staged huge/ignored directories.

### Step-by-Step Instructions
1. **Run the deterministic workspace & workflow gates:**
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger
   ```
   *(If running inside this source repo, also run any repo check script if present and `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --check-diff` when preparing a commit. In external projects, invoke `skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger`.)*
2. **Verify security, privacy, and supply-chain controls:**
   - **Secrets & PII:** Confirm no `.env` values, API keys, tokens, or PII exist in code, docs, or staged diffs (`staged-secret-scan`).
   - **Test integrity (`floor-guard`):** Confirm no assertions were deleted or skipped to fake a pass.
   - **AI/Skill safety:** Check `SKILL.md` frontmatter/links (`skill_lint`) and scan tool/doc inputs for prompt injections or unsafe external egress (`skill_scanner` / egress firewall).
   - **Dangerous commands & dependencies:** Respect `check-careful` (no destructive `rm -rf` / force-push without explicit approval) and supply-chain release-age cooldown checks for new dependencies.
3. **Verify ignore boundaries:**
   - Confirm large/reference dirs, `**/graphify-out/`, raw `graph.json` dumps, and `_extract/` remain excluded by `.gitignore` and `.ignore`.

### Exit Gate (When Is Phase 8 Done?)
`allrounder.py check-gate --root . --strict-ledger` (plus any repo check script if present) prints `PASSED` with zero errors. Proceed to Phase 9 (`/allrounder-p9`).

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 8/9 (Security & Quality Gate) — report secret/PII/assertion/ignore/gate verification results cleanly.
- **Useful Slash Commands Here:** `/allrounder-appsec` (defensive AppSec + 7-Question Validation Gate audit), `/allrounder-constraints` (validate Always/Ask-First/Never boundaries).
- **`Next ->`** Phase 9 (`/allrounder-p9`) to emit the `HEAD`-bound release receipt and update `CONTEXT_LEDGER.md`.
