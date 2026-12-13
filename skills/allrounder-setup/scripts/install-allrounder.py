#!/usr/bin/env python3
"""Cross-harness setup & installer for the Allrounder Modular Skill Pack."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from pathlib import Path, PurePosixPath
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = SKILL_ROOT.parent
COMMANDS_DIR = SKILL_ROOT / "allrounder-workflow" / "commands"
DEFAULT_MANIFEST_URL = (
    "https://raw.githubusercontent.com/vijaychaudhari88/allrounder-workflow-plugins/main/skills/release-manifest.json"
)
# Pack-relative skill references (`skills/allrounder-*`, `skills/token-economy`) that are not
# already part of another path such as `~/.gemini/skills/...` or `.opencode/skills/...`.
_PACK_SKILL_REF = re.compile(rb"(?<![\w.~/-])skills/(?=(?:allrounder-[\w-]+|token-economy)/)")


def discover_skills() -> list[Path]:
    """Return all modular skill directories under skills/ containing SKILL.md."""
    skills = []
    for entry in sorted(SKILL_ROOT.iterdir()):
        if entry.is_dir() and (entry / "SKILL.md").is_file():
            if entry.name.startswith("allrounder-") or entry.name == "token-economy":
                skills.append(entry)
    return skills


def discover_commands(ext: str) -> list[Path]:
    """Return slash command files matching .md or .toml (excluding README.md)."""
    if not COMMANDS_DIR.is_dir():
        return []
    return [
        p
        for p in sorted(COMMANDS_DIR.glob(f"*{ext}"))
        if p.is_file() and p.name != "README.md"
    ]


def target_paths(target: str, scope: str, project_dir: Path) -> tuple[Path, Path, str]:
    """Return (skills_dest, commands_dest, command_ext) for a harness target."""
    home = Path.home()
    if scope == "project":
        mapping = {
            "antigravity": (project_dir / ".agent" / "skills", project_dir / ".agent" / "workflows", ".md"),
            "claude": (project_dir / ".claude" / "skills", project_dir / ".claude" / "commands", ".md"),
            "codex": (project_dir / ".codex" / "skills", project_dir / ".codex" / "prompts", ".md"),
            "cursor": (project_dir / ".cursor" / "skills", project_dir / ".cursor" / "commands", ".md"),
            "deepseek": (project_dir / ".deepseek" / "skills", project_dir / ".deepseek" / "commands", ".md"),
            "devin": (project_dir / ".devin" / "skills", project_dir / ".devin" / "commands", ".md"),
            "gemini": (project_dir / ".gemini" / "skills", project_dir / ".gemini" / "commands", ".toml"),
            "hermes": (project_dir / ".hermes" / "skills", project_dir / ".hermes" / "commands", ".md"),
            "kimi": (project_dir / ".kimi" / "skills", project_dir / ".kimi" / "commands", ".md"),
            "opencode": (project_dir / ".opencode" / "skills", project_dir / ".opencode" / "commands", ".md"),
            "windsurf": (project_dir / ".windsurf" / "skills", project_dir / ".windsurf" / "workflows", ".md"),
        }
    else:
        mapping = {
            "antigravity": (home / ".gemini" / "antigravity" / "skills", home / ".gemini" / "antigravity" / "global_workflows", ".md"),
            "claude": (home / ".claude" / "skills", home / ".claude" / "commands", ".md"),
            "codex": (home / ".codex" / "skills", home / ".codex" / "prompts", ".md"),
            "cursor": (home / ".cursor" / "skills", home / ".cursor" / "commands", ".md"),
            "deepseek": (home / ".deepseek" / "skills", home / ".deepseek" / "commands", ".md"),
            "devin": (home / ".devin" / "skills", home / ".devin" / "commands", ".md"),
            "gemini": (home / ".gemini" / "skills", home / ".gemini" / "commands", ".toml"),
            "hermes": (home / ".hermes" / "skills", home / ".hermes" / "commands", ".md"),
            "kimi": (home / ".kimi" / "skills", home / ".kimi" / "commands", ".md"),
            "opencode": (home / ".config" / "opencode" / "skills", home / ".config" / "opencode" / "commands", ".md"),
            "windsurf": (home / ".codeium" / "windsurf" / "skills", home / ".codeium" / "windsurf" / "global_workflows", ".md"),
        }
    return mapping[target]


def _adapt_doc_bytes(data: bytes, rel_name: str, skills_rel: str) -> bytes:
    """Rewrite pack-relative `skills/<skill>/` references to the installed skills dir."""
    if not skills_rel or skills_rel == "skills" or not rel_name.endswith((".md", ".toml")):
        return data
    return _PACK_SKILL_REF.sub(skills_rel.encode("utf-8") + b"/", data)


def _skills_rel_for_docs(skills_dest: Path, project_dir: Path) -> str:
    """Return a relative or ~-relative display path for the installed skills directory."""
    resolved = skills_dest.resolve()
    try:
        return resolved.relative_to(project_dir.resolve()).as_posix()
    except ValueError:
        pass
    try:
        return "~/" + resolved.relative_to(Path.home().resolve()).as_posix()
    except ValueError:
        return os.path.relpath(resolved, project_dir.resolve()).replace(os.sep, "/")


def _is_within(path: Path, base: Path) -> bool:
    """True when `path` resolves inside `base` (symlinks included)."""
    try:
        path.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def _adapt_installed_tree(dst: Path, skills_rel: str) -> None:
    """Adapt copied `.md`/`.toml` files under `dst` to reference the installed skills directory."""
    if not skills_rel or skills_rel == "skills":
        return
    targets = [dst] if dst.is_file() else [p for p in dst.rglob("*") if p.is_file()]
    for fp in targets:
        if fp.suffix in {".md", ".toml"}:
            raw = fp.read_bytes()
            adapted = _adapt_doc_bytes(raw, fp.name, skills_rel)
            if adapted != raw:
                fp.write_bytes(adapted)


def _is_build_artifact(path: Path) -> bool:
    return "__pycache__" in path.parts or path.suffix == ".pyc"


def _link_or_materialize(src: Path, dst: Path, skills_rel: str) -> None:
    """Materialize adapted docs (`.md`/`.toml`), symlink every other file."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix in {".md", ".toml"}:
        dst.write_bytes(_adapt_doc_bytes(src.read_bytes(), src.name, skills_rel))
    else:
        dst.symlink_to(src)


def install_item(src: Path, dst: Path, mode: str, dry_run: bool, force: bool, skills_rel: str = "skills") -> str:
    """Install a single skill directory or command file via symlink or copy."""
    if dst.exists() or dst.is_symlink():
        if not force:
            return f"SKIP (exists): {dst}"
        if not dry_run:
            if dst.is_symlink() or dst.is_file():
                dst.unlink()
            else:
                shutil.rmtree(dst)
    if dry_run:
        return f"DRY-RUN ({mode}): {dst} <- {src}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if mode == "symlink":
        if src.is_dir():
            dst.mkdir(parents=True, exist_ok=True)
            for child in sorted(src.rglob("*")):
                if _is_build_artifact(child):
                    continue
                target = dst / child.relative_to(src)
                if child.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    _link_or_materialize(child, target, skills_rel)
        else:
            _link_or_materialize(src, dst, skills_rel)
    elif src.is_dir():
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        _adapt_installed_tree(dst, skills_rel)
    else:
        shutil.copy2(src, dst)
        _adapt_installed_tree(dst, skills_rel)
    return f"INSTALLED ({mode}): {dst}"


def uninstall_item(dst: Path, dry_run: bool) -> str:
    """Remove an installed Allrounder skill or command cleanly."""
    if not (dst.exists() or dst.is_symlink()):
        return f"ABSENT: {dst}"
    if dry_run:
        return f"DRY-RUN (remove): {dst}"
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    else:
        shutil.rmtree(dst)
    return f"REMOVED: {dst}"


def detect_harness(project_dir: Path | None = None, env: Mapping[str, str] | None = None) -> str | None:
    """Auto-detect active agentic harness from environment variables and config dirs (None if unknown)."""
    environ = env if env is not None else os.environ
    env_checks = [
        ("antigravity", ("ANTIGRAVITY_CLI", "ANTIGRAVITY_SESSION", "ANTIGRAVITY_HOST")),
        ("claude", ("CLAUDECODE", "CLAUDE_CODE", "CLAUDE_CODE_ENTRYPOINT")),
        ("opencode", ("OPENCODE", "OPENCODE_CLIENT")),
        ("codex", ("CODEX_HOME", "CODEX_SANDBOX", "OPENAI_CODEX")),
        ("deepseek", ("DEEPSEEK_CLI", "DEEPSEEK_HARNESS")),
        ("devin", ("DEVIN_CLI", "DEVIN_SESSION")),
        ("cursor", ("CURSOR_TRACE_ID", "CURSOR_CLI")),
        ("gemini", ("GEMINI_CLI", "GOOGLE_GEMINI_CLI")),
        ("hermes", ("HERMES_HOME", "HERMES_CLI")),
        ("kimi", ("KIMI_CLI", "KIMI_HOME")),
        ("windsurf", ("WINDSURF_CLI", "CODEIUM_WINDSURF")),
    ]
    for name, keys in env_checks:
        if any(environ.get(k) for k in keys):
            return name

    if project_dir is not None:
        proj_markers = [
            ("antigravity", ".agent"),
            ("claude", ".claude"),
            ("opencode", ".opencode"),
            ("codex", ".codex"),
            ("deepseek", ".deepseek"),
            ("devin", ".devin"),
            ("cursor", ".cursor"),
            ("gemini", ".gemini"),
            ("hermes", ".hermes"),
            ("kimi", ".kimi"),
            ("windsurf", ".windsurf"),
        ]
        for name, folder in proj_markers:
            if (project_dir / folder).is_dir():
                return name

    home = Path.home()
    home_markers = [
        ("antigravity", home / ".gemini" / "antigravity"),
        ("claude", home / ".claude"),
        ("opencode", home / ".config" / "opencode"),
        ("codex", home / ".codex"),
        ("deepseek", home / ".deepseek"),
        ("devin", home / ".devin"),
        ("cursor", home / ".cursor"),
        ("gemini", home / ".gemini"),
        ("hermes", home / ".hermes"),
        ("kimi", home / ".kimi"),
        ("windsurf", home / ".codeium" / "windsurf"),
    ]
    for name, path in home_markers:
        if path.is_dir():
            return name
    return None


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def build_release_manifest(repo_root: Path | None = None, output_path: Path | None = None) -> dict[str, Any]:
    """Build deterministic SHA-256 manifest of distributable skill/bin files."""
    root = (repo_root or REPO_ROOT).resolve()
    plugin_json = root / ".claude-plugin" / "plugin.json"
    version = "2.0.0"
    repository = "https://github.com/vijaychaudhari88/allrounder-workflow-plugins"
    if plugin_json.is_file():
        meta = json.loads(plugin_json.read_text(encoding="utf-8"))
        version = str(meta.get("version", version))
        if meta.get("repository"):
            repository = str(meta["repository"])

    raw_base = repository.rstrip("/").replace("https://github.com/", "https://raw.githubusercontent.com/") + "/main"
    entries: dict[str, dict[str, Any]] = {}

    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for skill_dir in sorted(skills_dir.iterdir()):
            if not (skill_dir.is_dir() and (skill_dir.name.startswith("allrounder-") or skill_dir.name == "token-economy")):
                continue
            for file_path in sorted(skill_dir.rglob("*")):
                if not file_path.is_file():
                    continue
                if "__pycache__" in file_path.parts or file_path.suffix == ".pyc" or file_path.name == ".DS_Store":
                    continue
                rel = file_path.relative_to(root).as_posix()
                raw = file_path.read_bytes()
                entries[rel] = {"sha256": _sha256_bytes(raw), "size": len(raw)}
    skills_dir.mkdir(parents=True, exist_ok=True)

    # Fallback for stripped test layouts where runtime files exist only under workflows/allrounder/
    has_bundled_bin = (skills_dir / "allrounder-workflow" / "bin" / "allrounder.py").is_file()
    if not has_bundled_bin:
        for bin_name in ("allrounder.py", "upstream_watch.py"):
            bin_path = root / "workflows" / "allrounder" / "bin" / bin_name
            if bin_path.is_file():
                rel = bin_path.relative_to(root).as_posix()
                raw = bin_path.read_bytes()
                entries[rel] = {"sha256": _sha256_bytes(raw), "size": len(raw)}
        tpl_dir = root / "workflows" / "allrounder" / "templates"
        if tpl_dir.is_dir():
            for tpl_path in sorted(tpl_dir.glob("*.md")):
                rel = tpl_path.relative_to(root).as_posix()
                raw = tpl_path.read_bytes()
                entries[rel] = {"sha256": _sha256_bytes(raw), "size": len(raw)}
        upstream_reg = root / "workflows" / "allrounder" / "upstream-sources.json"
        if upstream_reg.is_file():
            rel = upstream_reg.relative_to(root).as_posix()
            raw = upstream_reg.read_bytes()
            entries[rel] = {"sha256": _sha256_bytes(raw), "size": len(raw)}

    manifest = {
        "schema_version": "1.0.0",
        "version": version,
        "repository": repository,
        "raw_base_url": raw_base,
        "file_count": len(entries),
        "files": entries,
    }
    target_out = output_path or (skills_dir / "release-manifest.json")
    target_out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def _default_fetch_bytes(url: str, timeout: int = 15) -> bytes:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme == "file":
        return Path(urllib.request.url2pathname(parsed.path)).read_bytes()
    if parsed.scheme in ("http", "https"):
        req = urllib.request.Request(url, headers={"User-Agent": "allrounder-updater/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    candidate = Path(url)
    if candidate.is_file():
        return candidate.read_bytes()
    raise FileNotFoundError(f"Manifest source not found: {url} (expected an http(s) URL or an existing local file)")


def _check_manifest_rel(rel_path: str) -> None:
    """Reject absolute, parent-traversing or platform-ambiguous manifest paths."""
    pure = PurePosixPath(rel_path)
    if not rel_path or pure.is_absolute() or ".." in pure.parts or "\\" in rel_path:
        raise ValueError(f"Unsafe path in release manifest: {rel_path!r}")


def _map_manifest_dest(
    rel_path: str,
    skills_dest: Path,
    cmds_dest: Path,
    cmd_ext: str,
) -> Path | None:
    """Map a release-manifest relative path to an installed harness file path."""
    _check_manifest_rel(rel_path)
    if rel_path.startswith("skills/allrounder-workflow/commands/"):
        name = Path(rel_path).name
        if name == "README.md" or not name.endswith(cmd_ext):
            return None
        dest = cmds_dest / name
    elif rel_path.startswith("skills/"):
        dest = skills_dest / rel_path[len("skills/"):]
    elif rel_path.startswith("workflows/allrounder/bin/"):
        dest = skills_dest / "allrounder-workflow" / "bin" / Path(rel_path).name
    elif rel_path.startswith("workflows/allrounder/templates/"):
        dest = skills_dest / "allrounder-workflow" / "templates" / Path(rel_path).name
    elif rel_path == "workflows/allrounder/upstream-sources.json":
        dest = skills_dest / "allrounder-workflow" / "upstream-sources.json"
    else:
        return None
    if not (_is_within(dest, skills_dest) or _is_within(dest, cmds_dest)):
        raise ValueError(f"Manifest path escapes install directories: {rel_path!r} -> {dest}")
    return dest


def _manifest_dest_candidates(
    rel_path: str,
    skills_dest: Path,
    cmds_dest: Path,
    cmd_ext: str,
) -> list[Path]:
    """Return every installed path a manifest entry may occupy (commands are copied twice)."""
    primary = _map_manifest_dest(rel_path, skills_dest, cmds_dest, cmd_ext)
    candidates = [primary] if primary is not None else []
    if rel_path.startswith("skills/"):
        aux = skills_dest / rel_path[len("skills/"):]
        if aux not in candidates:
            candidates.append(aux)
    return candidates


def _default_pull_checkout(checkout_dir: Path) -> str:
    """Fast-forward a symlinked plugin git checkout."""
    top = subprocess.run(
        ["git", "-C", str(checkout_dir), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=False,
    )
    repo_dir = Path(top.stdout.strip()) if top.returncode == 0 and top.stdout.strip() else checkout_dir
    res = subprocess.run(
        ["git", "-C", str(repo_dir), "pull", "--ff-only"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or f"git pull --ff-only failed in {repo_dir}")
    return res.stdout.strip() or "Already up to date."


def run_self_update(
    *,
    targets: list[str],
    scope: str,
    project_dir: Path,
    manifest_url: str = DEFAULT_MANIFEST_URL,
    dry_run: bool = False,
    prune: bool = False,
    pull: bool = False,
    fetch_fn: Callable[[str], bytes] = _default_fetch_bytes,
    pull_fn: Callable[[Path], str] = _default_pull_checkout,
) -> dict[str, Any]:
    """Delta-update installed harness plugins without cloning the full repository."""
    manifest = json.loads(fetch_fn(manifest_url).decode("utf-8"))
    raw_base = manifest.get("raw_base_url", "").rstrip("/")
    remote_files: dict[str, dict[str, Any]] = manifest.get("files", {})
    version = str(manifest.get("version", "unknown"))

    per_target: list[dict[str, Any]] = []
    backup_root = Path(tempfile.gettempdir()) / "allrounder-update-backup"

    for tgt in targets:
        skills_dest, cmds_dest, cmd_ext = target_paths(tgt, scope, project_dir)
        skills_rel = _skills_rel_for_docs(skills_dest, project_dir)
        sample_link = skills_dest / "allrounder-workflow"
        code_probe = sample_link / "bin" / "allrounder.py"
        if sample_link.is_symlink() or code_probe.is_symlink():
            if sample_link.is_symlink():
                resolved_dir = sample_link.resolve().parents[1]
            else:
                resolved_dir = code_probe.resolve().parents[3]
            mode_label = "symlink"
            note = f"Symlink install ({sample_link}); pass --pull to fast-forward git checkout."
            if pull and not dry_run:
                pull_out = pull_fn(resolved_dir)
                mode_label = "symlink+pull"
                note = f"Pulled linked checkout ({resolved_dir}): {pull_out}"
            elif pull and dry_run:
                mode_label = "symlink+pull"
                note = f"DRY-RUN pull linked checkout: {resolved_dir}"
            per_target.append(
                {
                    "target": tgt,
                    "mode": mode_label,
                    "version": version,
                    "updated": [],
                    "unchanged": 0,
                    "pruned": [],
                    "note": note,
                }
            )
            continue

        updated: list[str] = []
        pruned: list[str] = []
        unchanged = 0
        expected_dests: set[Path] = set()
        pending_writes: list[tuple[Path, bytes, str]] = []

        for rel_path, meta in remote_files.items():
            dests = _manifest_dest_candidates(rel_path, skills_dest, cmds_dest, cmd_ext)
            if not dests:
                continue
            expected_dests.update(p.resolve() for p in dests)
            expected_sha = meta["sha256"]
            existing_dests = [p for p in dests if p.is_file()]
            if existing_dests and all(_sha256_bytes(p.read_bytes()) == expected_sha for p in existing_dests):
                unchanged += 1
                continue
            if dry_run and not existing_dests:
                updated.append(rel_path)
                continue

            payload = fetch_fn(f"{raw_base}/{rel_path}")
            actual_sha = _sha256_bytes(payload)
            if actual_sha != expected_sha:
                raise ValueError(f"SHA-256 mismatch for {rel_path}: expected {expected_sha}, got {actual_sha}")
            adapted = _adapt_doc_bytes(payload, rel_path, skills_rel)
            stale_dests = [p for p in existing_dests if p.read_bytes() != adapted]
            if existing_dests and not stale_dests:
                unchanged += 1
                continue
            if dry_run:
                updated.append(rel_path)
                continue
            write_dests = stale_dests or [dests[0]]
            if dests[0] not in write_dests and not dests[0].is_file():
                write_dests.insert(0, dests[0])
            pending_writes.extend((dest, adapted, rel_path) for dest in write_dests)

        for dest, payload, rel_path in pending_writes:
            if not (_is_within(dest, skills_dest) or _is_within(dest, cmds_dest)):
                raise ValueError(f"Refusing to write outside install directories: {dest}")
            if dest.is_file():
                bak = backup_root / tgt / rel_path
                bak.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, bak)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(payload)
        updated.extend(dict.fromkeys(rel_path for _dest, _payload, rel_path in pending_writes))

        if prune:
            if skills_dest.is_dir():
                for skill_dir in skills_dest.iterdir():
                    if not (skill_dir.is_dir() and (skill_dir.name.startswith("allrounder-") or skill_dir.name == "token-economy")):
                        continue
                    if skill_dir.is_symlink() or not _is_within(skill_dir, skills_dest):
                        continue
                    for existing in sorted(skill_dir.rglob("*")):
                        if not existing.is_file() or existing.name == ".allrounder-version" or existing.resolve() in expected_dests:
                            continue
                        if not _is_within(existing.parent, skills_dest):
                            continue
                        pruned.append(str(existing))
                        if not dry_run:
                            existing.unlink()
            if cmds_dest.is_dir():
                for existing_cmd in sorted(cmds_dest.glob(f"allrounder*{cmd_ext}")):
                    if existing_cmd.is_file() and existing_cmd.resolve() not in expected_dests:
                        pruned.append(str(existing_cmd))
                        if not dry_run:
                            existing_cmd.unlink()

        if not dry_run:
            skills_dest.mkdir(parents=True, exist_ok=True)
            (skills_dest / ".allrounder-version").write_text(f"{version}\n", encoding="utf-8")

        per_target.append(
            {
                "target": tgt,
                "mode": "copy",
                "version": version,
                "updated": updated,
                "unchanged": unchanged,
                "pruned": pruned,
            }
        )

    return {"version": version, "manifest_url": manifest_url, "dry_run": dry_run, "targets": per_target}


def main(argv: list[str] | None = None) -> int:
    targets_list = [
        "antigravity",
        "claude",
        "codex",
        "cursor",
        "deepseek",
        "devin",
        "gemini",
        "hermes",
        "kimi",
        "opencode",
        "windsurf",
    ]
    parser = argparse.ArgumentParser(description="Install or delta-update Allrounder modular skills and slash commands.")
    parser.add_argument("--target", choices=["auto", "all"] + targets_list, default="auto")
    parser.add_argument("--scope", choices=["user", "project"], default="user")
    parser.add_argument("--project-dir", type=Path, default=Path.cwd())
    parser.add_argument("--mode", choices=["symlink", "copy"], default="symlink")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--update", action="store_true", help="Delta-update installed plugins from release-manifest.json")
    parser.add_argument("--check", action="store_true", help="Check if plugin updates are available without writing files")
    parser.add_argument("--pull", action="store_true", help="Fast-forward linked git checkouts during --update")
    parser.add_argument("--manifest-url", default=DEFAULT_MANIFEST_URL, help="Manifest JSON URL or local path")
    parser.add_argument("--prune", action="store_true", help="Remove orphaned files not in release manifest during --update")
    parser.add_argument("--build-manifest", action="store_true", help="Regenerate skills/release-manifest.json")
    parser.add_argument("--json", action="store_true", help="Emit JSON output (for --update / --build-manifest)")
    parser.add_argument("--list", action="store_true", help="List modular skills and commands in this pack")
    args = parser.parse_args(argv)

    if args.build_manifest:
        manifest = build_release_manifest()
        if args.json:
            print(json.dumps(manifest, indent=2))
        else:
            print(f"BUILT: {SKILL_ROOT / 'release-manifest.json'} ({manifest['file_count']} files, v{manifest['version']})")
        return 0

    if args.target == "auto":
        resolved_target = detect_harness(args.project_dir.resolve())
        if resolved_target is None:
            print(
                "ERROR: no agent harness detected; pass --target explicitly (e.g. --target claude).",
                file=sys.stderr,
            )
            return 2
    else:
        resolved_target = args.target
    selected = targets_list if resolved_target == "all" else [resolved_target]

    if args.update or args.check:
        effective_dry_run = args.dry_run or args.check
        try:
            result = run_self_update(
                targets=selected,
                scope=args.scope,
                project_dir=args.project_dir.resolve(),
                manifest_url=args.manifest_url,
                dry_run=effective_dry_run,
                prune=args.prune,
                pull=args.pull,
            )
        except ValueError as exc:
            print(f"ERROR: update failed: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            prefix = "UPDATE CHECK" if args.check else ("DRY-RUN UPDATE" if effective_dry_run else "UPDATED")
            for t in result["targets"]:
                print(f"=== {prefix} Target: {t['target']} (mode={t['mode']}, v{t['version']}) ===")
                if "note" in t:
                    print(f"  {t['note']}")
                else:
                    verb = "Would update" if (args.check or effective_dry_run) else "Updated"
                    print(f"  {verb}: {len(t['updated'])} file(s), Unchanged (skipped): {t['unchanged']}, Pruned: {len(t['pruned'])}")
        if args.check:
            pending = any(t.get("updated") or t.get("pruned") for t in result["targets"])
            return 1 if pending else 0
        return 0

    skills = discover_skills()
    if args.list:
        print(f"Modular skills ({len(skills)}):")
        for s in skills:
            print(f"  - {s.name}")
        md_cmds = discover_commands(".md")
        toml_cmds = discover_commands(".toml")
        print(f"Slash commands: {len(md_cmds)} (.md), {len(toml_cmds)} (.toml)")
        return 0

    for tgt in selected:
        skills_dest, cmds_dest, cmd_ext = target_paths(tgt, args.scope, args.project_dir.resolve())
        skills_rel = _skills_rel_for_docs(skills_dest, args.project_dir.resolve())
        cmds = discover_commands(cmd_ext)
        print(f"=== Target: {tgt} ({args.scope}) ===")
        for s in skills:
            dst = skills_dest / s.name
            msg = uninstall_item(dst, args.dry_run) if args.uninstall else install_item(s, dst, args.mode, args.dry_run, args.force, skills_rel=skills_rel)
            print(f"  {msg}")
        for c in cmds:
            dst = cmds_dest / c.name
            msg = uninstall_item(dst, args.dry_run) if args.uninstall else install_item(c, dst, args.mode, args.dry_run, args.force, skills_rel=skills_rel)
            print(f"  {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
