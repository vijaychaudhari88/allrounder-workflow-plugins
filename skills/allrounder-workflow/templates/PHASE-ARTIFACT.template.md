# P<N> · <Phase name>
- Status: PASS | CONDITIONAL | FAIL | BLOCKED
- Round: <n>/<max>  (max = 5 per existing fix-loop cap)
## Exit criteria
| # | Criterion | Result | Oracle | Evidence |
|---|-----------|--------|--------|----------|
| 1 | <criterion description> | PASS | real | <path or command output> |
| 2 | <criterion description> | FAIL | real | <path or command output> |
| 3 | <criterion description> | N/A | n/a | <reason> |
(Result ∈ PASS | PARTIAL | FAIL | N/A; Oracle ∈ real | dom-fallback | static | n/a)
## Evidence
<links to logs, screenshots, test outputs, or command outputs that support the exit criteria>
## Findings
| ID | Severity | File:line | Issue | Disposition | Fix |
|---|----------|-----------|-------|-------------|-----|
| F1 | blocker | path/to/file.py:42 | <description> | fixed | <summary of fix> |
| F2 | major | path/to/file.ts:10 | <description> | accepted-risk | <rationale> |
| F3 | minor | path/to/file.md:5 | <description> | deferred | <when to address> |
(Severity ∈ blocker | major | minor | info; Disposition ∈ fixed | deferred | accepted-risk)
## Accepted risks
| ID | Rationale | Approver | Expiry |
|---|-----------|----------|--------|
| AR1 | <why this risk is accepted> | <name or id> | 2026-12-31 |
## Ledger delta
### Modified Files
- <relative/path> — short purpose of change
### Active Modules
- <module_path>: `function_or_class()` — verified signature / contract
### Active Errors
- None blocking (or exact failing command, exit code, and root cause)
### Architectural Invariants
- Target profile: <web | android | macos | desktop | backend | script | ai | game | custom>
- Active lane: <Lane 0 | Lane 1 | Lane 2 | Lane 3>
- Environment constraints (e.g., $TMPDIR on Termux, single uiautomator owner on Android, static AGENTS.md < 200 lines)
### Pending Tasks
- [ ] <ordered task item>
### Operational Constraints
- Rulings made (Ruling: ...) and deliberate simplifications (shortcut: <ceiling>, <when-to-upgrade>)
- Verification gate status (check-gate, tests, and review separation)
## Next-phase inputs
<key outputs, decisions, or artifacts that the next phase needs>