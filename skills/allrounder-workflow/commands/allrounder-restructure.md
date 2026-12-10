---
description: Restructure / Audit Mode (ICM): Audit a messy repository or vault, classify files into Sequences, Shelves, and Catalogs, and propose a dry-run migration map before moving anything.
---

# Allrounder Restructure (`/allrounder-restructure`)

Use this command when onboarding an unstructured repository, chaotic docs folder, or Obsidian/knowledge vault into a clean, agent-walkable **ICM (Interpretable Context Methodology)** layout.

## ICM Three-Primitive Layout
1. **Sequences (`01-.../`, `02-.../`):** Numbered folders or files representing sequential stages where each output feeds the next.
2. **Shelves (`specs/`, `references/`, `adrs/`):** Folders containing uniformly-shaped files (same schema/purpose).
3. **Catalogs (`INDEX.md`, `README.md`):** Compact index files mapping connections so agents navigate without full-scanning.

## Step-by-Step Restructure Protocol
1. **Audit (Read-Only):** Scan top-level and 2-level directories (respecting `.ignore` / `.agentignore`; use `rtk`, `fd`, or `graphify` if available). Do **not** move or delete files yet.
2. **Classify:** Group every file/folder into one of:
   - `Sequence` (ordered pipeline/stage artifacts)
   - `Shelf` (uniformly-shaped docs, specs, or references)
   - `Catalog` (index/entry-point files)
   - `Archive / Out-of-Scope` (stale or external artifacts)
3. **Propose Migration Map (Dry-Run):** Output a concise table of `Current Path -> Proposed ICM Path (Primitive)` and wait for user confirmation.
4. **Execute & Verify:** Move files with `git mv` (preserving history), update broken links, and run:
   ```bash
   python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --strict-ledger
   ```

### User Narration & Next Step
- **Step:** Phase 1 (ICM Repo/Vault Restructure) — summarize what this command checked/produced.
- **`Next ->`** Confirm the proposed migration map, then verify with `/allrounder-p1` or `/allrounder-p8`.
