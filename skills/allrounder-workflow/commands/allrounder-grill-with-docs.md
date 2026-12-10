---
description: "Grill With Docs (from mattpocock/skills): Stress-test a proposed plan against existing project docs and architecture rules"
---

Invoke the `allrounder-workflow` skill using **`grill-with-docs`** (from `mattpocock/skills`, Phase 3).

### Plain-English Purpose
Challenge your own plan by checking it against the project's existing documentation, ADRs, and research before writing code.

### Step-by-Step Instructions
1. Locate relevant docs (`docs/`, `docs/ / README.md`, `research-study/`, `CONTEXT_LEDGER.md`) using ranged reads.
2. Walk down the decision tree of the proposed design and verify every assumption against the docs (using subagents for fact-fetching if needed).
3. Surface contradictions, missing edge cases, or `.out-of-scope/` conflicts and resolve them with the user.

### User Narration & Next Step
- **Step:** Phase 3 (Docs Stress-Test) — summarize what this command checked/produced.
- **`Next ->`** Capture resolved constraints in `/allrounder-to-spec` (`/allrounder-p3`), then `/allrounder-p4`.
