---
description: "Ponytail Debt (from ponytail): Scan and list every shortcut: <ceiling>, <trigger> debt marker as a clear ledger"
---

Invoke the `allrounder-workflow` skill using **`ponytail-debt`** (from `ponytail`, Phase 9).

### Plain-English Purpose
Track intentional shortcuts transparently so temporary trade-offs never become hidden permanent technical debt.

### Step-by-Step Instructions
1. Search tracked workspace files (`rg -n "shortcut:|ponytail:"`) while honoring `.ignore`.
2. List every shortcut with its `file:line`, stated ceiling, and trigger condition for paying it down.
3. Flag any shortcut whose trigger condition has already been met.

### User Narration & Next Step
- **Step:** Phase 9 (Shortcut Debt Audit) — summarize what this command checked/produced.
- **`Next ->`** Confirm every intentional shortcut has a `ceiling` + `trigger`, then finish `/allrounder-p9`.
