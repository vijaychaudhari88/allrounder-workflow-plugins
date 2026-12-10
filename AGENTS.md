# Allrounder Workflow Plugins

Plugin-only distribution of the modular Allrounder AI Agentic Coding Workflow skills and cross-harness manifests.

## Verification Commands
- Pack gate: `python3 workflows/allrounder/bin/allrounder.py check-gate --root .`
- Unit tests: `python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py' -v`
- Skill evals: `python3 skills/allrounder-workflow/evals/run_evals.py`
- Rebuild manifest after editing `skills/`: `python3 skills/allrounder-setup/scripts/install-allrounder.py --build-manifest`
