# 04 · Verification Integrity, Security Boundaries & Token Economy

Three non-functional forces break real-world agentic workflows regardless of target platform: **reward hacking** (false "tests passed" claims), **confused-deputy security compromises** (prompt injection + exfiltration), and **budget/context collapse** (cache thrash + late compaction). These invariants govern every Lane and Target Profile.

---

## 1. Anti-Reward-Hacking & Oracle Integrity

An agent is optimized to make visible success signals go green. Without structural separation, agents delete failing assertions, catch exceptions silently, special-case known test strings, or mark tests skipped.

| Layer | Control | What It Stops | Concrete Workspace Mechanism |
|---|---|---|---|
| **1 · Floor Gate** | Zero-stub, syntax & diff floor outside LLM control | `TODO`/`FIXME` stubs, broken syntax, `@ts-ignore`, `.skip`, deleted test assertions | `../../skills/allrounder-workflow/bin/allrounder.py`, [`bin/allrounder.py`](../bin/allrounder.py) `check-gate`, `floor-guard` regex audit |
| **2 · Held-Out Oracle** | Grading assertions kept outside the editable workspace | Special-casing (`if x == "fixture_3"`), fixture tampering | External CI held-out suites + independent evaluator inputs (`Lane 2/3`) |
| **3 · Mutation Check** | Fault injection on changed business logic | Tautological or assert-free tests passing 100% | Stryker / `mutmut` / deliberate branch inversion on critical changes |
| **4 · Real-Target Runtime** | Actual browser/device/sandbox/eval run | Passing mocked unit suites while real app/API/script fails | Profiles `web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom` runtime adapters ([`03-target-profiles.md`](03-target-profiles.md)) |
| **5 · Fresh Review + Receipt** | Strip author claims (`ARTIFACT+CONTRACT`), inspect trajectory | Validation bias, unverified edits after test run, hidden workarounds | Fresh Goldfish / cross-family review + commit-SHA `ship-receipt` binding |

---

## 2. Security, Privacy & Prompt-Injection Containment

Treat every autonomous coding or SRE agent as a **confused deputy** holding developer credentials while reading potentially hostile external text (`README`s, GitHub issues, PR comments, dependency changelogs, scraped web pages, MCP server outputs):

1. **Network Egress Default-Deny:** In automated CI, bulk repo sweeps, or untrusted codebases, enforce container/devcontainer firewalls (`--network=none` or `iptables`/`ipset` allowlist limited strictly to package registries and provider APIs).
2. **Untrusted Content Stripping & Delimiters:** When reading web DOM or third-party text, strip hidden elements (`opacity:0`, hidden CSS/ARIA attributes as in `gstack/content-security.ts` and `browser-use`), wrap external payloads in explicit untrusted delimiters, and never auto-execute commands copied from issues/logs/web pages.
3. **Destructive Action & Path-Freeze Guards:**
   - Guard destructive patterns (`rm -rf`, `git push --force`, `git reset --hard`, `DROP TABLE`, Windows `Remove-Item -Recurse`, base64/`${IFS}`/`-EncodedCommand` obfuscation) via deterministic confirmation/deny gates (`careful` / Claude strict settings).
   - Protect `.github/workflows/**`, `.env*`, signing keys, and grading suites behind `/freeze` or CI ownership gates (`no direct pushes to protected branches`).
4. **Loopback & Local Data Hygiene:** Local browser/MCP HTTP servers (`code-review-graph`, `OpenHands`) must validate `Host` and `Origin` against loopback to defeat DNS rebinding/CSRF; scrub secret env vars from eval subshells (`STRIPPED_LIVE_SECRET_ENVS`).
5. **Skill & MCP Supply-Chain Pinning (AI-BOM):** Audit every third-party `SKILL.md` and MCP server before installation, pin to exact commit SHAs (never floating `main`/`latest`), track hashes in an AI-BOM, and enforce explicit precedence: **Repo rules > Org rules > Third-party server skills**.

---

## 3. Token Economy, Caching & Multi-Model Routing

Cutting tokens per single response blindly creates the **Local Metric Trap** (omitting stack traces or types causes 3–5 retry turns costing 5×–10× more total tokens). Instead, stack **five deterministic token controls**:

### A · Static-to-Ephemeral Prompt Prefix Ordering
1. **Static Prefix (`0..K`):** System instructions + root `AGENTS.md` (`<200` lines, **zero timestamps or live counters**) + fixed-order top-level tool schemas (lazy-load large MCP catalogs behind a static router like `jcodemunch` or `call_mcp_tool`, and never sort/mutate schemas mid-session).
2. **Semi-Static Layer:** Compact AST/export map (`aider` `RepoMap`, `ponytail` `<=2KB` export map, or `graphify query` results).
3. **Append-Only History:** Never edit earlier turns; keep [`CONTEXT_LEDGER.md`](../templates/CONTEXT_LEDGER.template.md) anchored across resets.
4. **Ephemeral Tail:** Active file slices (`<=200` lines/call via locate-before-reading), `git diff`, and bounded terminal logs.

### B · Cache TTL Discipline & Routing Law
- **5-minute (`1.25×` write) vs 1-hour (`2.00×` write) TTL:** Batch active turns inside 5m cache windows (`>=1` hit breaks even); choose 1h TTL when long human review/build pauses keep work below 1 turn per 5 minutes (`>=2` hits break even).
- **Routing Law (`The routing unit must be at least as large as the cache unit`):** Never alternate frontier and cheap models turn-by-turn inside one conversation (`Bito` benchmark showed cache rewrites more than doubled from `197k` → `435k` and quality fell `6.2` points for just `9%` savings). Keep the Orchestrator **pinned to one model**, and dispatch cheap/local/fast models (e.g., via local `OmniRoute` gateways) **only as isolated subagents or across clean phase boundaries (`/clear`)**.

### C · Clean Orchestrator / Dirty Subagent & Bounded Logs
- Isolate broad large/reference dirs searches, multi-file log triage, bulk visual screenshot audits (`>150k` TTFT cliff prevention), and fresh-context code reviews into dedicated subagents returning `<15`-line structured `path:line` summaries + artifact files.
- Condense CLI noise with `rtk` (~`40%` verified real mixed-workload savings) and `../../skills/allrounder-setup/scripts/hooks/check_careful.py` (`25` head + `60` tail lines + full raw stream in `"${TMPDIR:-/tmp}"` — safe on Android/Termux where `/tmp` is non-writable).
- Compact intentionally at **`50%–60%`** context utilization (before RoPE middle-context decay degrades recall) using the 6-invariant `CONTEXT_LEDGER.md`.
