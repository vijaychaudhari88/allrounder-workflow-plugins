#!/usr/bin/env python3
"""Lightweight <=2KB SessionStart map & child-subagent skip hook.

Skips heavy bootstrap automatically when `session.parentID` is set in stdin JSON
or ALLROUNDER_PARENT_SESSION_ID is non-empty, preserving prompt-cache prefixes.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _is_child_subagent(stdin_raw: str) -> bool:
    if os.environ.get("ALLROUNDER_PARENT_SESSION_ID"):
        return True
    if not stdin_raw:
        return False
    try:
        data = json.loads(stdin_raw)
        if isinstance(data, dict):
            sess = data.get("session") or {}
            if isinstance(sess, dict) and sess.get("parentID"):
                return True
            if data.get("parent_session_id") or data.get("parentID"):
                return True
    except json.JSONDecodeError:
        pass
    return False


def build_session_map(root: Path) -> str:
    """Build a compact <=2048-byte workspace orientation banner."""
    lines = [f"[Allrounder SessionMap] root={root.name}"]
    for fname in ("AGENTS.md", "CONTEXT_LEDGER.md", "ECOSYSTEM_TOOLS.md", "SPEC.md"):
        fp = root / fname
        if fp.is_file():
            lc = len(fp.read_text(encoding="utf-8", errors="replace").splitlines())
            lines.append(f"- {fname}: present ({lc} lines)")
    eco = root / "ECOSYSTEM_TOOLS.md"
    if eco.is_file():
        for raw in eco.read_text(encoding="utf-8", errors="replace").splitlines():
            if raw.startswith(("- **Token-Saving CLI Tools:**", "- **Detected Token-Saving CLI")):
                lines.append(raw)
                break
    return "\n".join(lines)[:1950]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]).resolve() if argv else Path.cwd().resolve()
    stdin_raw = "" if sys.stdin.isatty() else sys.stdin.read().strip()
    if _is_child_subagent(stdin_raw):
        return 0
    print(build_session_map(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
