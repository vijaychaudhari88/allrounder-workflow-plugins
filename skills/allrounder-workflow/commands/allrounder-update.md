---
description: "Update System: Check & delta-update installed self-contained plugins from allrounder-workflow-plugins (no repo clone), or run optional maintainer upstream watch"
---

# Allrounder Plugin Update System (`/allrounder-update`)

Self-contained plugin updates require **zero external repositories** on your system.

## 1. For Plugin Users · Check & Delta-Update (Default)
Check for changed files against [`vijaychaudhari88/allrounder-workflow-plugins`](https://github.com/vijaychaudhari88/allrounder-workflow-plugins) using SHA-256 `skills/release-manifest.json` (downloads **only** modified files and prunes removed commands):
```bash
# Preview changes without modifying disk
python3 skills/allrounder-setup/scripts/install-allrounder.py --check --target auto --prune

# Apply SHA-256 verified delta update (copy installs) or --pull (symlink checkouts)
python3 skills/allrounder-setup/scripts/install-allrounder.py --update --target auto --prune --pull
```

## 2. For Plugin Maintainers · Zero-Clone Upstream Watch (Optional)
Run only when maintaining the plugin pack itself to probe the 40 reference repos tracked in `skills/allrounder-workflow/upstream-sources.json` via `git ls-remote` / compare API (never clones repos):
```bash
python3 skills/allrounder-workflow/bin/allrounder.py check-upstream --root . --force
# After applying changes, run tests and sync hashes:
python3 skills/allrounder-workflow/bin/allrounder.py check-upstream --root . --force --sync-seen
```
Refresh the pinned snapshot of adopted sources (license-gated, never clones repos):
```bash
python3 scripts/vendor_upstream.py --dry-run
python3 scripts/vendor_upstream.py
python3 skills/allrounder-setup/scripts/install-allrounder.py --build-manifest
```

### User Narration & Next Step
- Report whether plugin files are up-to-date or how many files were updated/pruned via SHA-256 verification.
- **`Next ->`** Run `/allrounder-p1` or `/allrounder` to verify your workspace with the updated plugin pack.
