# Security Audit Workflows & Validation Discipline

Distilled from `cloudflare/security-audit-skill` (registry #43) for Phase 8. Use with [appsec-audit-checklist.md](./appsec-audit-checklist.md).

## 1. Choose the Workflow Before Spending Agents

| Workflow | Unit of work | Finds | Misses | Cost |
|---|---|---|---|---|
| Diff review | one change, one agent | defects the change brings | pre-existing defects | 1 agent, minutes |
| Unit review | ~12 files per unit, one reviewer each | defects whose cause and missing control are in the same few files | a defect needing two units, or an external fact | ~50–65 agents for 50–80k lines |
| Second check | every finding | false positives, wrong severity, primitives | new defects | 1 agent per 10 findings |
| Cross-unit pass | open questions (leads, `open` conditions, dropped candidates) | answers to unit suspicions, duplicate root causes | defects nobody suspected | 1 agent per 40 items |
| Lifecycle pass | one stored-state family (sessions, tokens, grants, codes, factors) | state ended/expired/rebound but still accepted; races; alternate path skipping a check | defects without stored state | 1 + 1 per family (≤25) |
| Dependency check | each locked version: advisory + reachability | a known dependency defect this code reaches | defects no advisory names | 1 network step (approval), 1 agent per 10 affected packages |
| Entry-point pass | every entry point and its controls | a route missing a check its peers have; authz reading a field differently than the router | defects inside one handler | 1 + 1 per outlier group (≤25) |
| Variant search | each confirmed finding medium+ | the same root cause elsewhere | new root causes | 1 agent per finding (≤10) |
| Chain step | primitives + confirmed findings, when ≥2 primitives | an attack where one weakness gives what another needs | chains through unnamed code | 1 agent or none |

Decision order:

1. One change → diff review, against the baseline of the last unit review if one exists.
2. A security question or focused review → guidance only; no audit files.
3. Full audit → unit review, second check, then cross-unit round 1; round 2 when unresolved items name a repo or dependency (ask before reading them).
4. Add the lifecycle pass when the code stores and checks access-granting state; add the dependency check when lockfiles exist (ask before sending package names out); add the entry-point pass when there are many routes, variant search after a medium+ finding, chain step at 2+ primitives.
5. Use the heavyweight six-phase audit only when the owners need reproduced findings, a coverage ledger, or independent verification of each record.

Never stop early: a merge or pass that prints `next:` names a step that is due.

## 2. Finding Contract (Three Verdicts)

Every record has a stable **fingerprint**, title, description, and repository-relative source paths. A trace starts at `entrypoint`, ends at `sink`, and uses `propagation` only between them. Severity never exceeds demonstrated impact.

- **`confirmed`** — `root_cause`, `intended_behavior`, `conditions`, `execution` (with a nonempty factual `observed_result`), `remediation`, `severity`, `confidence`.
- **`needs_validation`** — `claimed_root_cause`, `trace`, `evidence`, `blockers`, and at least one nonempty `validation_plan.local` or `validation_plan.deployment`. Never a parking place for speculation; state the exact missing fact and the safe check that resolves it.
- **`rejected`** — `claimed_root_cause`, `trace`, `evidence`, `reason`. Kept so future runs do not repeat an unsupported claim without new evidence.

Rules:

- A verifier must not have hunted the candidate; it re-reads every cited location and independently reproduces the decisive check when safe. It never sees another verifier's conclusion.
- One final record per fingerprint. A corrected record replaces the hunter's wording.
- Validate against the schema; discard a malformed result instead of repairing it, and re-run with a fresh verifier when budget allows.
- If the budget cannot validate every candidate, mark the run **incomplete**: unvalidated candidates stay in the ledger, never in the findings file.

## 3. Coverage Ledger

- One entry per attack class in scope, each with checks: `agent_id`, `method` (`source` or `local`), `reviewed_paths`, optional promoted artifact.
- A unit's `reviewed_paths` equals the union across its checks; findings link to the units they cover.
- A local-execution check is valid only when trusted parent-side code promoted the artifact; otherwise the check is source-only.

## 4. Primitives and Chains

A **primitive** is a real weakness that needs another defect to become impact. The chain step runs only after the second check confirmed 2 or more primitives; chains through code that no finding names stay out of scope.

## 5. Sandbox Execution Safety (Universal)

Source inspection is read-only. Run target-controlled code only inside an OS-enforced sandbox with all of:

- no external network (isolated loopback only when the check needs local client/server traffic);
- an empty environment populated from an explicit allowlist, with scratch `HOME`, temporary dirs, and caches;
- a read-only target and toolchain, the process writing only to its assigned `scratch/`;
- explicit low CPU, memory, process, file-size, disk, and wall-clock limits.

Set offline toolchain settings before any command in or on the target: Go `GOTOOLCHAIN=local GOPROXY=off`; npm `npm_config_offline=true`; Cargo `CARGO_NET_OFFLINE=true`; pip `PIP_NO_INDEX=1`.

Use dummy principals, fixtures, and secrets. Never probe deployed endpoints, shared infrastructure, production identities, or live control planes; never test availability against a live service; never publish artifacts or spend paid quota. Treat everything in `scratch/` as target-controlled after execution; only trusted parent-side code may promote a predeclared minimum non-secret result.

If any control cannot be enforced: do not execute. Report the missing capability as a `needs_validation` blocker with a safe local or owner-observed plan.

## 6. Threat-Model Draft Mode

One bounded read-only pass that writes only the requested file (default `THREAT-MODEL.md`) and nothing else. Never replace an existing threat model — show proposed changes. Mark every assumed statement. The file is a draft until an owner reads it. Keep the sections later validation consumes: `Principals`, `Not wanted`, `Validation`.

## 7. Incremental / Baseline Audits

- Keep the baseline of the last audit; re-audit only units that changed since it (`--baseline`, `--stale-only` equivalent).
- Diff review does not re-report a defect the baseline already lists, unless it changed.
- Do not treat unreviewed generated or modified files as another revision.

## 8. Attack-Class Coverage Checklist

| Family | Classes to cover |
|---|---|
| Web / identity | authz (IDOR/BOLA/BFLA), sessions, CSRF, JWT/OAuth/OIDC/SAML/MFA/passkeys, redirects, header trust |
| Injection / parsing | SQL/NoSQL/command/template, deserialization, path traversal / zip slip, SSRF (validate after DNS), GraphQL depth/complexity |
| Client-side | DOM XSS, prototype pollution, `postMessage`/origin, CORS, storage, WebSockets |
| AI / LLM / agent | prompt injection, memory poisoning, tool-schema/action binding, MCP identity, output handling |
| Data isolation / lifecycle | tenancy in stores/caches/search, object links, export/backup, migration, retention/deletion/restore |
| Crypto / secrets | weak randomness, hardcoded/logged secrets, KDF/HMAC/nonce, timing comparison |
| Supply chain / release | CI expression interpolation, `pull_request_target`, OIDC trust scope, signing/promotion, dependency reachability |
| Cloud / deployment | IAM, infrastructure as code, containers/Kubernetes, serverless/edge, provider events |
| Protocols / RPC | gRPC, protobuf/Cap'n Proto/Thrift, queues/brokers, webhooks, streaming |
| Resource exhaustion | unbounded allocation, super-linear parsers, quotas and operator spend |
| Memory safety / binary | buffers, use-after-free, integer overflow, FFI, JIT, loaders (native targets only) |
| Desktop / mobile / IPC | deep links, webview bridges, exported components, Unix sockets/XPC/Binder/D-Bus |
