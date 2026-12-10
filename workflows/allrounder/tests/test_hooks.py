#!/usr/bin/env python3
"""Unit tests for Allrounder hooks and helper scripts (check-careful, session map, md sections, upstream watch)."""

from __future__ import annotations

import importlib.util
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
HOOKS_DIR = ROOT / "skills" / "allrounder-setup" / "scripts" / "hooks"
WORKFLOW_SCRIPTS = ROOT / "skills" / "allrounder-workflow" / "scripts"
WORKFLOW_BIN = ROOT / "skills" / "allrounder-workflow" / "bin"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


check_careful = _load("check_careful", HOOKS_DIR / "check_careful.py")
session_start_map = _load("session_start_map", HOOKS_DIR / "session_start_map.py")
md_section = _load("md_section", WORKFLOW_SCRIPTS / "md_section.py")
upstream_watch = _load("upstream_watch_under_test", WORKFLOW_BIN / "upstream_watch.py")


class CheckCarefulTests(unittest.TestCase):
    def assertBlocked(self, cmd: str) -> None:
        self.assertFalse(check_careful.inspect_command(cmd)["allowed"], cmd)

    def assertAllowed(self, cmd: str) -> None:
        self.assertTrue(check_careful.inspect_command(cmd)["allowed"], cmd)

    def test_rm_recursive_force_variants_blocked(self) -> None:
        for cmd in (
            "rm -fr /",
            'rm -rf "$HOME"',
            "rm -rf /*",
            "rm -rf ~/*",
            "rm -rf $HOME/*",
            "rm --recursive --force /",
            "rm -rf *",
        ):
            self.assertBlocked(cmd)

    def test_rm_scoped_targets_allowed(self) -> None:
        for cmd in ("rm -rf build", "rm -rf ./node_modules", "rm -r -f dist"):
            self.assertAllowed(cmd)

    def test_git_clean_forced_dirs_blocked(self) -> None:
        for cmd in ("git clean -df", "git clean -xdf", "git clean -d -f", "git clean --force --directories"):
            self.assertBlocked(cmd)
        self.assertAllowed("git clean -f")

    def test_git_push_force_with_lease_allowed(self) -> None:
        self.assertAllowed("git push --force-with-lease")
        self.assertBlocked("git push --force")
        self.assertBlocked("git push -f")

    def test_git_push_plus_refspec_is_force(self) -> None:
        self.assertBlocked("git push origin +main:main")
        self.assertBlocked("git push origin +main")
        self.assertAllowed("git push origin main")

    def test_rm_normalized_root_targets_blocked(self) -> None:
        for cmd in ("rm -rf /.", "rm -rf /./", "rm -rf /.."):
            self.assertBlocked(cmd)

    def test_shell_flag_cluster_with_c_inspects_inner_command(self) -> None:
        for cmd in ("bash -lc 'rm -rf /'", "sh -ec 'rm -rf ~'", "zsh -ic 'rm -rf /*'"):
            self.assertBlocked(cmd)
        self.assertAllowed("bash -lc 'rm -rf build'")


class SessionStartMapTests(unittest.TestCase):
    def _run_main(self, argv: list[str] | None) -> str:
        out = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO("")), redirect_stdout(out):
            rc = session_start_map.main(argv)
        self.assertEqual(rc, 0)
        return out.getvalue()

    def test_explicit_root_wins_over_cwd(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "workspace"
            elsewhere = base / "elsewhere"
            root.mkdir()
            elsewhere.mkdir()
            (root / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            cwd = os.getcwd()
            os.chdir(elsewhere)
            try:
                banner = self._run_main([str(root)])
            finally:
                os.chdir(cwd)
            self.assertIn("root=workspace", banner)
            self.assertIn("AGENTS.md: present", banner)

    def test_main_reads_sys_argv_when_argv_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workspace"
            root.mkdir()
            (root / "CONTEXT_LEDGER.md").write_text("# Ledger\n", encoding="utf-8")
            with mock.patch.object(sys, "argv", ["session_start_map.py", str(root)]):
                banner = self._run_main(None)
            self.assertIn("root=workspace", banner)
            self.assertIn("CONTEXT_LEDGER.md: present", banner)


class MdSectionTests(unittest.TestCase):
    def test_heading_inside_fenced_code_is_not_a_boundary(self) -> None:
        text = "\n".join(
            [
                "# Doc",
                "## Usage",
                "```bash",
                "# install deps",
                "pip install demo",
                "```",
                "After fence body.",
                "## Next",
                "next body",
            ]
        )
        section = md_section.extract_section(text, "Usage")
        self.assertIsNotNone(section)
        assert section is not None
        self.assertIn("# install deps", section)
        self.assertIn("After fence body.", section)
        self.assertNotIn("## Next", section)

    def test_tilde_fence_also_hides_headings(self) -> None:
        text = "# Top\n## Usage\n~~~\n# not a heading\n~~~\ntail\n## Next\n"
        section = md_section.extract_section(text, "Usage")
        self.assertIsNotNone(section)
        assert section is not None
        self.assertIn("# not a heading", section)
        self.assertIn("tail", section)
        self.assertNotIn("## Next", section)


class UpstreamWatchErrorTests(unittest.TestCase):
    def test_missing_root_reports_clean_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does-not-exist"
            with self.assertRaises(SystemExit) as ctx, redirect_stderr(io.StringIO()) as err:
                upstream_watch.run_upstream_check(missing, offline=True)
            self.assertNotEqual(ctx.exception.code, 0)
            self.assertIn("workspace root not found", err.getvalue())

    def test_missing_registry_reports_clean_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake_file = str(root / "bin" / "upstream_watch.py")
            with mock.patch.object(upstream_watch, "__file__", fake_file):
                with self.assertRaises(SystemExit) as ctx, redirect_stderr(io.StringIO()) as err:
                    upstream_watch.run_upstream_check(root, offline=True)
            self.assertNotEqual(ctx.exception.code, 0)
            self.assertIn("upstream registry not found", err.getvalue())

    def test_existing_root_with_registry_still_runs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg = root / "skills" / "allrounder-workflow" / "upstream-sources.json"
            reg.parent.mkdir(parents=True)
            reg.write_text('{"sources": []}', encoding="utf-8")
            report = upstream_watch.run_upstream_check(root, offline=True)
            self.assertEqual(report["summary"]["evaluated"], 0)
            self.assertTrue((root / "UPSTREAM_DIGEST.md").is_file())


if __name__ == "__main__":
    unittest.main()
