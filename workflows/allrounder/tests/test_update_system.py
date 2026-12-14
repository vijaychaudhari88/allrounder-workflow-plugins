#!/usr/bin/env python3
"""Unit tests for the zero-clone two-plane Allrounder update system (Plane A + B)."""

from __future__ import annotations

import contextlib
import datetime as dt
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
BIN_DIR = ROOT / "workflows" / "allrounder" / "bin"
INSTALLER_PATH = ROOT / "skills" / "allrounder-setup" / "scripts" / "install-allrounder.py"

if str(BIN_DIR) not in sys.path:
    sys.path.insert(0, str(BIN_DIR))

import upstream_watch  # noqa: E402

_SPEC = importlib.util.spec_from_file_location("install_allrounder", INSTALLER_PATH)
assert _SPEC is not None and _SPEC.loader is not None
install_allrounder = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(install_allrounder)


class TestUpstreamWatchPlaneA(unittest.TestCase):
    def _sample_registry(self, root: Path) -> Path:
        reg = {
            "schema_version": "1.0.0",
            "cadence_days": 30,
            "sources": [
                {
                    "id": 1,
                    "name": "unslop",
                    "repo": "heydamir/unslop",
                    "url": "https://github.com/heydamir/unslop",
                    "tier": "tier-1-skills",
                    "last_seen_sha": "aaaa1111",
                    "last_checked": "2026-10-01",
                    "etag": "",
                    "adopted": [
                        {
                            "mechanism": "9-pass UI redline + RTL",
                            "target_phases": ["P6", "P7"],
                            "upstream_paths": ["SKILL.md", "references/**"],
                            "local_files": ["skills/allrounder-p7-review/references/ui-redline-passes.md"],
                        }
                    ],
                },
                {
                    "id": 2,
                    "name": "langchain",
                    "repo": "langchain-ai/langchain",
                    "url": "https://github.com/langchain-ai/langchain",
                    "tier": "tier-2-tooling",
                    "last_seen_sha": "bbbb2222",
                    "last_checked": "2026-10-01",
                    "etag": "",
                    "adopted": [
                        {
                            "mechanism": "Middleware guardrails",
                            "target_phases": ["P8"],
                            "upstream_paths": ["libs/langchain/langchain/agents/middleware/**"],
                            "local_files": ["skills/allrounder-p8-security/SKILL.md"],
                        }
                    ],
                },
            ],
        }
        wf = root / "workflows" / "allrounder"
        wf.mkdir(parents=True, exist_ok=True)
        path = wf / "upstream-sources.json"
        path.write_text(json.dumps(reg, indent=2), encoding="utf-8")
        return path

    def test_filters_unrelated_churn_and_flags_adopted_changes_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg_path = self._sample_registry(root)

            def fake_probe(src: dict) -> dict[str, str]:
                return {"sha": "new_" + src["last_seen_sha"], "etag": '"e1"', "status": "ok"}

            def fake_compare(src: dict, _old: str, _new: str) -> dict:
                if src["name"] == "unslop":
                    return {
                        "status": "ok",
                        "files": ["references/rtl.md", "README.md"],
                        "commits": ["Improve RTL icon mirroring rule"],
                    }
                return {
                    "status": "ok",
                    "files": ["libs/community/vectorstores/chroma.py", ".github/workflows/ci.yml"],
                    "commits": ["chore: bump chroma integration"],
                }

            report = upstream_watch.run_upstream_check(
                root,
                today=dt.date(2026, 12, 8),
                sync_seen=True,
                probe_fn=fake_probe,
                compare_fn=fake_compare,
            )

            self.assertEqual(report["summary"]["worthwhile"], 1)
            self.assertEqual(report["summary"]["skipped_unrelated"], 1)

            by_repo = {r["repo"]: r for r in report["results"]}
            self.assertEqual(by_repo["heydamir/unslop"]["verdict"], "UPDATE_WORTHWHILE")
            self.assertEqual(
                by_repo["heydamir/unslop"]["adopted_hits"][0]["local_files"],
                ["skills/allrounder-p7-review/references/ui-redline-passes.md"],
            )
            self.assertEqual(by_repo["langchain-ai/langchain"]["verdict"], "SKIP_UNRELATED")

            digest = (root / "workflows" / "allrounder" / "UPSTREAM_DIGEST.md").read_text(encoding="utf-8")
            self.assertIn("heydamir/unslop", digest)
            self.assertIn("references/rtl.md", digest)

            updated_reg = json.loads(reg_path.read_text(encoding="utf-8"))
            self.assertEqual(updated_reg["sources"][0]["last_seen_sha"], "new_aaaa1111")

            cooldown_report = upstream_watch.run_upstream_check(
                root,
                today=dt.date(2026, 12, 10),
                probe_fn=fake_probe,
                compare_fn=fake_compare,
            )
            self.assertEqual(cooldown_report["summary"]["cooldown"], 2)


class TestSelfUpdatePlaneB(unittest.TestCase):
    def test_delta_update_only_downloads_changed_files_and_verifies_sha(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            remote_root = root / "remote"

            skill_a = remote_root / "skills" / "allrounder-p1-substrate" / "SKILL.md"
            skill_b = remote_root / "skills" / "token-economy" / "SKILL.md"
            cmd_a = remote_root / "skills" / "allrounder-workflow" / "commands" / "allrounder-update.md"
            for p, txt in [
                (skill_a, b"v2 substrate\n"),
                (skill_b, b"unchanged token economy\n"),
                (cmd_a, b"v2 update command\n"),
            ]:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(txt)

            manifest = {
                "schema_version": "1.0.0",
                "version": "2.1.0",
                "raw_base_url": "https://example.invalid/raw",
                "files": {
                    "skills/allrounder-p1-substrate/SKILL.md": {
                        "sha256": install_allrounder._sha256_bytes(b"v2 substrate\n"),
                        "size": 13,
                    },
                    "skills/token-economy/SKILL.md": {
                        "sha256": install_allrounder._sha256_bytes(b"unchanged token economy\n"),
                        "size": 24,
                    },
                    "skills/allrounder-workflow/commands/allrounder-update.md": {
                        "sha256": install_allrounder._sha256_bytes(b"v2 update command\n"),
                        "size": 18,
                    },
                },
            }
            manifest_bytes = json.dumps(manifest).encode("utf-8")

            local_unchanged = proj / ".claude" / "skills" / "token-economy" / "SKILL.md"
            local_old = proj / ".claude" / "skills" / "allrounder-p1-substrate" / "SKILL.md"
            local_unchanged.parent.mkdir(parents=True, exist_ok=True)
            local_old.parent.mkdir(parents=True, exist_ok=True)
            local_unchanged.write_bytes(b"unchanged token economy\n")
            local_old.write_bytes(b"v1 substrate\n")

            fetched_urls: list[str] = []

            def fake_fetch(url: str) -> bytes:
                fetched_urls.append(url)
                if url == "https://example.invalid/manifest.json":
                    return manifest_bytes
                rel = url.removeprefix("https://example.invalid/raw/")
                return (remote_root / rel).read_bytes()

            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                fetch_fn=fake_fetch,
            )

            self.assertEqual(res["targets"][0]["unchanged"], 1)
            self.assertEqual(len(res["targets"][0]["updated"]), 2)
            self.assertNotIn("https://example.invalid/raw/skills/token-economy/SKILL.md", fetched_urls)
            self.assertEqual(local_old.read_bytes(), b"v2 substrate\n")
            self.assertEqual((proj / ".claude" / "commands" / "allrounder-update.md").read_bytes(), b"v2 update command\n")
            self.assertEqual((proj / ".claude" / "skills" / ".allrounder-version").read_text(encoding="utf-8").strip(), "2.1.0")

            # SHA-256 mismatch aborts before corrupting file on disk
            local_old.write_bytes(b"v1 substrate\n")

            def bad_fetch(url: str) -> bytes:
                if url == "https://example.invalid/manifest.json":
                    return manifest_bytes
                return b"tampered bytes!"

            with self.assertRaises(ValueError):
                install_allrounder.run_self_update(
                    targets=["claude"],
                    scope="project",
                    project_dir=proj,
                    manifest_url="https://example.invalid/manifest.json",
                    fetch_fn=bad_fetch,
                )
            self.assertEqual(local_old.read_bytes(), b"v1 substrate\n")

    def test_prune_removes_orphaned_commands_and_maps_standalone_bin_and_new_targets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            remote_root = root / "remote"
            for tgt in ("devin", "hermes", "kimi"):
                skills_d, cmds_d, ext = install_allrounder.target_paths(tgt, "project", proj)
                self.assertEqual(ext, ".md")
                self.assertIn(tgt, str(skills_d))
                self.assertIn(tgt, str(cmds_d))

            stale_cmd = proj / ".claude" / "commands" / "allrounder-obsolete.md"
            stale_cmd.parent.mkdir(parents=True, exist_ok=True)
            stale_cmd.write_text("old cmd\n", encoding="utf-8")

            bin_src = remote_root / "workflows" / "allrounder" / "bin" / "allrounder.py"
            bin_src.parent.mkdir(parents=True, exist_ok=True)
            bin_src.write_bytes(b"# standalone cli\n")
            tpl_src = remote_root / "workflows" / "allrounder" / "templates" / "SPEC.template.md"
            tpl_src.parent.mkdir(parents=True, exist_ok=True)
            tpl_src.write_bytes(b"# Spec Template\n")
            manifest = install_allrounder.build_release_manifest(repo_root=remote_root, output_path=remote_root / "manifest.json")
            manifest["raw_base_url"] = "https://example.invalid/raw"
            manifest_bytes = json.dumps(manifest).encode("utf-8")

            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                prune=True,
                fetch_fn=lambda url: manifest_bytes
                if url.endswith("manifest.json")
                else (remote_root / url.removeprefix("https://example.invalid/raw/")).read_bytes(),
            )
            self.assertFalse(stale_cmd.exists())
            self.assertTrue(any(p.endswith("allrounder-obsolete.md") for p in res["targets"][0]["pruned"]))
            self.assertTrue((proj / ".claude" / "skills" / "allrounder-workflow" / "bin" / "allrounder.py").is_file())
            self.assertTrue((proj / ".claude" / "skills" / "allrounder-workflow" / "templates" / "SPEC.template.md").is_file())

    def test_default_manifest_url_targets_plugins_repo_and_deduplicates(self) -> None:
        self.assertIn("vijaychaudhari88/allrounder-workflow-plugins", install_allrounder.DEFAULT_MANIFEST_URL)
        manifest = install_allrounder.build_release_manifest(repo_root=ROOT, output_path=Path(tempfile.gettempdir()) / "allrounder-test-manifest.json")
        self.assertIn("skills/allrounder-workflow/bin/allrounder.py", manifest["files"])
        self.assertNotIn("workflows/allrounder/bin/allrounder.py", manifest["files"])
        (Path(tempfile.gettempdir()) / "allrounder-test-manifest.json").unlink(missing_ok=True)

    def test_symlink_update_supports_pull_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            checkout = root / "checkout"
            wf_dir = checkout / "skills" / "allrounder-workflow"
            wf_dir.mkdir(parents=True)
            link_dest = proj / ".claude" / "skills" / "allrounder-workflow"
            link_dest.parent.mkdir(parents=True)
            link_dest.symlink_to(wf_dir, target_is_directory=True)

            manifest_bytes = json.dumps({"version": "2.0.0", "raw_base_url": "", "files": {}}).encode("utf-8")
            pulled_dirs: list[Path] = []
            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                pull=True,
                fetch_fn=lambda _: manifest_bytes,
                pull_fn=lambda p: (pulled_dirs.append(p) or "Already up to date."),
            )
            self.assertEqual(res["targets"][0]["mode"], "symlink+pull")
            self.assertEqual(pulled_dirs, [checkout.resolve()])


class TestInstallerDefects(unittest.TestCase):
    def _manifest_bytes(self, files: dict[str, bytes], version: str = "2.2.0") -> bytes:
        manifest = {
            "schema_version": "1.0.0",
            "version": version,
            "raw_base_url": "https://example.invalid/raw",
            "files": {
                rel: {"sha256": install_allrounder._sha256_bytes(raw), "size": len(raw)}
                for rel, raw in files.items()
            },
        }
        return json.dumps(manifest).encode("utf-8")

    def test_a1_prune_keeps_manifest_mapped_command_copies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "project"
            skills_dest, cmds_dest, _ext = install_allrounder.target_paths("claude", "project", proj)
            cmd_bytes = b"# update command\n"
            readme_bytes = b"# commands\n"
            mapped_in_skills = skills_dest / "allrounder-workflow" / "commands" / "allrounder-update.md"
            mapped_in_cmds = cmds_dest / "allrounder-update.md"
            readme = skills_dest / "allrounder-workflow" / "commands" / "README.md"
            orphan = skills_dest / "allrounder-workflow" / "commands" / "allrounder-obsolete.md"
            for path, raw in (
                (mapped_in_skills, cmd_bytes),
                (mapped_in_cmds, cmd_bytes),
                (readme, readme_bytes),
                (orphan, b"stale\n"),
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            manifest_bytes = self._manifest_bytes(
                {
                    "skills/allrounder-workflow/commands/allrounder-update.md": cmd_bytes,
                    "skills/allrounder-workflow/commands/README.md": readme_bytes,
                }
            )

            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                prune=True,
                fetch_fn=lambda _url: manifest_bytes,
            )

            self.assertTrue(mapped_in_skills.is_file())
            self.assertTrue(mapped_in_cmds.is_file())
            self.assertTrue(readme.is_file())
            self.assertFalse(orphan.exists())
            pruned = res["targets"][0]["pruned"]
            self.assertTrue(any(p.endswith("allrounder-obsolete.md") for p in pruned))
            self.assertFalse(any(p.endswith("allrounder-update.md") or p.endswith("README.md") for p in pruned))

    def test_a2_rejects_manifest_path_traversal_and_symlink_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            manifest_url = "https://example.invalid/manifest.json"
            for unsafe in ("skills/../../../../escaped.txt", str(root / "absolute.txt")):
                with self.subTest(unsafe=unsafe):
                    manifest_bytes = self._manifest_bytes({unsafe: b"evil\n"})
                    fetched: list[str] = []

                    def fake_fetch(url: str, _manifest: bytes = manifest_bytes) -> bytes:
                        fetched.append(url)
                        return _manifest

                    with self.assertRaises(ValueError):
                        install_allrounder.run_self_update(
                            targets=["claude"],
                            scope="project",
                            project_dir=proj,
                            manifest_url=manifest_url,
                            fetch_fn=fake_fetch,
                        )
                    self.assertEqual(fetched, [manifest_url])
                    self.assertFalse((root / "escaped.txt").exists())
                    self.assertFalse((root / "absolute.txt").exists())

            skills_dest, _cmds_dest, _ext = install_allrounder.target_paths("claude", "project", proj)
            outside = root / "outside"
            outside.mkdir()
            skills_dest.mkdir(parents=True, exist_ok=True)
            (skills_dest / "allrounder-p1-substrate").symlink_to(outside, target_is_directory=True)
            manifest_bytes = self._manifest_bytes({"skills/allrounder-p1-substrate/SKILL.md": b"escaped\n"})
            with self.assertRaises(ValueError):
                install_allrounder.run_self_update(
                    targets=["claude"],
                    scope="project",
                    project_dir=proj,
                    manifest_url=manifest_url,
                    fetch_fn=lambda _url: manifest_bytes,
                )
            self.assertFalse((outside / "SKILL.md").exists())

    def test_a3_a4_a6_doc_adaptation_is_idempotent_and_scoped(self) -> None:
        skills_rel = ".opencode/skills"
        raw = (
            b"run skills/allrounder-setup/scripts/install-allrounder.py\n"
            b"see skills/allrounder-workflow/bin/allrounder.py and skills/token-economy/SKILL.md\n"
            b"audit skills/allrounder-p8-security/references/appsec.md\n"
        )
        once = install_allrounder._adapt_doc_bytes(raw, "SKILL.md", skills_rel)
        for expected in (
            b".opencode/skills/allrounder-setup/scripts/install-allrounder.py",
            b".opencode/skills/allrounder-workflow/bin/allrounder.py",
            b".opencode/skills/token-economy/SKILL.md",
            b".opencode/skills/allrounder-p8-security/references/appsec.md",
        ):
            self.assertIn(expected, once)
        twice = install_allrounder._adapt_doc_bytes(once, "SKILL.md", skills_rel)
        self.assertEqual(twice, once)
        self.assertNotIn(b".opencode/.opencode", twice)

        untouched = (
            b"~/.gemini/skills/allrounder-workflow/bin/allrounder.py\n"
            b"${CLAUDE_PLUGIN_ROOT:-~/.claude}/skills/allrounder-workflow/bin/allrounder.py\n"
        )
        self.assertEqual(install_allrounder._adapt_doc_bytes(untouched, "SKILL.md", skills_rel), untouched)
        self.assertEqual(install_allrounder._adapt_doc_bytes(raw, "SKILL.md", skills_rel), once)

    def test_a5_symlink_install_materializes_adapted_docs_and_links_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src" / "allrounder-demo"
            (src / "bin").mkdir(parents=True)
            (src / "__pycache__").mkdir()
            (src / "SKILL.md").write_bytes(b"See skills/allrounder-workflow/bin/allrounder.py\n")
            (src / "bin" / "allrounder.py").write_bytes(b"# cli\n")
            (src / "__pycache__" / "junk.pyc").write_bytes(b"junk")
            dst = root / "install" / ".opencode" / "skills" / "allrounder-demo"

            msg = install_allrounder.install_item(src, dst, "symlink", False, False, skills_rel=".opencode/skills")

            self.assertIn("INSTALLED (symlink)", msg)
            self.assertFalse((dst / "SKILL.md").is_symlink())
            self.assertIn(b".opencode/skills/allrounder-workflow/bin/allrounder.py", (dst / "SKILL.md").read_bytes())
            self.assertTrue((dst / "bin" / "allrounder.py").is_symlink())
            self.assertFalse((dst / "__pycache__").exists())

            cmd_src = root / "src" / "allrounder-update.md"
            cmd_src.write_bytes(b"python3 skills/allrounder-setup/scripts/install-allrounder.py --update\n")
            cmd_dst = root / "install" / ".opencode" / "commands" / "allrounder-update.md"
            install_allrounder.install_item(cmd_src, cmd_dst, "symlink", False, False, skills_rel=".opencode/skills")
            self.assertFalse(cmd_dst.is_symlink())
            self.assertIn(b".opencode/skills/allrounder-setup/scripts/install-allrounder.py", cmd_dst.read_bytes())

    def test_a5_full_symlink_install_into_tempdir_and_update_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "project"
            proj.mkdir()
            with contextlib.redirect_stdout(io.StringIO()):
                rc = install_allrounder.main(
                    ["--target", "claude", "--scope", "project", "--project-dir", str(proj), "--mode", "symlink"]
                )
            self.assertEqual(rc, 0)
            workflow = proj / ".claude" / "skills" / "allrounder-workflow"
            self.assertTrue((workflow / "bin" / "allrounder.py").is_symlink())
            self.assertFalse((workflow / "SKILL.md").is_symlink())
            docs = [p for p in (proj / ".claude" / "skills").rglob("*.md") if p.is_file()]
            self.assertTrue(docs)
            self.assertTrue(any(b".claude/skills/" in p.read_bytes() for p in docs))
            self.assertFalse(any(b".claude/.claude/" in p.read_bytes() for p in docs))
            cmd_doc = proj / ".claude" / "commands" / "allrounder-update.md"
            self.assertTrue(cmd_doc.is_file())
            self.assertFalse(cmd_doc.is_symlink())
            self.assertIn(b".claude/skills/", cmd_doc.read_bytes())

            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                fetch_fn=lambda _url: b'{"version": "2.0.0", "raw_base_url": "", "files": {}}',
            )
            self.assertEqual(res["targets"][0]["mode"], "symlink")

    def test_a7_user_scope_docs_use_home_relative_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            proj = Path(tmp) / "project"
            home.mkdir()
            proj.mkdir()
            skills_dest = home / ".config" / "opencode" / "skills"
            with mock.patch.dict(os.environ, {"HOME": str(home)}):
                user_rel = install_allrounder._skills_rel_for_docs(skills_dest, proj)
            self.assertEqual(user_rel, "~/.config/opencode/skills")
            self.assertFalse(Path(user_rel).is_absolute())
            self.assertEqual(
                install_allrounder._skills_rel_for_docs(proj / ".claude" / "skills", proj),
                ".claude/skills",
            )

    def test_a8_no_silent_harness_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty_home = Path(tmp) / "home"
            empty_proj = Path(tmp) / "project"
            empty_home.mkdir()
            empty_proj.mkdir()
            with mock.patch.dict(os.environ, {"HOME": str(empty_home)}, clear=True):
                self.assertIsNone(install_allrounder.detect_harness(empty_proj, env={}))
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    rc = install_allrounder.main(
                        ["--target", "auto", "--scope", "project", "--project-dir", str(empty_proj)]
                    )
            self.assertEqual(rc, 2)
            self.assertIn("pass --target", stderr.getvalue())

    def test_uninstall_removes_installed_skills_and_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            skills_dest, cmds_dest, cmd_ext = install_allrounder.target_paths("opencode", "project", proj)
            skill = install_allrounder.discover_skills()[0]
            cmd = install_allrounder.discover_commands(cmd_ext)[0]
            skill_dir = skills_dest / skill.name
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("# x\n", encoding="utf-8")
            cmd_path = cmds_dest / cmd.name
            cmd_path.parent.mkdir(parents=True, exist_ok=True)
            cmd_path.write_text("# c\n", encoding="utf-8")

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = install_allrounder.main(
                    ["--uninstall", "--target", "opencode", "--scope", "project", "--project-dir", str(proj)]
                )
            self.assertEqual(rc, 0)
            self.assertFalse(skill_dir.exists())
            self.assertFalse(cmd_path.exists())
            self.assertIn("REMOVED", out.getvalue())

    def test_a9_check_exits_nonzero_when_updates_available(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            proj.mkdir()
            payload = b"new skill\n"
            manifest_path = root / "manifest.json"
            manifest_path.write_bytes(
                self._manifest_bytes({"skills/allrounder-p1-substrate/SKILL.md": payload})
            )
            argv = [
                "--check",
                "--target",
                "claude",
                "--scope",
                "project",
                "--project-dir",
                str(proj),
                "--manifest-url",
                str(manifest_path),
                "--json",
            ]

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = install_allrounder.main(argv)
            self.assertEqual(rc, 1)
            self.assertEqual(
                json.loads(out.getvalue())["targets"][0]["updated"],
                ["skills/allrounder-p1-substrate/SKILL.md"],
            )
            self.assertFalse((proj / ".claude" / "skills" / "allrounder-p1-substrate" / "SKILL.md").exists())

            local = proj / ".claude" / "skills" / "allrounder-p1-substrate" / "SKILL.md"
            local.parent.mkdir(parents=True)
            local.write_bytes(payload)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = install_allrounder.main(argv)
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out.getvalue())["targets"][0]["updated"], [])

    def test_a10_missing_local_manifest_path_is_a_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing-manifest.json"
            with self.assertRaises(FileNotFoundError) as ctx:
                install_allrounder._default_fetch_bytes(str(missing))
            self.assertIn(str(missing), str(ctx.exception))
            self.assertNotIn("unknown url type", str(ctx.exception))

    def test_a11_copy_install_excludes_pycache(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src" / "allrounder-demo"
            (src / "__pycache__").mkdir(parents=True)
            (src / "SKILL.md").write_bytes(b"# demo\n")
            (src / "tool.py").write_bytes(b"print(1)\n")
            (src / "__pycache__" / "tool.cpython-311.pyc").write_bytes(b"pyc")
            (src / "stale.pyc").write_bytes(b"pyc")
            dst = Path(tmp) / "dest" / "allrounder-demo"

            install_allrounder.install_item(src, dst, "copy", False, False, skills_rel=".claude/skills")

            self.assertTrue((dst / "SKILL.md").is_file())
            self.assertTrue((dst / "tool.py").is_file())
            self.assertFalse((dst / "__pycache__").exists())
            self.assertFalse((dst / "stale.pyc").exists())

    def test_r1_prune_skips_symlinked_skill_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            skills_dest, _cmds_dest, _ext = install_allrounder.target_paths("claude", "project", proj)
            orphan = skills_dest / "allrounder-workflow" / "stale.txt"
            orphan.parent.mkdir(parents=True)
            orphan.write_text("stale\n", encoding="utf-8")
            shared = root / "shared-checkout"
            precious = shared / "sub" / "precious.txt"
            git_config = shared / ".git" / "config"
            precious.parent.mkdir(parents=True)
            git_config.parent.mkdir(parents=True)
            precious.write_text("keep me\n", encoding="utf-8")
            git_config.write_text("[core]\n", encoding="utf-8")
            (skills_dest / "allrounder-other").symlink_to(shared, target_is_directory=True)

            manifest_bytes = self._manifest_bytes({})
            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                prune=True,
                fetch_fn=lambda _url: manifest_bytes,
            )

            self.assertFalse(orphan.exists())
            self.assertTrue(precious.is_file())
            self.assertTrue(git_config.is_file())
            pruned = res["targets"][0]["pruned"]
            self.assertFalse(any("precious.txt" in p or ".git" in p for p in pruned))

    def test_r3_doc_round_trip_converges_when_raw_contains_skills_rel(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "project"
            skills_dest, _cmds_dest, _ext = install_allrounder.target_paths("opencode", "project", proj)
            skills_rel = ".opencode/skills"
            raw = (
                b"Run skills/allrounder-setup/scripts/install-allrounder.py\n"
                b"Then inspect .opencode/skills/allrounder-workflow/bin/allrounder.py\n"
            )
            adapted = install_allrounder._adapt_doc_bytes(raw, "allrounder-update.md", skills_rel)
            self.assertNotEqual(adapted, raw)
            self.assertIn(b".opencode/skills/allrounder-setup", adapted)
            self.assertIn(b".opencode/skills/allrounder-workflow", adapted)
            self.assertEqual(install_allrounder._adapt_doc_bytes(adapted, "allrounder-update.md", skills_rel), adapted)

            local = skills_dest / "allrounder-workflow" / "commands" / "allrounder-update.md"
            local.parent.mkdir(parents=True)
            local.write_bytes(adapted)
            rel = "skills/allrounder-workflow/commands/allrounder-update.md"
            manifest_bytes = self._manifest_bytes({rel: raw})

            for dry_run in (False, False, True):
                res = install_allrounder.run_self_update(
                    targets=["opencode"],
                    scope="project",
                    project_dir=proj,
                    manifest_url="https://example.invalid/manifest.json",
                    dry_run=dry_run,
                    fetch_fn=lambda url: manifest_bytes if url.endswith("manifest.json") else raw,
                )
                self.assertEqual(res["targets"][0]["updated"], [])
                self.assertEqual(res["targets"][0]["unchanged"], 1)
                self.assertEqual(local.read_bytes(), adapted)

    def test_r11_update_writes_every_existing_command_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "project"
            skills_dest, cmds_dest, _ext = install_allrounder.target_paths("claude", "project", proj)
            rel = "skills/allrounder-workflow/commands/allrounder-update.md"
            old, new = b"old command\n", b"new command\n"
            copies = [
                cmds_dest / "allrounder-update.md",
                skills_dest / "allrounder-workflow" / "commands" / "allrounder-update.md",
            ]
            for path in copies:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(old)
            manifest_bytes = self._manifest_bytes({rel: new})

            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                fetch_fn=lambda url: manifest_bytes if url.endswith("manifest.json") else new,
            )

            for path in copies:
                self.assertEqual(path.read_bytes(), new)
            self.assertEqual(res["targets"][0]["updated"], [rel])

    def test_update_reports_symlink_escape_as_clean_cli_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            proj.mkdir()
            skills_dest, _cmds_dest, _ext = install_allrounder.target_paths("claude", "project", proj)
            outside = root / "outside"
            outside.mkdir()
            skills_dest.mkdir(parents=True, exist_ok=True)
            (skills_dest / "allrounder-p1-substrate").symlink_to(outside, target_is_directory=True)
            manifest_path = root / "manifest.json"
            manifest_path.write_bytes(
                self._manifest_bytes({"skills/allrounder-p1-substrate/SKILL.md": b"escaped\n"})
            )

            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                rc = install_allrounder.main(
                    [
                        "--update",
                        "--target",
                        "claude",
                        "--scope",
                        "project",
                        "--project-dir",
                        str(proj),
                        "--manifest-url",
                        str(manifest_path),
                    ]
                )

            self.assertEqual(rc, 2)
            self.assertIn("ERROR: update failed:", stderr.getvalue())
            self.assertIn("escapes install directories", stderr.getvalue())
            self.assertNotIn("Traceback", stderr.getvalue())
            self.assertFalse((outside / "SKILL.md").exists())


MIT_LICENSE_TEXT = "MIT License\n\nCopyright (c) 2026 Example\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\n"
VENDOR_SCRIPT = ROOT / "scripts" / "vendor_upstream.py"


def vendor_upstream_module():
    spec = importlib.util.spec_from_file_location("vendor_upstream", VENDOR_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@unittest.skipUnless(VENDOR_SCRIPT.is_file(), "vendor_upstream.py is not part of this distribution")
class TestVendorUpstreamSnapshot(unittest.TestCase):

    def _workspace(self, root: Path, *, license_text: str | None = MIT_LICENSE_TEXT) -> Path:
        registry = {
            "schema_version": "1.0.0",
            "cadence_days": 30,
            "sources": [
                {
                    "id": 1,
                    "name": "fake",
                    "repo": "acme/fake-repo",
                    "url": "https://github.com/acme/fake-repo",
                    "tier": "tier-1-skills",
                    "last_seen_sha": "aaaa1111",
                    "last_checked": "2026-12-01",
                    "etag": "",
                    "adopted": [
                        {
                            "mechanism": "fake mechanism",
                            "target_phases": ["P3"],
                            "upstream_paths": ["skills/**", "*.md"],
                            "local_files": ["skills/allrounder-p3-spec/SKILL.md"],
                        }
                    ],
                },
                {
                    "id": 2,
                    "name": "external",
                    "repo": "acme/external",
                    "url": "https://github.com/acme/external",
                    "tier": "tier-2-tooling",
                    "last_seen_sha": "bbbb2222",
                    "last_checked": "2026-12-01",
                    "etag": "",
                    "adopted": [{"mechanism": "ext", "target_phases": ["P5"], "upstream_paths": ["src/**"], "local_files": []}],
                },
            ],
        }
        wf = root / "workflows" / "allrounder"
        wf.mkdir(parents=True)
        (wf / "upstream-sources.json").write_text(json.dumps(registry, indent=2) + "\n", encoding="utf-8")

        clone = root / "temp_repos" / "fake-repo"
        (clone / "skills" / "foo").mkdir(parents=True)
        (clone / "skills" / "foo" / "SKILL.md").write_text("---\nname: foo\n---\n", encoding="utf-8")
        (clone / "skills" / "foo" / "asset.png").write_bytes(b"\x89PNG")
        (clone / "package-lock.json").write_text("{}", encoding="utf-8")
        (clone / "tests").mkdir()
        (clone / "tests" / "test_x.py").write_text("x = 1\n", encoding="utf-8")
        (clone / "big.md").write_text("x" * (vendor_upstream_module().MAX_FILE_BYTES + 1), encoding="utf-8")
        (clone / "unrelated.txt").write_text("nope\n", encoding="utf-8")
        if license_text is not None:
            (clone / "LICENSE").write_text(license_text, encoding="utf-8")
        return clone

    def _run(self, root: Path, **kwargs: object) -> int:
        mod = vendor_upstream_module()
        license_gate = kwargs.pop("license_gate", None)
        defaults = {"dry_run": False, "repo_filter": "all", "offline": True, "budget_files": 100, "budget_bytes": 10_000_000}
        defaults.update(kwargs)
        with mock.patch.object(mod, "clone_head", return_value="aaaa1111"):
            if license_gate is None:
                return mod.run(root, **defaults)  # type: ignore[arg-type]
            with mock.patch.object(mod, "LICENSE_GATE_ENFORCED", license_gate):
                return mod.run(root, **defaults)  # type: ignore[arg-type]

    def test_license_gate_skips_unlicensed_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clone = self._workspace(root, license_text=None)
            mod = vendor_upstream_module()
            self._run(root, license_gate=True)
            manifest = json.loads((root / "vendor" / "upstream" / "vendor-manifest.json").read_text(encoding="utf-8"))
            fake = next(e for e in manifest["sources"] if e["repo"] == "acme/fake-repo")
            self.assertEqual(fake["status"], "skipped")
            self.assertIn("license not allowed", fake["skip_reason"])
            self.assertFalse((root / "vendor" / "upstream" / "acme__fake-repo").exists())

            (clone / "LICENSE").write_text(
                "Copyright (c) 2026 X\n\nPortions are under a Commercial License. Content outside is MIT Expat.\n",
                encoding="utf-8",
            )
            self.assertEqual(mod.detect_license((clone / "LICENSE").read_text(encoding="utf-8")), "Mixed")
            self.assertNotIn("Mixed", mod.ALLOWED_LICENSES)

    def test_license_gate_disabled_vendors_unlicensed_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._workspace(root, license_text=None)
            self._run(root)
            manifest = json.loads((root / "vendor" / "upstream" / "vendor-manifest.json").read_text(encoding="utf-8"))
            fake = next(e for e in manifest["sources"] if e["repo"] == "acme/fake-repo")
            self.assertEqual(fake["status"], "vendored")
            self.assertEqual(fake["license"], "None")

    def test_owner_repo_dirname_matches_vendor_upstream(self) -> None:
        if not VENDOR_SCRIPT.is_file():
            self.skipTest("vendor_upstream.py is not part of this distribution")
        mod = vendor_upstream_module()
        import allrounder

        for repo in ("owner/name", "name", "owner/re name!", "é", "owner/naïve", ""):
            self.assertEqual(allrounder._owner_repo_dirname(repo), mod._owner_repo_dirname(repo), repo)

    def test_selection_excludes_binaries_lockfiles_tests_and_oversize(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._workspace(root)
            self._run(root)
            manifest = json.loads((root / "vendor" / "upstream" / "vendor-manifest.json").read_text(encoding="utf-8"))
            fake = next(e for e in manifest["sources"] if e["repo"] == "acme/fake-repo")
            self.assertEqual(fake["status"], "vendored")
            self.assertEqual([f["upstream_path"] for f in fake["files"]], ["skills/foo/SKILL.md"])
            self.assertTrue((root / fake["files"][0]["local_path"]).is_file())
            external = next(e for e in manifest["sources"] if e["repo"] == "acme/external")
            self.assertEqual(external["status"], "skipped")
            self.assertIn("network disabled", external["skip_reason"])

    def test_pattern_parity_with_watch(self) -> None:
        mod = vendor_upstream_module()
        cases = [
            ("skills/a/b.md", "skills/**"),
            ("SKILL.md", "**/SKILL.md"),
            ("a/b/c.py", "*.md"),
            ("src/x/y.py", "src/**"),
            ("docs/x.md", "*.md"),
        ]
        for path, pattern in cases:
            self.assertEqual(mod._pattern_matches(path, pattern), upstream_watch._pattern_matches(path, pattern))

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._workspace(root)
            self._run(root, dry_run=True)
            self.assertFalse((root / "vendor").exists())

    def test_idempotent_and_prunes_deleted_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clone = self._workspace(root)
            self._run(root)
            manifest_path = root / "vendor" / "upstream" / "vendor-manifest.json"
            first = manifest_path.read_bytes()
            self._run(root)
            self.assertEqual(first, manifest_path.read_bytes())

            (clone / "skills" / "foo" / "SKILL.md").unlink()
            (clone / "skills" / "foo" / "extra.md").write_text("extra\n", encoding="utf-8")
            self._run(root)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            fake = next(e for e in manifest["sources"] if e["repo"] == "acme/fake-repo")
            self.assertEqual([f["upstream_path"] for f in fake["files"]], ["skills/foo/extra.md"])
            self.assertFalse((root / "vendor" / "upstream" / "acme__fake-repo" / "skills" / "foo" / "SKILL.md").exists())

    def test_registry_bytes_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._workspace(root)
            registry = root / "workflows" / "allrounder" / "upstream-sources.json"
            before = registry.read_bytes()
            self._run(root)
            self.assertEqual(before, registry.read_bytes())

    def test_repo_dirname_is_path_safe(self) -> None:
        name = vendor_upstream_module()._owner_repo_dirname("../../evil/x")
        self.assertNotIn("/", name)
        self.assertNotIn(name, {".", ".."})

    def test_watch_reports_vendored_update_and_truncation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = {
                "schema_version": "1.0.0",
                "cadence_days": 0,
                "sources": [
                    {
                        "id": 1,
                        "name": "fake",
                        "repo": "acme/fake-repo",
                        "url": "https://github.com/acme/fake-repo",
                        "last_seen_sha": "aaaa1111",
                        "last_checked": "",
                        "adopted": [],
                    }
                ],
            }
            wf = root / "workflows" / "allrounder"
            wf.mkdir(parents=True)
            (wf / "upstream-sources.json").write_text(json.dumps(registry), encoding="utf-8")
            manifest = {
                "schema_version": "1.0.0",
                "generated_at": "2026-12-01T00:00:00+00:00",
                "sources": [
                    {
                        "id": 1,
                        "repo": "acme/fake-repo",
                        "sha": "snap0001",
                        "status": "vendored",
                        "files": [{"upstream_path": "skills/foo/SKILL.md", "local_path": "vendor/upstream/acme__fake-repo/skills/foo/SKILL.md", "blob_sha1": "x"}],
                    }
                ],
            }
            (root / "vendor" / "upstream").mkdir(parents=True)
            (root / "vendor" / "upstream" / "vendor-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            seen_bases: list[str] = []

            def fake_probe(_src: dict) -> dict[str, str]:
                return {"sha": "head0002", "status": "ok"}

            def fake_compare(_src: dict, old: str, _new: str) -> dict:
                seen_bases.append(old)
                return {"status": "ok", "files": ["skills/foo/SKILL.md", "unrelated.py"], "commits": [], "truncated": True}

            report = upstream_watch.run_upstream_check(root, force=True, probe_fn=fake_probe, compare_fn=fake_compare, today=dt.date(2026, 12, 10))
            self.assertEqual(seen_bases[0], "snap0001")
            self.assertEqual(report["summary"]["vendored_updates"], 1)
            hit = next(r for r in report["results"] if r["verdict"] == "VENDORED_UPDATE")
            self.assertEqual(hit["matched"], ["skills/foo/SKILL.md"])
            self.assertTrue(hit["truncated"])
            digest = (wf / "UPSTREAM_DIGEST.md").read_text(encoding="utf-8")
            self.assertIn("Vendored Snapshot Updates", digest)
            self.assertIn("vendor/upstream/acme__fake-repo/skills/foo/SKILL.md", digest)


if __name__ == "__main__":
    unittest.main()
