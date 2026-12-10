# Spec-Driven Development Gates & Templates (`P3` Reference)

Progressive-disclosure reference for **Phase 3 (`allrounder-p3-spec`)**, distilled from `addyosmani/agent-skills/skills/spec-driven-development/SKILL.md`. Load when writing multi-module specs, delta specs, or running strict V1/V2 scoping.

---

## 1. Phase 0: Capability Map (Multi-Capability Requests Only)

Activate **only** when a single request bundles multiple independently testable capabilities (different consumers/data, distinct acceptance clusters). Skip for single-capability features.

1. Choose **kebab-case `Module id`s** once and keep them stable across specs, plans, and commands.
2. Ensure an **acyclic dependency graph** (if two modules depend on each other, merge them into one).
3. Put interface contracts in the provider module's spec.
4. Save the approved 10-line map as `spec/capability-map.md`, then run `P3 -> P4 -> P5 -> P6` per module in dependency order (`spec/SPEC-<module-id>.md`).

```markdown
# Capability Map: <Initiative Name>

| Module id | Responsibility | Depends on |
|---|---|---|
| identity | Accounts, sessions, SSO | — |
| billing | Plans, invoices, payments | identity |
| reporting | Usage dashboards | billing |

Build order: identity -> billing -> reporting
```

---

## 2. Explicit Assumptions & Vague-Goal Reframing

Before drafting acceptance criteria, surface implicit assumptions explicitly:

```text
ASSUMPTIONS I'M MAKING:
1. <Platform / storage / auth assumption>
2. <Compatibility / scope assumption>
-> Correct me now or I'll proceed with these.
```

Reframe subjective phrases ("make it faster", "clean UX") into falsifiable targets (`LCP < 2.5s`, `API p95 < 200ms`, `0 console errors`) before locking `SPEC.md`.

---

## 3. V1 / V2 Scoping, Same-Turn Hard Stop & Delta Specs

- **Version Label & Deferral:** Label specs `# Spec · <Name> — V[N]`. Park any out-of-scope or mid-build ideas in **`Non-Goals / Deferred (V2)`**—never expand V1 mid-implementation.
- **Same-Turn Hard Stop (`<HARD-GATE>`):** Once `SPEC.md` or `SPEC-<change>.md` is saved:
  1. Summarize it and list Open Questions.
  2. Ask the user to approve (or annotate via `/allrounder-plan-review`).
  3. **End your turn immediately.** Never start Phase 4 planning or code edits in the same turn.
- **Follow-Up Changes (`SPEC-DELTA.template.md`):** Never hand-edit a shipped spec during build. Use `SPEC-<change>.md` (`Status: proposed -> approved -> implemented`) and fold the shipped behavior back into the root `SPEC.md` in `P9`.

---

## 4. Red Flags & Anti-Rationalizations

| Anti-Pattern / Rationalization | Required Correction |
|---|---|
| Starting code or Phase 4 planning in the same turn as writing `SPEC.md` | Hard-stop after saving `SPEC.md`; wait for human approval in the next turn. |
| "I'll write the spec after I code it" | Code without a spec is guessing; simple tasks still need a 5-line `SPEC.md` / AC list. |
| Folding a great mid-build idea directly into V1 | Park it under `Deferred (V2)` and finish V1 cleanly. |
| Editing a shipped spec directly for a new change | Create `SPEC-<change>.md` (`SPEC-DELTA.template.md`) and reconcile on release (`P9`). |
| "I'll split modules later during planning" | Split independent capabilities in Phase 0 `spec/capability-map.md` *before* writing monolithic specs. |
