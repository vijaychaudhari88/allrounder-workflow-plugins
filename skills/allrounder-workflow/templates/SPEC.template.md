# Spec · <Title> — V1 (`Lane 2 / Lane 3`)

**Target Profile(s):** `<web | android | macos | desktop | backend | script | ai>`  
**Status:** `proposed` | `approved` | `implemented` *(use `SPEC-DELTA.template.md` for post-ship changes; fold outcome here at `P9`)*

---

## 1. Problem & Success Outcome
- **Who / Why:** `<1–3 concise sentences stating the user/system need>`
- **Non-Goals / Deferred (V2 Backlog):**
  - `<explicitly excluded behavior or deferred idea — what & why>`

## 2. Existing Modules to Reuse
- `<path/symbol>` — `<why reused instead of reimplemented>`

## 3. Falsifiable Acceptance Criteria (`EARS` or `Given/When/Then`)
- **AC-1:** `WHEN` `<trigger/condition>` `THE SYSTEM SHALL` `<observable deterministic outcome>`
- **AC-2:** `Given` `<initial state>` `When` `<action>` `Then` `<assertion>` `And` `<invariant>`

## 4. Target Scope, Boundaries & Oracle Plan
- **Planned Write Globs:** `<disjoint directory/file globs if running parallel git worktrees>`
- **Never-Touch Paths:** `<tests held outside workspace, signing keys, workflows, unrelated modules>`
- **Verification Oracle:**
  - Layer 1 Static/Floor: `<syntax / typecheck / check-gate command>`
  - Layer 4 Runtime Oracle: `<Playwright A11y / adb test / xcodebuild / IPC / dry-run / 20-case AI eval>`
- **Open Assumptions:** `[UNVERIFIED] <assumption needing confirmation or empirical check>`

## 5. Locked Decisions
- **D1:** `<decision taken during P3 alignment>` — `<why> (locked: do not re-open in P4/P5 without a SPEC delta)`

## 6. Data & Persistence Contract
- **Storage:** `<where state lives: localStorage key / DB table / file path / none>`
- **Schema & Versioning:** `<shape, version field, migration rule>`
- **Lifecycle:** `<retention, cap, clear/delete, corruption fallback>`
