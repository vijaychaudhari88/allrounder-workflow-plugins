---
description: "Constraints (from addyosmani/agent-skills): Enforce explicit hard boundaries (always do, ask first, never do) before implementation"
---

Invoke the `allrounder-workflow` skill using **`constraints`** (from `addyosmani/agent-skills`, Phases 1 & 3).

### Plain-English Purpose
Lock down non-negotiable guardrails upfront so the agent never violates security, compatibility, or scope limits.

### Step-by-Step Instructions
1. List explicit constraints in three buckets: **Always Do**, **Ask First**, and **Never Do** (including `.out-of-scope/` and `.ignore` boundaries).
2. Verify proposed changes against every constraint before writing code.
3. Flag any conflict immediately rather than silently bypassing a constraint.

### User Narration & Next Step
- **Step:** Phase 3 / 8 (Always / Ask-First / Never Guard) — summarize what this command checked/produced.
- **`Next ->`** Proceed to `/allrounder-p4` (planning) or `/allrounder-p8` (security & gate check).
