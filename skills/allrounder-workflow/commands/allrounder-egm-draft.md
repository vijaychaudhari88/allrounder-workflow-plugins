---
description: "EGM Draft (from elephant-goldfish-model): Draft a clear spec or design document with explicit [⚠️ UNVERIFIED] / [⏳ ACK] assumption tracking"
---

Invoke the `allrounder-workflow` skill using **`egm-draft`** (from `elephant-goldfish-model`, Phase 3).

### Plain-English Purpose
Write structured design docs or specs that honestly flag what is verified vs. what is still an assumption.

### Step-by-Step Instructions
1. Draft the spec/design doc using `skills/allrounder-workflow/templates/SPEC.template.md`.
2. Tag every unconfirmed fact with `[⚠️ UNVERIFIED]` and every user-accepted risk/assumption with `[⏳ ACK]`.
3. Present the draft for review before moving to implementation.

### User Narration & Next Step
- **Step:** Phase 3 (Spec / Design Draft) — summarize what this command checked/produced.
- **`Next ->`** Review `[⚠️ UNVERIFIED]` assumptions and get approval (`/allrounder-plan-review`), then `/allrounder-p4`.
