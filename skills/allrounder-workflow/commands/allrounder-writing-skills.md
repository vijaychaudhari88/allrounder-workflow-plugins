---
description: "Writing Skills (from obra/superpowers): Author and test new SKILL.md agent skills using TDD principles"
---

Invoke the `allrounder-workflow` skill using **`writing-skills`** (from `obra/superpowers`, Phase 9).

### Plain-English Purpose
Build new agent skills that actually work reliably across agents by testing them just like code.

### Step-by-Step Instructions
1. Keep `SKILL.md` concise (`<500` lines), with valid AAIF frontmatter (`name` matching folder, space-separated `allowed-tools`).
2. Write clear trigger descriptions, explicit anti-rationalization rules, and concrete examples.
3. Validate with `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root .` and `evals/cases/*.json` before shipping.

### User Narration & Next Step
- **Step:** Phase 9 (Author & Test New SKILL.md) — summarize what this command checked/produced.
- **`Next ->`** Validate frontmatter, evals (`evals/run_evals.py`), and manifest (`--build-manifest`).
