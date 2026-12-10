---
description: Run a read-only defensive AppSec & CI/CD audit over changed files or a target module using the 7-Question Validation Gate and evidence hygiene rules.
---

# Allrounder Defensive AppSec Audit (`/allrounder-appsec`)

Run a focused, low-noise security code review on `git diff` or the requested files/modules (read-only—do not alter unrelated code).

## Steps
1. **Load Checklist (Progressive Disclosure):** Read `skills/allrounder-p8-security/references/appsec-audit-checklist.md`.
2. **Inspect Scope:** Use `git diff` or targeted `read_file` ranges (respecting `.ignore` / `.agentignore`; use detected token-savers like `rtk` or `agy-fast_fast`). Check:
   - Auth, object/tenant authorization (IDOR/BOLA), OAuth/JWT checks
   - SSRF, SQL/command/template injection, path traversal, GraphQL limits
   - XSS/CSRF/CORS, race conditions / TOCTOU
   - GitHub Actions expression injection, `pull_request_target`, Cloud IAM/OIDC scope
3. **Apply the 7-Question Validation Gate:** Discard or downgrade any theoretical/unverified warning that lacks an exact `file:line`, reachable untrusted input, broken trust boundary, or missing mitigation.
4. **Evidence Hygiene:** Redact any tokens, keys, cookies, or PII before reporting findings.
5. **Verify Gates:** Run:
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger
   ```

### User Narration & Next Step
- **Step:** Phase 8 (Defensive AppSec + 7-Question Gate) — summarize what this command checked/produced.
- **`Next ->`** Fix confirmed `file:line` vulnerabilities and finish Phase 8 (`/allrounder-p8`) -> Phase 9 (`/allrounder-p9`).
