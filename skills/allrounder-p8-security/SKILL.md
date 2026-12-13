---
name: allrounder-p8-security
description: Phase 8 (Security, Privacy, Egress Firewall & AI-BOM): Run check-gate, repo check script if present, secret/PII/injection/egress/floor-guard/skill_scanner checks, and verify ignore shields.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 0-3)
allowed-tools: read_file run_command
---

# Phase 8: Security, Privacy, Egress Firewall & AI-BOM (`L0–L3`)

Use this modular skill before finalizing or committing any task (`check-careful`, `staged-secret-scan`, `skill_scanner`, `floor-guard`).

## Checklist
1. **Deterministic Gates:**
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --lane <N> --strict-ledger
   # (Or omit --lane for stateless CI/hygiene checks; add --check-diff if preparing a commit.)
   ```
   *(And `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --check-diff` if preparing a commit.)*
2. **Security, Privacy & Supply-Chain Controls:**
   - Zero leaked secrets, API keys, `.env` values, or PII in code/docs/diffs.
   - Zero deleted/weakened test assertions (`floor-guard`), prompt injections, or unauthorized network egress.
   - Pre-flight destructive command guard (`check-careful`) and dependency release-age cooldown checks.
3. **Defensive AppSec Audit & 7-Question Validation Gate (`/allrounder-appsec`):**
   - For changes touching auth, endpoints, parsers, file/URL handling, CI/CD workflows, or cloud IAM, load [references/appsec-audit-checklist.md](references/appsec-audit-checklist.md).
   - Validate every candidate finding through the **7-Question Validation Gate** (exact `file:line`, untrusted reachability, missing mitigation, boundary crossed, realistic preconditions, concrete impact, in-scope) and scrub PII/tokens from evidence before saving receipts.
   - Choose audit depth with the workflow matrix (diff review → unit review → cross-unit/lifecycle/dependency passes), record findings under the three-verdict contract (`confirmed` / `needs_validation` / `rejected`), and apply the sandbox execution rules; threat-model draft and baseline modes: [references/security-audit-workflows.md](references/security-audit-workflows.md).
4. **Ignore Boundaries:** Confirm large/reference dirs, `**/graphify-out/`, raw `graph.json`, and `_extract/` remain excluded by `.gitignore` and `.ignore`.

## Exit Gate
`check-gate` and any repo check script if present pass with zero errors. Proceed to `allrounder-p9-release`.

## Sources and References (Vendor Provenance)
- `security-and-hardening` — `vendor/upstream/addyosmani__agent-skills/skills/security-and-hardening/SKILL.md`
- `accessibility-engineering` — `vendor/upstream/addyosmani__agent-skills/skills/accessibility-engineering/SKILL.md`
- Security audit workflows & validation discipline — `vendor/upstream/cloudflare__security-audit-skill/skills/security-audit/SKILL.md`

## User Narration & Commands
Report security/secret/ignore/gate status cleanly (with redacted evidence), list useful commands (`/allrounder-appsec` defensive AppSec + 7-Question Gate audit, `/allrounder-constraints` validate boundary rules, `/allrounder-p8` re-run security & workspace gates), and state **`Next ->`** Phase 9 (`/allrounder-p9`).
