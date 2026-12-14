# AI Agent Guide · Allrounder Workflow

Short operating guide for a fresh-context agent using this pack. The normative contract is [`SKILL.md`](./SKILL.md); read it when the guide and the contract disagree.

## Entry points

1. `SKILL.md` — workflow contract (lanes, profiles, phases, artifact schema, ledger ownership, non-interactive rules).
2. `allrounder-p1-substrate` … `allrounder-p9-release` (sibling skills) — one checklist per phase.
3. `commands/*.md` / `commands/*.toml` — slash-command helpers; `commands/README.md` is the catalog.
4. `bin/allrounder.py` — the CLI: `classify`, `doctor`, `scaffold`, `check-gate`, `prove-run`, `prove-oracle`, `verify-ledger`, `check-upstream`.

## Start of any task

1. Read `CONTEXT_LEDGER.md` first (workspace map, invariants, open tasks).
2. Read `AGENTS.md` if present (static project rules, < 200 lines).
3. Run `classify` to get the lane and target profile before planning.
4. If `ECOSYSTEM_TOOLS.md` exists, prefer the token-saving tools it lists; otherwise use `rg --files` and targeted reads.

## Operating rules

- **One lane, one depth:** Lane 0 = smallest diff; Lane 2+ = spec first (`SPEC.md`), then architecture, then code.
- **Artifacts:** write `workflow-run/P<N>-<slug>.md` per `templates/PHASE-ARTIFACT.template.md`. Auxiliary files (`P<N>-capabilities.md`, `P<N>-state.json`, `P4-tickets.json`, `briefs/`) are outside the artifact schema.
- **Ledger ownership:** only the orchestrator edits `CONTEXT_LEDGER.md`; phase agents emit a `Ledger delta` block in their artifact.
- **Non-interactive:** if you must stop for input, emit the `DECISIONS NEEDED` block, write `workflow-run/P<N>-state.json`, and exit 3.
- **Verification:** never claim done without a direct check. Use `prove-run --root . --lane <N> -- <cmd>` so the receipt is hash-bound; `check-gate` rejects stale receipts.
- **Security:** no secrets in code/docs/logs; no weakened assertions; no network egress unless the task requires it.
- **Token economy:** locate before reading, read ≤ 200 lines per call, keep `AGENTS.md` static, prefer bounded CLI output.

## Do not

- Do not copy the whole pack into a project or hand-edit an installed plugin tree.
- Do not treat `workflow-run/` as source (gitignored, local-only).
- Do not skip the spec on Lane 2, or delete/weaken a failing test to go green.
- Do not execute target code unless the environment allows it safely; if a browser or tool is unavailable, record the gap as an accepted risk instead of pretending it ran.
