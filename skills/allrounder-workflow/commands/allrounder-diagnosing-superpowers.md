---
description: "Diagnosing Skills/Hooks (from obra/superpowers): Troubleshoot why a skill, slash command, or hook is not loading or triggering"
---

Invoke the `allrounder-workflow` skill using **`diagnosing-superpowers`** (from `obra/superpowers`, Phase 1).

### Plain-English Purpose
Quickly debug broken skill discovery, invalid frontmatter, symlink issues, or hook execution failures.

### Step-by-Step Instructions
1. Check `SKILL.md` frontmatter syntax (`name`, `description`, `allowed-tools`) and file paths (`python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root .`).
2. Verify symlinks/permissions on `.githooks/` / `.git/hooks/pre-commit` and plugin manifests (`.antigravity-plugin/`, `.claude-plugin/`, `.gemini/`, etc.).
3. Report the exact misconfiguration and fix it cleanly.

### User Narration & Next Step
- **Step:** Phase 1–2 (Skills & Hook Diagnostics) — summarize what this command checked/produced.
- **`Next ->`** Run `skills/allrounder-workflow/bin/allrounder.py check-gate --root .` or `/allrounder-p1`.
