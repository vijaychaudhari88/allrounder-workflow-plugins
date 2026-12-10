---
description: "EGM Review Loop (from elephant-goldfish-model): Run fresh-context Goldfish review rounds until 2 consecutive clean rounds (capped at 5)"
---

Invoke the `allrounder-workflow` skill using **`egm-review-loop`** (from `elephant-goldfish-model`, Phase 7).

### Plain-English Purpose
Have a fresh, clean-context reviewer ("Goldfish"—no prior chat bias) audit the changes iteratively until two clean passes confirm quality.

### Step-by-Step Instructions
1. Spawn a fresh-context reviewer (`omitClaudeMd` / clean subagent) to run a blind comprehension + code/spec review.
2. Fix only verified issues (`interrogate`), re-run tests, and repeat review.
3. Stop after **2 consecutive clean rounds**—or trigger the circuit breaker at **5 rounds max** and report remaining rulings to the user.

### User Narration & Next Step
- **Step:** Phase 7 (Fresh-Context Goldfish Review) — summarize what this command checked/produced.
- **`Next ->`** Resolve findings via `/allrounder-egm-resolve`, then run Phase 8 (`/allrounder-p8`).
