# Allrounder Workflow Pack

The master 9-phase workflow router for the Allrounder plugin: one skill that routes any coding task across **Lanes 0–3** and **Target Profiles**, with a bundled CLI, slash commands, templates, references, and an eval suite.

- **Agent contract:** [`SKILL.md`](./SKILL.md) (normative; read it before acting)
- **Agent operating guide:** [`AGENT-GUIDE.md`](./AGENT-GUIDE.md) (short version for fresh-context agents)
- **Command catalog:** [`commands/README.md`](./commands/README.md)
- **Provenance:** [`upstream-sources.json`](./upstream-sources.json) (mirrored in `workflows/allrounder/`)

## What is in this pack

| Path | Contents |
|---|---|
| `SKILL.md` | Workflow contract: lanes, profiles, phases, artifact schema, ledger and non-interactive rules |
| `AGENT-GUIDE.md` | Entry points, operating rules, and do/don't list for AI agents |
| `bin/` | `allrounder.py` (classify, doctor, scaffold, check-gate, prove-run, prove-oracle, verify-ledger, check-upstream) and `upstream_watch.py` |
| `commands/` | 58 `.md`/`.toml` slash commands (`allrounder-p1` … `allrounder-p9`, helpers, EGM and review commands) |
| `templates/` | `AGENTS`, `CONTEXT_LEDGER`, `SPEC`, `SPEC-DELTA`, `PHASE-ARTIFACT`, `SUBAGENT_BRIEF` templates |
| `references/` | Target profiles, verification gate, source provenance, and workflow guides |
| `scripts/` | `md_section.py` heading reader |
| `evals/` | `run_evals.py` offline eval suite |

## Quick start

```bash
# from a workspace with the pack installed
python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .
python3 skills/allrounder-workflow/bin/allrounder.py classify --task "Add rate limiting" --targets web
python3 skills/allrounder-workflow/bin/allrounder.py scaffold --dest . --target web --lane 2
python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --lane 2 --strict-ledger
```

Then follow the phase skills `allrounder-p1-substrate` through `allrounder-p9-release`, or invoke `/allrounder` for the full workflow.

## Lanes

- **Lane 0** · direct fix/script (≤100 lines, <3 files)
- **Lane 1** · standard feature
- **Lane 2** · multi-component or high-risk, spec-anchored (P3/P4 required)
- **Lane 3** · AI/RAG/agent/eval pipeline (pinned eval baseline)

## Distribution

This pack is installed by `skills/allrounder-setup/scripts/install-allrounder.py` into a harness skills directory (`.opencode/skills`, `.claude/skills`, …) and published through `allrounder-workflow-plugins`. Edit the source, then re-export; never hand-edit the published plugin tree.
