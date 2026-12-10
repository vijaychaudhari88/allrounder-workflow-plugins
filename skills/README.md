# Allrounder Modular Skill Pack

This directory packages the **Allrounder AI Coding Workflow** as a **modular skill pack** (inspired by `pstack`, `superpowers`, `mattpocock/skills`, `elephant-goldfish-model`, and `addyosmani/agent-skills`) rather than one monolithic prompt.

## Directory Structure

- **Setup & Installer:** [`allrounder-setup/`](./allrounder-setup/SKILL.md) (includes `scripts/install-allrounder.py` + `/allrounder-setup`)
- **Orchestrator Entry Point:** [`allrounder-workflow/`](./allrounder-workflow/SKILL.md) (routes tasks across Lanes `0–3` and Profiles `A–H`, plus portable [`commands/`](./allrounder-workflow/commands/README.md))
- **9 Modular Phase Skills:**
  1. [`allrounder-p1-substrate/`](./allrounder-p1-substrate/SKILL.md) — Workspace health check, static `AGENTS.md`, ignore boundaries, non-interactive env
  2. [`allrounder-p2-triage/`](./allrounder-p2-triage/SKILL.md) — Lane `0–3` sizing, Profile `A–H` selection, `.out-of-scope/`, map/AST reuse search, `blast-radius`
  3. [`allrounder-p3-spec/`](./allrounder-p3-spec/SKILL.md) — `interview-me`, `grill-with-docs`, `to-questionnaire`, `to-spec`, `>=20`-case AI eval lock
  4. [`allrounder-p4-architect/`](./allrounder-p4-architect/SKILL.md) — `architect` (2 shapes), `arena`, `domain-modeling`, `to-tickets`, `using-git-worktrees`, `/clear`
  5. [`allrounder-p5-execute/`](./allrounder-p5-execute/SKILL.md) — `tdd`, `systematic-debugging`, `diagnosing-bugs`, `figure-it-out`, Two-Strike Reset, `ContinueGate`
  6. [`allrounder-p6-verify/`](./allrounder-p6-verify/SKILL.md) — Profile `A–H` runtime oracles, `a11y`, `webperf`, `Verification Iron Law`, `floor-guard`
  7. [`allrounder-p7-review/`](./allrounder-p7-review/SKILL.md) — Clean `Goldfish` (`omitClaudeMd`) review, `Spec` vs `Standards` unmerged, `interrogate`, `unslop`, `<=5`-round loop
  8. [`allrounder-p8-security/`](./allrounder-p8-security/SKILL.md) — `check-gate`, `staged-secret-scan`, `check-careful`, `skill_scanner`, egress/supply-chain guards
  9. [`allrounder-p9-release/`](./allrounder-p9-release/SKILL.md) — `HEAD`-bound `ship-receipt`, `show-me-your-work`, `finishing-a-development-branch`, `handoff`, `retro`, `ponytail-debt`
- **Token Economy Add-On:** [`token-economy/`](./token-economy/SKILL.md)

## Quick Setup
```bash
python3 skills/allrounder-setup/scripts/install-allrounder.py --target antigravity --dry-run
python3 skills/allrounder-setup/scripts/install-allrounder.py --target all
```
Or invoke `/allrounder-setup` in your agent harness.
