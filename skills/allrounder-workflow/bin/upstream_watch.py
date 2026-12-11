#!/usr/bin/env python3
"""Zero-clone upstream watch & adopted-mechanism filter for Allrounder Workflow.

Probes remote repositories via `git ls-remote` (or ETag-cached GitHub REST API)
and filters GitHub compare diffs strictly against `adopted[*].upstream_paths` in
`workflows/allrounder/upstream-sources.json` so only worthwhile changes to
adopted features trigger updates.
"""

from __future__ import annotations

import datetime as dt
import fnmatch
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

DEFAULT_REGISTRY_REL = "skills/allrounder-workflow/upstream-sources.json"
DEFAULT_DIGEST_REL = "UPSTREAM_DIGEST.md"
DEFAULT_VENDOR_MANIFEST_REL = "vendor/upstream/vendor-manifest.json"


def _github_headers(etag: str = "") -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "allrounder-upstream-watch/1.0",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if etag:
        headers["If-None-Match"] = etag
    return headers


def probe_remote_head(source: dict[str, Any], timeout: int = 12) -> dict[str, str]:
    """Return remote HEAD SHA without cloning or downloading the repo."""
    url = source["url"].rstrip("/")
    git_url = url if url.endswith(".git") else f"{url}.git"
    try:
        proc = subprocess.run(
            ["git", "ls-remote", git_url, "HEAD"],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            sha = proc.stdout.strip().split()[0]
            return {"sha": sha, "etag": source.get("etag", ""), "status": "ok"}
    except (OSError, subprocess.TimeoutExpired):
        pass

    api_url = f"https://api.github.com/repos/{source['repo']}/commits?per_page=1"
    req = urllib.request.Request(api_url, headers=_github_headers(source.get("etag", "")))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            sha = data[0]["sha"] if isinstance(data, list) and data else ""
            return {"sha": sha, "etag": resp.headers.get("ETag", ""), "status": "ok"}
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            return {"sha": source.get("last_seen_sha", ""), "etag": source.get("etag", ""), "status": "not_modified"}
        return {"sha": "", "etag": source.get("etag", ""), "status": f"http_{exc.code}"}
    except Exception as exc:  # noqa: BLE001
        return {"sha": "", "etag": source.get("etag", ""), "status": f"error:{exc}"}


def fetch_compare_files(source: dict[str, Any], old_sha: str, new_sha: str, timeout: int = 15) -> dict[str, Any]:
    """Fetch changed file list and commit subjects via GitHub compare API."""
    api_url = f"https://api.github.com/repos/{source['repo']}/compare/{old_sha}...{new_sha}"
    req = urllib.request.Request(api_url, headers=_github_headers())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            files = [f["filename"] for f in data.get("files", []) if "filename" in f]
            return {
                "status": "ok",
                "files": files,
                # GitHub caps the compare files list at 300; never trust a full-length list as complete.
                "truncated": len(files) >= 300,
                "commits": [
                    (c.get("commit", {}).get("message") or "").splitlines()[0]
                    for c in data.get("commits", [])[:10]
                ],
            }
    except Exception as exc:  # noqa: BLE001
        return {"status": f"error:{exc}", "files": [], "commits": [], "truncated": False}


def load_vendor_manifest(root_path: Path, rel: str = DEFAULT_VENDOR_MANIFEST_REL) -> dict[str, dict[str, Any]]:
    """Index the pinned vendor snapshot by repo name; empty when no snapshot exists."""
    path = root_path / rel
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    index: dict[str, dict[str, Any]] = {}
    for entry in data.get("sources", []):
        if entry.get("status") == "vendored" and entry.get("sha"):
            index[str(entry.get("repo", "")).lower()] = entry
    return index


def _pattern_matches(filepath: str, pattern: str) -> bool:
    """Match an upstream repo path against glob/directory patterns cleanly."""
    clean_file = filepath.lstrip("/")
    clean_pat = pattern.lstrip("/")
    if clean_pat.endswith("/**"):
        prefix = clean_pat[:-3].rstrip("/")
        return clean_file == prefix or clean_file.startswith(prefix + "/")
    if clean_pat.startswith("**/"):
        sub = clean_pat[3:]
        return fnmatch.fnmatch(clean_file, sub) or fnmatch.fnmatch(Path(clean_file).name, sub) or f"/{sub}" in f"/{clean_file}"
    if fnmatch.fnmatch(clean_file, clean_pat):
        return True
    if "/" not in clean_pat and fnmatch.fnmatch(Path(clean_file).name, clean_pat):
        return True
    return False


def match_adopted_changes(source: dict[str, Any], changed_files: list[str]) -> list[dict[str, Any]]:
    """Return only adopted mechanisms whose upstream_paths overlap changed_files."""
    hits: list[dict[str, Any]] = []
    for item in source.get("adopted", []):
        patterns = item.get("upstream_paths", [])
        matched = [f for f in changed_files if any(_pattern_matches(f, pat) for pat in patterns)]
        if matched:
            hits.append(
                {
                    "mechanism": item.get("mechanism", ""),
                    "target_phases": item.get("target_phases", []),
                    "matched_upstream_files": matched[:25],
                    "local_files": item.get("local_files", []),
                }
            )
    return hits


def _days_since(date_str: str, today: dt.date) -> int | None:
    if not date_str:
        return None
    try:
        parsed = dt.date.fromisoformat(date_str[:10])
    except ValueError:
        return None
    return (today - parsed).days


def format_digest_markdown(report: dict[str, Any]) -> str:
    """Render UPSTREAM_DIGEST.md highlighting worthwhile adopted updates only."""
    lines = [
        "# Upstream Watch Digest (Zero-Clone Adopted Tracker)",
        "",
        f"- **Checked Date:** `{report['checked_date']}`",
        f"- **Cadence Window:** `>= {report['since_days']} days` (`force={report['force']}`)",
        f"- **Sources Evaluated:** `{report['summary']['evaluated']}` / `{report['summary']['total_sources']}`",
        f"- **Worthwhile Adopted Updates:** `{report['summary']['worthwhile']}`",
        f"- **Vendored Snapshot Updates:** `{report['summary'].get('vendored_updates', 0)}`",
        f"- **Skipped Unrelated Upstream Churn:** `{report['summary']['skipped_unrelated']}`",
        "",
        "## Worthwhile Updates (Adopted Mechanisms Touched)",
        "",
    ]
    worthwhile = [r for r in report["results"] if r["verdict"] == "UPDATE_WORTHWHILE"]
    if not worthwhile:
        lines.append("_No upstream changes touched any adopted paths or mechanisms in this cycle._")
    else:
        for r in worthwhile:
            lines.append(f"### #{r['id']} `{r['repo']}` (`{r['old_sha'][:8]}..{r['new_sha'][:8]}`)")
            if r.get("commits"):
                lines.append("- **Recent commits:** " + "; ".join(f"`{c}`" for c in r["commits"][:5]))
            for hit in r["adopted_hits"]:
                phases = ", ".join(hit["target_phases"])
                lines.append(f"- **Adopted Mechanism ({phases}):** {hit['mechanism']}")
                lines.append("  - **Changed upstream paths:** " + ", ".join(f"`{p}`" for p in hit["matched_upstream_files"][:8]))
                lines.append("  - **Local Allrounder files to review:** " + ", ".join(f"`{lp}`" for lp in hit["local_files"]))
            lines.append("")

    vendored_updates = [r for r in report["results"] if r["verdict"] == "VENDORED_UPDATE"]
    if vendored_updates:
        lines.extend(["## Vendored Snapshot Updates", ""])
        for r in vendored_updates:
            suffix = " (compare truncated, inspect manually)" if r.get("truncated") else ""
            lines.append(f"### #{r['id']} `{r['repo']}` (`{r['vendored_sha'][:8]}..{r['new_sha'][:8]}`){suffix}")
            for path, local_path in zip(r.get("matched", [])[:8], r.get("local_paths", [])[:8]):
                lines.append(f"- `{path}` → `{local_path}`")
            lines.append("")

    baseline = [r for r in report["results"] if r["verdict"] in {"BASELINE_ANCHORED", "BASELINE_NEEDED"}]
    if baseline:
        lines.extend(["## Baseline Anchored / Pending", ""])
        for r in baseline:
            lines.append(f"- #{r['id']} `{r['repo']}`: `{r['verdict']}` (`{r.get('new_sha', '')[:8]}`)")
        lines.append("")

    skipped = [r for r in report["results"] if r["verdict"] == "SKIP_UNRELATED"]
    if skipped:
        lines.extend(["## Skipped (Upstream Changed, Zero Overlap With Adopted Mechanisms)", ""])
        for r in skipped:
            lines.append(f"- #{r['id']} `{r['repo']}` (`{r['changed_count']}` file(s) changed, `0` adopted paths touched)")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def run_upstream_check(
    root: Path,
    *,
    registry_rel: str = DEFAULT_REGISTRY_REL,
    digest_rel: str = DEFAULT_DIGEST_REL,
    since_days: int | None = None,
    source_filter: list[str] | None = None,
    sync_seen: bool = False,
    force: bool = False,
    dry_run: bool = False,
    offline: bool = False,
    today: dt.date | None = None,
    probe_fn: Callable[[dict[str, Any]], dict[str, str]] = probe_remote_head,
    compare_fn: Callable[[dict[str, Any], str, str], dict[str, Any]] = fetch_compare_files,
    vendor_manifest_rel: str = DEFAULT_VENDOR_MANIFEST_REL,
) -> dict[str, Any]:
    """Check upstream repos without cloning, matching only adopted mechanisms."""
    root_path = root.resolve()
    if not root_path.is_dir():
        print(f"upstream-watch: workspace root not found: {root}", file=sys.stderr)
        raise SystemExit(1)
    registry_path = root_path / registry_rel
    if not registry_path.is_file():
        for cand in (
            root_path / "workflows" / "allrounder" / "upstream-sources.json",
            root_path / "skills" / "allrounder-workflow" / "upstream-sources.json",
            Path(__file__).resolve().parent.parent / "upstream-sources.json",
        ):
            if cand.is_file():
                registry_path = cand
                break
    if not registry_path.is_file():
        print(
            f"upstream-watch: upstream registry not found under {root_path} (expected {registry_rel})",
            file=sys.stderr,
        )
        raise SystemExit(1)
    data = json.loads(registry_path.read_text(encoding="utf-8"))
    vendor_index = load_vendor_manifest(root_path, vendor_manifest_rel)
    cadence = since_days if since_days is not None else int(data.get("cadence_days", 30))
    now_date = today or dt.date.today()
    today_iso = now_date.isoformat()

    filters = {s.lower() for s in (source_filter or [])}
    results: list[dict[str, Any]] = []
    registry_dirty = False

    for src in data.get("sources", []):
        sid = str(src["id"])
        sname = str(src.get("name", "")).lower()
        srepo = str(src.get("repo", "")).lower()
        if filters and sid not in filters and sname not in filters and srepo not in filters:
            continue

        age = _days_since(src.get("last_checked", ""), now_date)
        old_sha = src.get("last_seen_sha", "")
        if not force and not offline and old_sha and age is not None and age < cadence:
            results.append({"id": src["id"], "repo": src["repo"], "verdict": "SKIP_COOLDOWN", "days_since_check": age})
            continue

        if offline:
            results.append({"id": src["id"], "repo": src["repo"], "verdict": "OFFLINE_SKIPPED", "old_sha": old_sha})
            continue

        probe = probe_fn(src)
        new_sha = probe.get("sha", "")
        if not new_sha:
            results.append({"id": src["id"], "repo": src["repo"], "verdict": "PROBE_FAILED", "status": probe.get("status", "unknown")})
            continue

        vendored = vendor_index.get(str(src.get("repo", "")).lower())
        if vendored and vendored.get("sha") and vendored["sha"] != new_sha:
            vcmp = compare_fn(src, vendored["sha"], new_sha)
            if vcmp.get("status") == "ok":
                local_by_path = {f.get("upstream_path"): f.get("local_path") for f in vendored.get("files", [])}
                vhits = [f for f in vcmp.get("files", []) if f in local_by_path]
                if vhits or vcmp.get("truncated"):
                    results.append(
                        {
                            "id": src["id"],
                            "repo": src["repo"],
                            "verdict": "VENDORED_UPDATE",
                            "vendored_sha": vendored["sha"],
                            "new_sha": new_sha,
                            "matched": vhits[:25],
                            "local_paths": [local_by_path.get(p, "") for p in vhits[:25]],
                            "truncated": bool(vcmp.get("truncated")),
                        }
                    )

        if not old_sha:
            verdict = "BASELINE_ANCHORED" if sync_seen else "BASELINE_NEEDED"
            results.append({"id": src["id"], "repo": src["repo"], "verdict": verdict, "old_sha": "", "new_sha": new_sha})
            if sync_seen:
                src["last_seen_sha"] = new_sha
                src["last_checked"] = today_iso
                src["etag"] = probe.get("etag", "")
                registry_dirty = True
            continue

        if new_sha == old_sha:
            results.append({"id": src["id"], "repo": src["repo"], "verdict": "SKIP_UNCHANGED", "old_sha": old_sha, "new_sha": new_sha})
            if sync_seen:
                src["last_checked"] = today_iso
                registry_dirty = True
            continue

        cmp = compare_fn(src, old_sha, new_sha)
        if cmp.get("status") != "ok":
            results.append({"id": src["id"], "repo": src["repo"], "verdict": "COMPARE_FAILED", "status": cmp.get("status", "")})
            continue

        changed_files = cmp.get("files", [])
        hits = match_adopted_changes(src, changed_files)
        if not hits:
            results.append(
                {
                    "id": src["id"],
                    "repo": src["repo"],
                    "verdict": "SKIP_UNRELATED",
                    "old_sha": old_sha,
                    "new_sha": new_sha,
                    "changed_count": len(changed_files),
                }
            )
            if sync_seen:
                src["last_seen_sha"] = new_sha
                src["last_checked"] = today_iso
                src["etag"] = probe.get("etag", "")
                registry_dirty = True
        else:
            results.append(
                {
                    "id": src["id"],
                    "repo": src["repo"],
                    "verdict": "UPDATE_WORTHWHILE",
                    "old_sha": old_sha,
                    "new_sha": new_sha,
                    "changed_count": len(changed_files),
                    "commits": cmp.get("commits", []),
                    "adopted_hits": hits,
                }
            )
            if sync_seen:
                src["last_seen_sha"] = new_sha
                src["last_checked"] = today_iso
                src["etag"] = probe.get("etag", "")
                registry_dirty = True

    summary = {
        "total_sources": len(data.get("sources", [])),
        "evaluated": len(results),
        "worthwhile": sum(1 for r in results if r["verdict"] == "UPDATE_WORTHWHILE"),
        "vendored_updates": sum(1 for r in results if r["verdict"] == "VENDORED_UPDATE"),
        "skipped_unrelated": sum(1 for r in results if r["verdict"] == "SKIP_UNRELATED"),
        "unchanged": sum(1 for r in results if r["verdict"] == "SKIP_UNCHANGED"),
        "cooldown": sum(1 for r in results if r["verdict"] == "SKIP_COOLDOWN"),
    }
    report = {
        "checked_date": today_iso,
        "since_days": cadence,
        "force": force,
        "sync_seen": sync_seen,
        "dry_run": dry_run,
        "summary": summary,
        "results": results,
    }

    if not dry_run:
        digest_path = root_path / digest_rel
        if digest_rel == DEFAULT_DIGEST_REL and (root_path / "workflows" / "allrounder").is_dir():
            digest_path = root_path / "workflows" / "allrounder" / "UPSTREAM_DIGEST.md"
        digest_path.write_text(format_digest_markdown(report), encoding="utf-8")
        if sync_seen and registry_dirty:
            data["last_full_audit"] = today_iso
            serialized = json.dumps(data, indent=2) + "\n"
            registry_path.write_text(serialized, encoding="utf-8")
            sibling = root_path / "workflows" / "allrounder" / "upstream-sources.json"
            if sibling.is_file() and sibling.resolve() != registry_path.resolve():
                sibling.write_text(serialized, encoding="utf-8")

    return report
