#!/usr/bin/env python3
"""Scan installed external skills, CLI tools, and MCP servers for Allrounder init.

Detects workspace and environment capabilities across harnesses, flags any
token-saving tools/MCPs/skills for strict priority use, and routes discovered
tools into appropriate Allrounder phases (P1-P9).
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any, Callable

TOKEN_SKILL_KEYWORDS = (
    "graphify",
    "qmd",
    "token-sav",
    "token sav",
    "save token",
    "token-opt",
    "token econom",
    "token-compr",
    "jcodemunch",
    "ast",
    "index",
    "compact",
    "outline",
    "batch",
    "rtk",
    "ponytail",
)

CLI_CATALOG: dict[str, dict[str, Any]] = {
    "rtk": {
        "token_saving": True,
        "phases": ["P1", "P2", "P5", "P6", "P7", "P8", "P9"],
        "rule": "STRICT TOKEN-SAVER: Prefix or allow hook rewrite via `rtk <cmd>` for noisy git, test, lint, and directory outputs.",
    },
    "graphify": {
        "token_saving": True,
        "phases": ["P2", "P4", "P5", "P7"],
        "rule": "STRICT TOKEN-SAVER: Run `graphify query` / `graphify path` / `graphify explain` on existing code graphs before reading raw files.",
    },
    "qmd": {
        "token_saving": True,
        "phases": ["P2", "P3"],
        "rule": "STRICT TOKEN-SAVER: Use `qmd query` / `qmd get` for indexed markdown/wiki retrieval before browsing note trees.",
    },
    "rg": {
        "token_saving": True,
        "phases": ["P2", "P5", "P7"],
        "rule": "STRICT TOKEN-SAVER: Locate exact files and line numbers with `rg --files` / `rg -n` before targeted `read_file` calls.",
    },
    "fd": {
        "token_saving": True,
        "phases": ["P2"],
        "rule": "TOKEN-SAVER: Use `fd` with ignore rules instead of unfiltered recursive `find`/`ls`.",
    },
    "git": {"token_saving": False, "phases": ["P1", "P4", "P5", "P9"], "rule": "Worktree isolation, `git diff --stat`, commit receipts."},
    "python3": {"token_saving": False, "phases": ["P1", "P5", "P6", "P8"], "rule": "Run Python unit/CLI checks and Allrounder scripts."},
    "node": {"token_saving": False, "phases": ["P5", "P6"], "rule": "Syntax/runtime JS checks (`node --check`, test runners)."},
    "pnpm": {"token_saving": False, "phases": ["P1", "P5", "P6"], "rule": "Preferred Node dependency & workspace script runner."},
    "npm": {"token_saving": False, "phases": ["P5", "P6"], "rule": "Node scripts when `package-lock.json` is present."},
    "uv": {"token_saving": False, "phases": ["P1", "P5", "P6"], "rule": "Fast isolated Python env & test runner."},
    "pytest": {"token_saving": False, "phases": ["P5", "P6"], "rule": "Targeted Python TDD & regression suite runner."},
    "ruff": {"token_saving": False, "phases": ["P5", "P7"], "rule": "Fast Python lint/format pre-review check."},
    "eslint": {"token_saving": False, "phases": ["P5", "P7"], "rule": "JS/TS static lint check in Phase 5/7."},
    "tsc": {"token_saving": False, "phases": ["P5", "P6"], "rule": "TypeScript `--noEmit` type gate in Phase 6."},
    "playwright": {"token_saving": False, "phases": ["P6", "P7"], "rule": "Headless browser E2E, runtime, and layout verification."},
    "adb": {"token_saving": False, "phases": ["P6"], "rule": "Android emulator/device install & logcat runtime verification."},
    "xcodebuild": {"token_saving": False, "phases": ["P6"], "rule": "Apple/macOS/iOS build & XCTest verification."},
    "gitleaks": {"token_saving": False, "phases": ["P8"], "rule": "Pre-release secret scan in Phase 8."},
    "plannotator": {
        "token_saving": False,
        "phases": ["P3", "P7"],
        "rule": "Interactive plan & diff annotation UI (`ExitPlanMode` hook / inline annotations) in Phase 3 & 7.",
    },
    "cargo": {"token_saving": False, "phases": ["P5", "P6"], "rule": "Rust test, clippy, and build verification."},
    "go": {"token_saving": False, "phases": ["P5", "P6"], "rule": "Go test and vet verification."},
}

MCP_CATALOG: dict[str, dict[str, Any]] = {
    "agy-fast_fast": {
        "token_saving": True,
        "phases": ["P1", "P2", "P5", "P6", "P7"],
        "rule": "STRICT TOKEN-SAVER: Batch `batch_search`, `quick_outline`, `read_slices`, `apply_edits`, and `run_checks` instead of serial single calls.",
    },
    "fast": {
        "token_saving": True,
        "phases": ["P1", "P2", "P5", "P6", "P7"],
        "rule": "STRICT TOKEN-SAVER: Batch searches, outlines, multi-file edits, and parallel checks via fast MCP.",
    },
    "jcodemunch": {
        "token_saving": True,
        "phases": ["P2", "P4", "P5", "P7"],
        "rule": "STRICT TOKEN-SAVER: Navigate AST symbols/outlines via `jcodemunch` before opening whole source files.",
    },
    "qmd": {
        "token_saving": True,
        "phases": ["P2", "P3"],
        "rule": "STRICT TOKEN-SAVER: Query indexed markdown notes (`qmd query`/`multi_get`) before browsing raw docs.",
    },
    "browser_mcp": {"token_saving": False, "phases": ["P2", "P3", "P6"], "rule": "Inspect live UI/DOM, console logs, and web docs in Phase 2/6."},
    "terminal_mcp": {"token_saving": False, "phases": ["P5", "P6"], "rule": "Interactive build/dev-server verification when non-interactive shells aren't enough."},
    "playwright": {"token_saving": False, "phases": ["P6", "P7"], "rule": "Automated browser UI/e2e/a11y verification."},
    "context7": {"token_saving": False, "phases": ["P2", "P3", "P5"], "rule": "Fetch targeted library docs instead of guessing outdated APIs."},
    "github": {"token_saving": False, "phases": ["P2", "P7", "P9"], "rule": "Inspect PR/issue/compare context without local clones."},
    "filesystem": {"token_saving": False, "phases": ["P2", "P5"], "rule": "Scoped file access within allowed workspace boundaries."},
    "extension_android-dev": {"token_saving": False, "phases": ["P2", "P5", "P6"], "rule": "Use installed Android dev skills/references during Android tasks."},
    "extension_browser_skill": {"token_saving": False, "phases": ["P2", "P6"], "rule": "Use browser automation skill playbooks for web verification."},
}


def _parse_skill_frontmatter(skill_md: Path) -> tuple[str, str]:
    """Read YAML frontmatter name and description from top of SKILL.md."""
    try:
        lines = skill_md.read_text(encoding="utf-8", errors="replace").splitlines()[:40]
    except OSError:
        return skill_md.parent.name, ""
    if not lines or lines[0].strip() != "---":
        return skill_md.parent.name, ""
    name = skill_md.parent.name
    desc = ""
    collecting_desc = False
    desc_parts: list[str] = []
    for line in lines[1:]:
        stripped = line.strip()
        if stripped == "---":
            break
        if collecting_desc:
            if line.startswith((" ", "\t")) and stripped:
                desc_parts.append(stripped)
                continue
            collecting_desc = False
            desc = " ".join(desc_parts)
        if stripped.startswith("name:"):
            name = stripped.split(":", 1)[1].strip().strip("\"'")
        elif stripped.startswith("description:"):
            val = stripped.split(":", 1)[1].strip()
            if val in {">", ">-", "|", "|-", ""}:
                collecting_desc = True
                desc_parts = []
            else:
                desc = val.strip("\"'")
    if collecting_desc and desc_parts and not desc:
        desc = " ".join(desc_parts)
    return name, desc


def _keyword_hit(blob: str, keyword: str) -> bool:
    """Match a keyword only at a word start so e.g. 'ast' does not hit 'fast'."""
    return re.search(rf"(?<![a-z0-9]){re.escape(keyword)}", blob) is not None


def _classify_skill(name: str, description: str) -> dict[str, Any]:
    """Classify an external skill into Allrounder phases and token-saving role."""
    blob = f"{name} {description}".lower()
    is_research_only = "deep web research" in blob or "last30days" in name.lower()
    is_token = (not is_research_only) and any(_keyword_hit(blob, kw) for kw in TOKEN_SKILL_KEYWORDS)
    phases: list[str] = []
    if is_token:
        phases.extend(["P1", "P2", "P5"])
    if any(kw in blob for kw in ("research", "search", "wiki", "brain", "doc", "spec", "grill", "plan")):
        for p in ("P2", "P3", "P4"):
            if p not in phases:
                phases.append(p)
    if any(kw in blob for kw in ("ui", "design", "frontend", "a11y", "perf", "browser", "unslop", "android", "test")):
        for p in ("P6", "P7"):
            if p not in phases:
                phases.append(p)
    if any(kw in blob for kw in ("security", "audit", "debt", "review")):
        for p in ("P7", "P8"):
            if p not in phases:
                phases.append(p)
    if not phases:
        phases = ["P2", "P5", "P7"]

    if is_token:
        rule = f"STRICT TOKEN-SAVER: Invoke `{name}` before raw multi-file reads or verbose steps in {', '.join(phases)}."
    else:
        rule = f"IMPROVISE: Pair `{name}` with {', '.join(phases)} whenever the task matches its domain."
    return {"token_saving": is_token, "phases": phases, "rule": rule}


def scan_installed_skills(
    project_dir: Path,
    *,
    home: Path | None = None,
    extra_skill_dirs: list[Path] | None = None,
) -> list[dict[str, Any]]:
    """Discover non-Allrounder skills installed in project or user harness directories."""
    user_home = home or Path.home()
    proj_dirs = [
        project_dir / ".agent" / "skills",
        project_dir / ".agents" / "skills",
        project_dir / ".claude" / "skills",
        project_dir / ".codex" / "skills",
        project_dir / ".cursor" / "skills",
        project_dir / ".deepseek" / "skills",
        project_dir / ".gemini" / "skills",
        project_dir / ".opencode" / "skills",
        project_dir / ".windsurf" / "skills",
        project_dir / "skills",
    ]
    user_dirs = [
        user_home / ".gemini" / "antigravity" / "skills",
        user_home / ".gemini" / "config" / "skills",
        user_home / ".gemini" / "skills",
        user_home / ".claude" / "skills",
        user_home / ".codex" / "skills",
        user_home / ".cursor" / "skills",
        user_home / ".config" / "opencode" / "skills",
        user_home / ".codeium" / "windsurf" / "skills",
    ]

    found: dict[str, dict[str, Any]] = {}
    search_list: list[tuple[str, Path]] = [("project", d) for d in proj_dirs]
    search_list.extend(("user", d) for d in user_dirs)
    if extra_skill_dirs:
        search_list.extend(("custom", d) for d in extra_skill_dirs)

    for scope, base_dir in search_list:
        if not base_dir.is_dir():
            continue
        for entry in sorted(base_dir.iterdir()):
            if not entry.is_dir():
                continue
            if entry.name.startswith("allrounder-") or entry.name == "token-economy":
                continue
            skill_md = entry / "SKILL.md"
            if not skill_md.is_file():
                continue
            name, desc = _parse_skill_frontmatter(skill_md)
            if name in found:
                continue
            meta = _classify_skill(name, desc)
            found[name] = {
                "name": name,
                "scope": scope,
                "path": str(entry),
                "description": desc[:140],
                **meta,
            }
    return sorted(found.values(), key=lambda x: (not x["token_saving"], x["name"].lower()))


def scan_cli_tools(
    *,
    project_dir: Path | None = None,
    home: Path | None = None,
    which_fn: Callable[[str], str | None] = shutil.which,
) -> list[dict[str, Any]]:
    """Detect installed CLI binaries and classify token-saving vs runtime tools."""
    user_home = home or Path.home()
    detected: list[dict[str, Any]] = []
    for name, info in CLI_CATALOG.items():
        path = which_fn(name)
        if not path:
            continue
        extra_note = ""
        if name == "graphify" and project_dir is not None:
            if (project_dir / "graphify-out" / "graph.json").is_file():
                extra_note = " (project graphify-out/graph.json ready)"
            elif (user_home / "graphify-out" / "graph.json").is_file():
                extra_note = " (global ~/graphify-out/graph.json ready)"
        detected.append(
            {
                "name": name,
                "path": path,
                "token_saving": info["token_saving"],
                "phases": info["phases"],
                "rule": info["rule"] + extra_note,
            }
        )
    return sorted(detected, key=lambda x: (not x["token_saving"], x["name"]))


def _extract_mcp_names_from_json(cfg_path: Path) -> list[str] | None:
    """Read MCP server keys from a config JSON safely; None when absent or unparsable."""
    if not cfg_path.is_file():
        return None
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    names: list[str] = []
    for key in ("mcpServers", "mcp"):
        block = data.get(key)
        if isinstance(block, dict):
            nested = block.get("servers")
            if isinstance(nested, dict):
                block = nested
            names.extend(str(k) for k in block.keys())
    return names


def scan_mcp_servers(project_dir: Path, *, home: Path | None = None) -> list[dict[str, Any]]:
    """Detect configured MCP servers across project and harness configs safely."""
    user_home = home or Path.home()
    json_sources = [
        ("project", project_dir / ".mcp.json"),
        ("project", project_dir / ".cursor" / "mcp.json"),
        ("project", project_dir / ".vscode" / "mcp.json"),
        ("project", project_dir / ".claude" / "settings.json"),
        ("project", project_dir / ".claude" / "settings.local.json"),
        ("user", user_home / ".claude.json"),
        ("user", user_home / ".gemini" / "config" / "mcp_config.json"),
        ("user", user_home / ".gemini" / "antigravity" / "mcp_config.json"),
        ("user", user_home / ".gemini" / "antigravity-cli" / "mcp_config.json"),
        ("user", user_home / ".config" / "opencode" / "opencode.json"),
    ]
    mcp_dirs = [
        ("user", user_home / ".gemini" / "antigravity-cli" / "mcp"),
        ("user", user_home / ".gemini" / "antigravity" / "mcp"),
    ]

    found: dict[str, dict[str, Any]] = {}
    discovered: list[tuple[str, str]] = []
    for scope, cfg in json_sources:
        for srv in _extract_mcp_names_from_json(cfg) or []:
            discovered.append((scope, srv))
    for scope, d in mcp_dirs:
        if not d.is_dir():
            continue
        configured = _extract_mcp_names_from_json(d.parent / "mcp_config.json")
        for child in sorted(d.iterdir()):
            # Fall back to the schema directory only when the config is absent/unparsable;
            # a valid config listing no servers means nothing is configured.
            if child.is_dir() and (configured is None or child.name in configured):
                discovered.append((scope, child.name))

    for scope, srv in discovered:
        if srv in found:
            continue
        low = srv.lower()
        matched_info = MCP_CATALOG.get(srv)
        if matched_info is None:
            for key, info in MCP_CATALOG.items():
                if key in low:
                    matched_info = info
                    break
        if matched_info is None:
            is_tok = any(kw in low for kw in ("fast", "munch", "qmd", "graph", "token", "compress", "index"))
            matched_info = {
                "token_saving": is_tok,
                "phases": ["P2", "P5", "P6"] if not is_tok else ["P1", "P2", "P5"],
                "rule": (
                    f"STRICT TOKEN-SAVER: Prefer `{srv}` MCP tools over verbose shell/file dumps."
                    if is_tok
                    else f"IMPROVISE: Leverage `{srv}` MCP tools when tasks overlap its domain."
                ),
            }
        found[srv] = {
            "name": srv,
            "scope": scope,
            "token_saving": matched_info["token_saving"],
            "phases": matched_info["phases"],
            "rule": matched_info["rule"],
        }
    return sorted(found.values(), key=lambda x: (not x["token_saving"], x["name"].lower()))


def scan_workspace_ecosystem(
    project_dir: Path,
    *,
    home: Path | None = None,
    extra_skill_dirs: list[Path] | None = None,
    which_fn: Callable[[str], str | None] = shutil.which,
) -> dict[str, Any]:
    """Scan external skills, CLI tools, and MCP servers and compute strict token-savers."""
    dest = project_dir.resolve()
    skills = scan_installed_skills(dest, home=home, extra_skill_dirs=extra_skill_dirs)
    clis = scan_cli_tools(project_dir=dest, home=home, which_fn=which_fn)
    mcps = scan_mcp_servers(dest, home=home)

    strict_token_savers = {
        "cli": [c["name"] for c in clis if c["token_saving"]],
        "mcp": [m["name"] for m in mcps if m["token_saving"]],
        "skills": [s["name"] for s in skills if s["token_saving"]],
    }
    return {
        "skills": skills,
        "cli_tools": clis,
        "mcp_servers": mcps,
        "strict_token_savers": strict_token_savers,
    }


def render_ecosystem_doc(scan: dict[str, Any]) -> str:
    """Render ECOSYSTEM_TOOLS.md with strict token-saving rules and phase routing."""
    ts = scan["strict_token_savers"]
    lines = [
        "# Workspace Ecosystem & Strict Token-Saving Tools",
        "",
        "Generated automatically by `init-project.py`. Agents MUST check this map in **Phase 1/2** and strictly prefer detected token-saving tools over brute-force reads or noisy shell commands.",
        "",
        "## 1. Strict Token-Saving Mandate",
        f"- **Token-Saving CLI Tools:** {', '.join(f'`{x}`' for x in ts['cli']) or 'none detected'}",
        f"- **Token-Saving MCP Servers:** {', '.join(f'`{x}`' for x in ts['mcp']) or 'none detected'}",
        f"- **Token-Saving External Skills:** {', '.join(f'`{x}`' for x in ts['skills']) or 'none detected'}",
        "",
    ]

    all_items = (
        [("CLI", c) for c in scan["cli_tools"]]
        + [("MCP", m) for m in scan["mcp_servers"]]
        + [("Skill", s) for s in scan["skills"]]
    )
    strict_rows = [(kind, item) for kind, item in all_items if item["token_saving"]]
    if strict_rows:
        lines.extend(["| Kind | Tool / Skill | Active Phases | Mandatory Rule |", "|---|---|---|---|"])
        for kind, item in strict_rows:
            lines.append(f"| {kind} | `{item['name']}` | {', '.join(item['phases'])} | {item['rule']} |")
        lines.append("")

    lines.extend(["## 2. Phase-by-Phase Improvisation Routing (`P1–P9`)", ""])
    phase_buckets: dict[str, list[str]] = {f"P{i}": [] for i in range(1, 10)}
    for kind, item in all_items:
        tag = f"`{item['name']}` ({kind}{', TOKEN-SAVER' if item['token_saving'] else ''})"
        for ph in item["phases"]:
            if ph in phase_buckets and tag not in phase_buckets[ph]:
                phase_buckets[ph].append(tag)
    for ph, tags in phase_buckets.items():
        if tags:
            lines.append(f"- **{ph}:** {', '.join(tags)}")
    lines.append("")

    lines.extend(["## 3. Full Detected Inventory", ""])
    if scan["skills"]:
        lines.append("### External Skills")
        for s in scan["skills"]:
            lines.append(f"- `{s['name']}` ({s['scope']}) — {s['description'] or s['rule']}")
        lines.append("")
    if scan["cli_tools"]:
        lines.append("### CLI Tools")
        for c in scan["cli_tools"]:
            lines.append(f"- `{c['name']}` — {c['rule']}")
        lines.append("")
    if scan["mcp_servers"]:
        lines.append("### MCP Servers")
        for m in scan["mcp_servers"]:
            lines.append(f"- `{m['name']}` ({m['scope']}) — {m['rule']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
