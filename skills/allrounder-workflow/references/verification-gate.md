# Verification Before Completion & Direct Proof Gate

**Core Principle:** Evidence before claims, always. Violating the letter of this rule is violating the spirit of this rule.

---

## 1. The Iron Law (`verification-before-completion`)

```text
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you have not run the verification command **after your final edit** and read its output, you cannot claim it passes.

### The 5-Step Gate Function

1. **IDENTIFY:** Which command proves this specific claim?
2. **RUN:** Execute the full command directly via `allrounder.py prove-run --root . --lane <N> -- <cmd...>`.
3. **READ:** Inspect the actual exit code and bounded output (`$TMPDIR/allrounder-proofs/logs/` for full redacted logs).
4. **VERIFY:** Does the observed output confirm the claim?
   - If **NO**: Report actual status with observed failure counts.
   - If **YES**: State the claim *with* exact command, exit code, and observed counts.
5. **CLAIM:** Only now declare completion or emit the Phase 9 ship receipt.

---

## 2. Direct Verification (`principle-prove-it-works`)

Verify every output by checking the **real artifact directly**: run the feature, read the actual value, inspect the `git diff`.

- **Proxies do not count:** File mtimes, subagent self-reports, cached output, `"it compiles"`, or syntax/lint checks alone never prove runtime behavior.
- **Suspect the observation method first:** When a check fails or returns empty, verify the test/command/path before blaming the system.
- **Script repeatable checks:** Deterministic `prove-run` checks beat one-time manual looks.

| Claim | Requires | Not Sufficient (Proxy) |
| :--- | :--- | :--- |
| Tests pass | `prove-run` test command: `0` failures | Previous run, `"should pass"` |
| Build succeeds | `prove-run` build command: exit `0` | Linter/typecheck passing |
| Bug fixed | Original symptom repro passes | Code changed, assumed fixed |
| Regression test works | Red-green / planted-bug cycle verified | Test passes once |
| Subagent completed | VCS diff + independent check pass | Subagent reports `"success"` |
| Requirements met | Line-by-line `SPEC.md` checklist | Unit tests passing |

---

## 3. Red Flags & Rationalization Prevention — STOP

If you catch yourself thinking any of the following, **STOP and run `prove-run`**:
- `"Should work now"` / `"Probably fixed"` / `"Seems to pass"`
- Expressing satisfaction (`"Done!"`, `"Great!"`, `"Perfect!"`) before fresh verification
- Trusting a subagent's `"success"` without checking `git diff` and running checks
- Relying on a partial check, linter-only check, or pre-edit test run

| Excuse | Reality |
| :--- | :--- |
| `"Should work now"` | Run `prove-run` after the last edit |
| `"I'm confident"` | Confidence is not evidence |
| `"Just this once"` | No exceptions |
| `"Linter / tsc passed"` | Linter/typecheck is not runtime behavior |
| `"Subagent said success"` | Verify VCS diff and run checks independently |
| `"Partial check is enough"` | Partial proves nothing |

---

## 4. Lane-Proportional CLI Enforcement (`allrounder.py`)

- **Record proof (`P5`/`P6`/`P7` fixes):**
  ```bash
  python3 .agent/skills/allrounder-workflow/bin/allrounder.py prove-run --root . --lane <N> -- <cmd...>
  ```
- **Enforce gate (`P8`/`P9`):**
  ```bash
  python3 .agent/skills/allrounder-workflow/bin/allrounder.py check-gate --root . --lane <N> --strict-ledger
  ```
- **`Lane 0`:** Enforces `<= 2` files and `<= 100` lines (`LANE0_OVERFLOW`); non-doc edits outside `{.md, .txt, .rst}` require a fresh `prove-run` receipt.
- **`Lanes 1–3`:** Require a fresh workspace-bound `proof-receipt.json` (`<git-dir>/allrounder/proof-receipt.json` or `$TMPDIR` non-git fallback) with all checks at `exit_code == 0`, rejecting `RECEIPT_MISSING`, `RECEIPT_STALE`, `RECEIPT_NONZERO_EXIT`, and `RECEIPT_PROXY_ONLY`.
