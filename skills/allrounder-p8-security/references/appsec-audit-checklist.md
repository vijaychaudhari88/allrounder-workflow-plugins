# Defensive AppSec Audit Checklist & 7-Question Validation Gate

Adopted for defensive code auditing in **Phase 8 (`allrounder-p8-security`)** and `/allrounder-appsec`. Read only when performing an application/CI/cloud security review (progressive disclosure).

---

## 1. Defensive Vulnerability-Class Checklist

### Auth, Session & Access Control
- **IDOR / BOLA:** Does every endpoint fetching or mutating a record verify **object-level ownership / tenant membership**, not only authentication?
- **Privilege Escalation (BFLA):** Are admin/staff actions gated on role/permission checks at the handler/service boundary (not hidden only in UI)?
- **OAuth / OIDC / JWT:** Are JWT `alg` (`none` rejected), `iss`, `aud`, and `exp` validated server-side? Are OAuth `state` and `redirect_uri` strictly exact-matched (no open-redirect chains)?

### Server-Side, Injection & Parser Flaws
- **SSRF:** Are user-supplied URLs/webhooks validated against an allowlist of schemes/hosts and blocked from loopback, link-local (`169.254.169.254`), and private CIDR ranges *after* DNS resolution?
- **SQL / NoSQL / Command / Template Injection:** Are queries parameterized? Are shell calls (`subprocess` without `shell=True`, `execFile` instead of `exec`) argument-arrayed with validated inputs?
- **Path Traversal / Archive Slip:** Are file paths canonicalized (`realpath`) and strictly checked to start within the intended root directory?
- **GraphQL / API Abuse:** Are depth/complexity limits, introspection controls (prod), and field-level auth enforced?

### Client-Side & Transport
- **XSS / DOM Injection:** Is untrusted input escaped by context or avoided in raw HTML sinks (`dangerouslySetInnerHTML`, `innerHTML`, `v-html`)?
- **CSRF / CORS:** Do state-changing cookie-authenticated routes enforce CSRF tokens/`SameSite`? Is `Access-Control-Allow-Origin` never reflected dynamically alongside `Access-Control-Allow-Credentials: true`?
- **Race Conditions / TOCTOU:** Are balance deductions, coupon redemptions, or token uses wrapped in atomic transactions / idempotency locks?

### CI/CD, Supply Chain & Cloud IAM
- **GitHub Actions Injection:** Are untrusted `${{ github.event.* }}` expressions (PR titles, branch names, issue bodies, commit messages) **never** interpolated directly inside `run:` shell blocks?
- **Secret Exfiltration & OIDC:** Are `pull_request_target` workflows barred from checking out untrusted PR code with secrets? Are cloud IAM/OIDC trust policies scoped to exact repo + branch/environment?

---

## 2. The 7-Question Validation Gate (False-Positive Eliminator)

Before reporting or blocking on any candidate security finding, verify **all 7 questions**:
1. **Exact Location:** Can you point to the exact `file:line` sink and source?
2. **Untrusted Reachability:** Can an untrusted caller/input actually reach the sink (vs. dead code or build-time constant)?
3. **Missing Mitigation:** Have you verified there is no framework default, validator, middleware, or WAF/auth guard blocking the path?
4. **Trust Boundary Crossed:** Does exploiting it cross a real privilege, tenant, or confidentiality boundary?
5. **Minimal Preconditions:** Are the required preconditions realistic (not requiring full admin access already)?
6. **Concrete Impact:** Can you state the exact impact (data exposure, RCE, privilege escalation, integrity loss) without hand-waving?
7. **In-Scope Verification:** Is the target module in scope for the task (`check-careful`, no prohibited external scanning)?

If any question fails (`No`), downgrade to an informational note or discard—do not emit speculative noise.

---

## 3. Evidence Hygiene & Scope Guardrails
- **Read-Only Audit First:** Review code, configs, workflows, and diffs locally; never launch external active scans against third-party hosts.
- **PII & Secret Redaction:** Before writing findings into logs, PR comments, or `P9` release receipts, scrub tokens, cookies, API keys, emails, and internal IP addresses.
