---
description: "Automate Me (from pstack): Convert a repeated manual workflow or multi-step check into a reusable skill or script"
---

Invoke the `allrounder-workflow` skill using the **`automate-me`** pattern (from `plugins/pstack`, Phase 9).

### Plain-English Purpose
Stop repeating the same manual prompts or shell sequences—turn them into a permanent, deterministic script or `SKILL.md`.

### Step-by-Step Instructions
1. Identify the repeated workflow, its exact inputs, outputs, and failure modes.
2. Choose the lightest durable form: a shell/Python check script, a pre-commit hook, or a focused `SKILL.md` + slash command.
3. Build it with zero `TODO`/`FIXME` stubs, document usage, and verify it passes `repo check script if present`.

### User Narration & Next Step
- **Step:** Phase 9 (Skill/Command Automation) — summarize what this command checked/produced.
- **`Next ->`** Run `skills/allrounder-workflow/bin/allrounder.py check-gate --root .` and rebuild `release-manifest.json` if skills changed.
