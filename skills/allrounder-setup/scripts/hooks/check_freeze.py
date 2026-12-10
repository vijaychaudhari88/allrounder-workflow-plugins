#!/usr/bin/env python3
"""PreToolUse / CLI write-lock guard (check-freeze).

Blocks Edit/Write tool calls when `.allrounder-freeze` exists in the project root
so Phase 7 fresh-context reviews inspect diffs cleanly without concurrent edits.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def check_freeze(root: Path) -> dict[str, object]:
    """Return {'frozen': bool, 'lockfile': str} for a workspace root."""
    lockfile = root.resolve() / ".allrounder-freeze"
    return {"frozen": lockfile.exists(), "lockfile": str(lockfile)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage or check the Allrounder Phase 7 edit freeze lock.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--enable", action="store_true", help="Create .allrounder-freeze lockfile")
    parser.add_argument("--disable", action="store_true", help="Remove .allrounder-freeze lockfile")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    lock = args.root.resolve() / ".allrounder-freeze"
    if args.enable:
        lock.write_text("Frozen for Phase 7 review\n", encoding="utf-8")
    elif args.disable and lock.exists():
        lock.unlink()

    res = check_freeze(args.root)
    if args.json:
        print(json.dumps(res, indent=2))
    elif res["frozen"] and not args.enable:
        print(f"BLOCKED (check-freeze): active write lock at {res['lockfile']}", file=sys.stderr)
    return 2 if (res["frozen"] and not args.enable) else 0


if __name__ == "__main__":
    sys.exit(main())
