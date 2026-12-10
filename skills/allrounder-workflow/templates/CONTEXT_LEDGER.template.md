# Anchored Context Ledger

Canonical state anchor preserved across `/clear`, `/handoff`, and `50%–60%` `/compact` cycles. Update before any context reset or milestone boundary.
**Owner: Orchestrator** (phase agents emit Ledger delta blocks in artifacts; they never edit this file directly).

## 1. Modified Files
- `<relative/path>` — short purpose of change

## 2. Active Modules
- `<module_path>`: `function_or_class()` — verified signature / contract

## 3. Active Errors
- None blocking (or exact failing command, exit code, and root cause)

## 4. Architectural Invariants
- Target profile: `<web | android | macos | desktop | backend | script | ai | game | custom>`
- Active lane: `<Lane 0 | Lane 1 | Lane 2 | Lane 3>`
- Environment constraints (e.g., `$TMPDIR` on Termux, single `uiautomator` owner on Android, static `AGENTS.md < 200` lines)

## 5. Pending Tasks
- [ ] `<ordered task item>`

## 6. Operational Constraints
- Rulings made (`Ruling: ...`) and deliberate simplifications (`shortcut: <ceiling>, <when-to-upgrade>`)
- Verification gate status (`check-gate`, tests, and review separation)

## 7. Phase Artifact Registry
| Phase | Artifact Path | Status |
|-------|---------------|--------|
| P1 | workflow-run/P1-substrate.md | PASS |
| P2 | workflow-run/P2-triage.md | PASS |
| P3 | workflow-run/P3-spec.md | PASS |
| P4 | workflow-run/P4-plan.md | PASS |
| P5 | workflow-run/P5-execute.md | PASS |
| P6 | workflow-run/P6-verify.md | PASS |
| P7 | workflow-run/P7-review.md | PASS |
| P8 | workflow-run/P8-security.md | PASS |
| P9 | workflow-run/P9-release.md | PASS |
