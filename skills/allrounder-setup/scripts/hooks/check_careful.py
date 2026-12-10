#!/usr/bin/env python3
"""PreToolUse / CLI destructive-command guard (check-careful).

Reads `--cmd "..."` or Claude/Gemini/OpenCode hook JSON on stdin
(`{"tool_input": {"command": "..."}}`) and blocks destructive patterns
with exit code 2 before execution.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sys

DANGEROUS_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\bgit\s+reset\s+--hard\b", "Uncommitted changes lost via git reset --hard"),
    (r"(?i)\b(?:drop\s+(?:table|database|schema)|truncate\s+table)\b", "Destructive SQL DDL operation"),
    (r"\bmkfs(?:\.[a-z0-9]+)?\b|\bdd\s+if=/dev/", "Low-level disk format or raw block write"),
    (r"\bchmod\s+-R\s+777\s+/", "World-writable recursive permissions on system root"),
)

_SHELLS = {"sh", "bash", "zsh", "dash", "ksh"}
_SEGMENT_BREAKS = {";", "&&", "||", "|", "&", "(", ")"}
_HOME_TARGETS = {"/", "*", "~", "$HOME", "${HOME}"}


def _rm_target_is_dangerous(target: str) -> bool:
    """True for deletion targets that are root, home, or a glob over either."""
    cleaned = os.path.normpath(target.strip("\"'") or "/").rstrip("/") or "/"
    if cleaned in _HOME_TARGETS:
        return True
    return cleaned.startswith(("/*", "~/*", "$HOME/*", "${HOME}/*"))


def _rm_is_dangerous(args: list[str]) -> bool:
    recursive = forced = False
    targets: list[str] = []
    end_of_flags = False
    for tok in args:
        if end_of_flags:
            targets.append(tok)
        elif tok == "--":
            end_of_flags = True
        elif tok.startswith("--"):
            recursive = recursive or tok == "--recursive"
            forced = forced or tok == "--force"
        elif tok.startswith("-") and tok != "-":
            recursive = recursive or "r" in tok or "R" in tok
            forced = forced or "f" in tok
        else:
            targets.append(tok)
    return recursive and forced and any(_rm_target_is_dangerous(t) for t in targets)


def _git_clean_is_dangerous(args: list[str]) -> bool:
    forced = dirs = ignored = False
    for tok in args:
        if tok.startswith("--"):
            forced = forced or tok == "--force"
            dirs = dirs or tok == "--directories"
            ignored = ignored or tok == "--ignored"
        elif tok.startswith("-") and tok != "-":
            forced = forced or "f" in tok
            dirs = dirs or "d" in tok
            ignored = ignored or "x" in tok
    return forced and (dirs or ignored)


def _git_push_is_dangerous(args: list[str]) -> bool:
    for tok in args:
        if tok.startswith("+"):
            return True
        if tok in ("--force", "-f"):
            return True
        if tok.startswith("-") and not tok.startswith("--") and "f" in tok[1:]:
            return True
    return False


def _tokenize(cmd: str) -> list[str]:
    try:
        return shlex.split(cmd)
    except ValueError:
        return cmd.split()


def _shell_inner_command(args: list[str]) -> str | None:
    """Return the command string following a -c flag, including clusters like -lc."""
    for idx, tok in enumerate(args):
        if tok == "--":
            return None
        if tok.startswith("-") and not tok.startswith("--") and "c" in tok[1:]:
            return args[idx + 1] if idx + 1 < len(args) else None
    return None


def _segment_args(tokens: list[str], start: int) -> list[str]:
    args: list[str] = []
    for tok in tokens[start:]:
        if tok in _SEGMENT_BREAKS:
            break
        args.append(tok)
    return args


def _token_matches(tokens: list[str]) -> list[str]:
    matches: list[str] = []
    for idx, tok in enumerate(tokens):
        name = tok.rsplit("/", 1)[-1]
        args = _segment_args(tokens, idx + 1)
        if name == "rm" and _rm_is_dangerous(args):
            matches.append("Recursive forced deletion targeting root, home, or wildcard")
        elif name == "git" and args:
            sub, rest = args[0], args[1:]
            if sub == "clean" and _git_clean_is_dangerous(rest):
                matches.append("Forced deletion of untracked directories")
            elif sub == "push" and _git_push_is_dangerous(rest):
                matches.append("Force push overwrites remote git history")
        elif name in _SHELLS:
            inner_cmd = _shell_inner_command(args)
            if inner_cmd is not None:
                matches.extend(_token_matches(_tokenize(inner_cmd)))
    return matches


def inspect_command(cmd: str) -> dict[str, object]:
    """Return {'allowed': bool, 'matches': [...]} for a shell command string."""
    matches = [reason for pattern, reason in DANGEROUS_PATTERNS if re.search(pattern, cmd)]
    for reason in _token_matches(_tokenize(cmd)):
        if reason not in matches:
            matches.append(reason)
    return {"allowed": len(matches) == 0, "command": cmd, "matches": matches}


def _extract_stdin_command() -> str:
    if sys.stdin.isatty():
        return ""
    raw = sys.stdin.read().strip()
    if not raw:
        return ""
    try:
        payload = json.loads(raw)
        if isinstance(payload, dict):
            ti = payload.get("tool_input") or payload.get("input") or {}
            if isinstance(ti, dict) and isinstance(ti.get("command"), str):
                return ti["command"]
            if isinstance(payload.get("command"), str):
                return payload["command"]
    except json.JSONDecodeError:
        return raw
    return ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Allrounder destructive-command pre-flight check")
    parser.add_argument("--cmd", help="Shell command string to inspect")
    parser.add_argument("--json", action="store_true", help="Emit JSON verdict")
    args = parser.parse_args(argv)

    cmd = args.cmd if args.cmd is not None else _extract_stdin_command()
    res = inspect_command(cmd)
    if args.json:
        print(json.dumps(res, indent=2))
    elif not res["allowed"]:
        print(f"BLOCKED (check-careful): {'; '.join(res['matches'])}", file=sys.stderr)
    return 0 if res["allowed"] else 2


if __name__ == "__main__":
    sys.exit(main())
