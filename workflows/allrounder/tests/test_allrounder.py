#!/usr/bin/env python3
"""Unit and CLI integration tests for the Allrounder Workflow CLI."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "bin" / "allrounder.py"
sys.path.insert(0, str(ROOT / "bin"))

import allrounder  # noqa: E402

IMPL = sys.modules.get("_allrounder_impl", allrounder)
GIT = shutil.which("git")


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


class TestAllrounderDefectFixes(unittest.TestCase):
    def test_nonexistent_root_fails_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = allrounder.run_check_gate(Path(tmp) / "no-such-dir")
            self.assertFalse(out["passed"])
            self.assertIn("ROOT_INVALID", out["failure_codes"])
            self.assertIn("not a directory", "\n".join(out["errors"]))

    def test_cli_reports_missing_sibling_module(self) -> None:
        """A missing sibling module exits with actionable remediation (#6)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir = root / ".opencode" / "skills" / "allrounder-workflow" / "bin"
            bin_dir.mkdir(parents=True)
            shutil.copy2(Path(IMPL.__file__).resolve(), bin_dir / "allrounder.py")
            res = subprocess.run(
                [sys.executable, str(bin_dir / "allrounder.py"), "--help"],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("pack is incomplete", res.stderr)
            self.assertIn("upstream_watch", res.stderr)

    def test_scaffold_writes_gitignore_and_git_hint(self) -> None:
        """Scaffold ships a real .gitignore and hints at git init for Lane 2 (#4)."""
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "proj"
            out = allrounder.run_scaffold(dest, lane=0, target="script")
            gitignore = (dest / ".gitignore").read_text(encoding="utf-8")
            self.assertIn("workflow-run/", gitignore)
            self.assertIn("verify/", gitignore)
            self.assertIn("node_modules/", gitignore)
            self.assertIn(".env", gitignore)
            self.assertTrue(any("git init" in w for w in out["warnings"]))
            _git(dest, "init", "-q")
            out2 = allrounder.run_scaffold(dest, lane=0, target="script", force=True)
            self.assertEqual([w for w in out2["warnings"] if "git init" in w], [])

    def test_optional_capability_not_reported_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = allrounder.run_doctor(Path(tmp))
        summary = out["capabilities"]["summary"]
        self.assertNotIn("qmd", summary["absent"])
        if not shutil.which("qmd"):
            self.assertIn("qmd", summary["optional"])

    def test_cli_help_works_in_installed_layout(self) -> None:
        """The CLI must not depend on scripts/vendor_upstream.py being present."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir = root / ".opencode" / "skills" / "allrounder-workflow" / "bin"
            bin_dir.mkdir(parents=True)
            src_bin = Path(IMPL.__file__).resolve().parent
            for name in ("allrounder.py", "upstream_watch.py"):
                shutil.copy2(src_bin / name, bin_dir / name)
            res = subprocess.run(
                [sys.executable, str(bin_dir / "allrounder.py"), "--help"],
                cwd=root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr[-800:])

    def test_scaffold_substitutes_agents_template_vars(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "proj"
            allrounder.run_scaffold(dest, lane=0, target="script")
            text = (dest / "AGENTS.md").read_text(encoding="utf-8")
            self.assertNotIn("{{SKILLS_ROOT}}", text)
            self.assertNotIn("{{ALLROUNDER_CLI}}", text)
            self.assertNotIn("{{ALLROUNDER_DOC}}", text)
            env_root = "${ALLROUNDER_SKILLS:?set to the installed skills dir}"
            self.assertIn(f"{env_root}/allrounder-workflow/bin/allrounder.py", text)
            self.assertIn(f"{env_root}/allrounder-workflow/SKILL.md", text)

            installed = Path(tmp) / "installed"
            fake_skills = installed / ".opencode" / "skills"
            with mock.patch.object(IMPL, "INVOKED_SKILLS_DIR", fake_skills):
                allrounder.run_scaffold(installed, lane=0, target="script")
            installed_text = (installed / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn(".opencode/skills/allrounder-workflow/bin/allrounder.py", installed_text)
            self.assertIn(".opencode/skills/allrounder-workflow/SKILL.md", installed_text)

            with mock.patch.object(IMPL, "INVOKED_SKILLS_DIR", dest):
                allrounder.run_scaffold(dest, lane=0, target="script", force=True)
            dot_text = (dest / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("allrounder-workflow/bin/allrounder.py", dot_text)
            self.assertNotIn("./allrounder-workflow", dot_text)

    def test_lane0_non_git_skips_overflow_with_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in range(6):
                (root / f"f{i}.py").write_text(f"x = {i}\n", encoding="utf-8")
            out = allrounder.run_check_gate(root, lane=0)
            self.assertTrue(out["passed"], msg=str(out))
            self.assertNotIn("LANE0_OVERFLOW", out["failure_codes"])
            self.assertTrue(any("skipped" in w for w in out["warnings"]))

    def test_skill_pack_integrity_in_installed_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill_wf = root / ".opencode" / "skills" / "allrounder-workflow"
            cmd_dir = skill_wf / "commands"
            cmd_dir.mkdir(parents=True)
            (cmd_dir / "README.md").write_text("# Commands\n/demo\n", encoding="utf-8")
            (cmd_dir / "demo.md").write_text("# Demo\n", encoding="utf-8")
            (root / ".opencode" / "skills" / "release-manifest.json").write_text('{"files":{}}', encoding="utf-8")
            (skill_wf / "upstream-sources.json").write_text(
                json.dumps(
                    {
                        "sources": [
                            {
                                "id": 7,
                                "adopted": [
                                    {
                                        "local_files": [
                                            "skills/missing.md",
                                            "workflows/allrounder/templates/SPEC.template.md",
                                        ]
                                    }
                                ],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            with mock.patch.object(IMPL, "WORKFLOW_ROOT", skill_wf):
                errors = allrounder._audit_skill_pack_integrity(root)
            joined = "\n".join(errors)
            self.assertIn("demo.md: missing matching .toml", joined)
            self.assertIn("missing entry for skills/allrounder-workflow/commands/demo.md", joined)
            self.assertIn("missing local_file skills/missing.md", joined)
            self.assertNotIn("SPEC.template.md", joined)

    def test_manifest_sha_checked_only_in_source_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rel = "skills/allrounder-workflow/commands/demo.md"
            manifest = {"files": {rel: {"sha256": "0" * 64}}}
            installed_wf = root / ".opencode" / "skills" / "allrounder-workflow"
            (installed_wf / "commands").mkdir(parents=True)
            (installed_wf / "commands" / "demo.md").write_text("# Demo\n", encoding="utf-8")
            (root / ".opencode" / "skills" / "release-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            with mock.patch.object(IMPL, "WORKFLOW_ROOT", installed_wf):
                installed_errors = allrounder._audit_skill_pack_integrity(root)
            self.assertFalse(any("stale SHA-256" in e for e in installed_errors), installed_errors)

            source_wf = root / "skills" / "allrounder-workflow"
            (source_wf / "commands").mkdir(parents=True)
            (source_wf / "commands" / "demo.md").write_text("# Demo\n", encoding="utf-8")
            (root / "skills" / "release-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            (root / "workflows" / "allrounder").mkdir(parents=True)
            with mock.patch.object(IMPL, "WORKFLOW_ROOT", source_wf):
                source_errors = allrounder._audit_skill_pack_integrity(root)
            self.assertTrue(any("stale SHA-256" in e for e in source_errors), source_errors)

    def test_missing_git_degrades_to_non_git_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with mock.patch.object(allrounder.shutil, "which", return_value=None):
                doctor = allrounder.run_doctor(root)
                fp = allrounder._compute_workspace_fingerprint(root)
                receipt = allrounder._resolve_receipt_path(root)
            self.assertFalse(doctor["git"]["is_repo"])
            self.assertEqual(fp["vcs"], "none")
            self.assertIn("allrounder-proofs", receipt.as_posix())

    def test_prove_run_user_errors_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            escape = subprocess.run(
                [sys.executable, str(BIN), "prove-run", "--root", str(root), "--cwd", "..", "--", "echo", "hi"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(escape.returncode, 2)
            self.assertIn("must stay inside", escape.stderr)
            missing = subprocess.run(
                [sys.executable, str(BIN), "prove-run", "--root", str(root), "--", "definitely-not-a-real-executable-xyz"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(missing.returncode, 2)
            self.assertIn("prove-run:", missing.stderr)

    def test_receipt_command_is_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            secret = "sk-ant-" + "a1" * 12
            out = allrounder.run_prove_run(root, ["python3", "-c", f"print('{secret}')"], lane=1)
            receipt_path = Path(out["receipt_path"])
            try:
                receipt_text = receipt_path.read_text(encoding="utf-8")
            finally:
                receipt_path.unlink(missing_ok=True)
            self.assertNotIn(secret, receipt_text)
            self.assertIn("[REDACTED]", receipt_text)

    def test_non_object_receipt_json_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipt_path = allrounder._resolve_receipt_path(root)
            receipt_path.parent.mkdir(parents=True, exist_ok=True)
            receipt_path.write_text("[]\n", encoding="utf-8")
            try:
                gate = allrounder.run_check_gate(root, lane=1)
            finally:
                receipt_path.unlink(missing_ok=True)
            self.assertFalse(gate["passed"])
            self.assertEqual(gate["receipt_status"], "stale")

    def test_prove_run_tolerates_non_object_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipt_path = allrounder._resolve_receipt_path(root)
            receipt_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                for bad_receipt in ("[]\n", '{"fingerprint": [], "checks": 3}\n'):
                    receipt_path.write_text(bad_receipt, encoding="utf-8")
                    out = allrounder.run_prove_run(root, ["python3", "-c", "print('ok')"], lane=1)
                    self.assertEqual(out["exit_code"], 0)
            finally:
                receipt_path.unlink(missing_ok=True)

    def test_corrupt_pack_json_is_reported_as_gate_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills").mkdir()
            (root / "skills" / "release-manifest.json").write_text("{not json", encoding="utf-8")
            wf = root / "workflows" / "allrounder"
            wf.mkdir(parents=True)
            (wf / "upstream-sources.json").write_text("[bad", encoding="utf-8")
            gate = allrounder.run_check_gate(root)
            joined = "\n".join(gate["errors"])
            self.assertIn("release-manifest.json: invalid JSON", joined)
            self.assertIn("upstream-sources.json: invalid JSON", joined)

    def test_wrong_shape_pack_json_does_not_crash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cmd_dir = root / "skills" / "allrounder-workflow" / "commands"
            cmd_dir.mkdir(parents=True)
            (cmd_dir / "demo.md").write_text("# Demo\n", encoding="utf-8")
            (root / "skills" / "release-manifest.json").write_text(
                json.dumps({"files": {"skills/allrounder-workflow/commands/demo.md": "not-an-entry"}}), encoding="utf-8"
            )
            wf = root / "workflows" / "allrounder"
            wf.mkdir(parents=True)
            (wf / "upstream-sources.json").write_text(
                json.dumps({"sources": [1, {"id": 2, "adopted": [{"local_files": [3, "skills/missing.md"]}]}]}),
                encoding="utf-8",
            )
            errors = allrounder._audit_skill_pack_integrity(root)
            self.assertIn("missing local_file skills/missing.md", "\n".join(errors))

    def test_verify_ledger_preserves_preamble_and_contains_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            ledger_dir = root / "verify"
            ledger_dir.mkdir()
            ledger = ledger_dir / "ledger.tsv"
            ledger.write_text(
                "# verification ledger\n"
                "# generated by hand\n"
                "\n"
                "id\tfile\tsha256\tproperty\tstatus\n"
                "malformed row without tabs\n"
                "p1\tapp.py\toutdated00000000\tinvariant\tstale\n"
                "p2\t../../etc/hostname\toutdated00000000\tescape\tstale\n",
                encoding="utf-8",
            )
            res = allrounder.run_verify_ledger(root)
            self.assertFalse(res["passed"])
            self.assertEqual(res["stale"], ["p1"])
            self.assertEqual(res["outside"], ["p2"])

            allrounder.run_verify_ledger(root, sync=True)
            synced = ledger.read_text(encoding="utf-8").splitlines()
            self.assertIn("# verification ledger", synced)
            self.assertIn("# generated by hand", synced)
            self.assertIn("malformed row without tabs", synced)
            self.assertIn("id\tfile\tsha256\tproperty\tstatus", synced)
            self.assertIn("p2\t../../etc/hostname\toutdated00000000\tescape\toutside", synced)
            self.assertTrue(any(line.startswith("p1\tapp.py\t") and line.endswith("\tverified") for line in synced))

    def test_verify_ledger_from_artifacts_materializes_tsv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "workflow-run").mkdir()
            (root / "workflow-run" / "P1-substrate.md").write_text("# P1\n", encoding="utf-8")
            (root / "CONTEXT_LEDGER.md").write_text(
                "# Ledger\n\n## 7. Phase Artifact Registry\n"
                "| Phase | Artifact Path | Status |\n|-------|---------------|--------|\n"
                "| P1 | workflow-run/P1-substrate.md | PASS |\n"
                "| P2 | workflow-run/P2-triage.md | PASS |\n",
                encoding="utf-8",
            )
            res = allrounder.run_verify_ledger(root, from_artifacts=True, sync=True)
            tsv = root / "verify" / "ledger.tsv"
            self.assertTrue(tsv.is_file())
            lines = tsv.read_text(encoding="utf-8").splitlines()
            self.assertIn("id\tfile\tsha256\tproperty\tstatus", lines)
            self.assertTrue(any(ln.startswith("P1\tworkflow-run/P1-substrate.md\t") and ln.endswith("\tverified") for ln in lines))
            self.assertTrue(any(ln.startswith("P2\tworkflow-run/P2-triage.md\t") and ln.endswith("\tmissing") for ln in lines))
            self.assertEqual(res["missing"], ["P2"])
            gate = allrounder.run_check_gate(root, strict_ledger=True)
            self.assertNotIn("verify/ledger.tsv not found", "\n".join(gate["warnings"]))

    def test_proxy_only_heuristic_keeps_legitimate_commands(self) -> None:
        self.assertFalse(allrounder._is_proxy_only_command("echo building && make test"))
        self.assertFalse(allrounder._is_proxy_only_command("python3 -m unittest workflows/allrounder/tests/test_allrounder.py"))
        self.assertTrue(allrounder._is_proxy_only_command("python3 allrounder.py check-gate --root ."))
        self.assertTrue(allrounder._is_proxy_only_command("echo hello"))
        self.assertTrue(allrounder._is_proxy_only_command('python3 -c "print(1)"'))

    def test_prove_run_without_fcntl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok.py").write_text("assert True\n", encoding="utf-8")
            with mock.patch.object(IMPL, "fcntl", None):
                out = allrounder.run_prove_run(root, ["python3", "ok.py"], lane=1)
            Path(out["receipt_path"]).unlink(missing_ok=True)
            self.assertEqual(out["exit_code"], 0)


@unittest.skipUnless(GIT, "git is required for VCS tests")
class TestAllrounderVcsDefectFixes(unittest.TestCase):
    def _init_repo(self, path: Path) -> None:
        _git(path, "init", "-q")
        _git(path, "config", "user.email", "test@example.com")
        _git(path, "config", "user.name", "Test")

    def test_check_diff_covers_staged_deleted_and_non_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)
            target = repo / "test_sample.py"
            target.write_text("assert True\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-qm", "init")

            target.write_text("# @ts-ignore\nassert True\n", encoding="utf-8")
            _git(repo, "add", "test_sample.py")
            staged = allrounder.run_check_gate(repo, check_diff=True)
            self.assertFalse(staged["passed"])
            self.assertIn("added suppression", "\n".join(staged["errors"]))

            _git(repo, "reset", "-q")
            unstaged = allrounder.run_check_gate(repo, check_diff=True)
            self.assertFalse(unstaged["passed"])
            self.assertIn("added suppression", "\n".join(unstaged["errors"]))

            _git(repo, "checkout", "--", "test_sample.py")
            target.unlink()
            _git(repo, "add", "-A")
            deleted = allrounder.run_check_gate(repo, check_diff=True)
            self.assertFalse(deleted["passed"])
            self.assertIn("removed test assertion", "\n".join(deleted["errors"]))

            with tempfile.TemporaryDirectory() as nogit:
                outside = allrounder.run_check_gate(Path(nogit), check_diff=True)
                self.assertFalse(outside["passed"])
                self.assertIn("git diff HEAD failed", "\n".join(outside["errors"]))

    def test_untracked_subdirectory_file_is_fingerprinted_and_counted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)
            sub = repo / "sub"
            sub.mkdir()
            (repo / "tracked.txt").write_text("x\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-qm", "init")

            new = sub / "new.txt"
            new.write_text("a\n", encoding="utf-8")
            first = allrounder._compute_workspace_fingerprint(sub)
            new.write_text("b\n", encoding="utf-8")
            second = allrounder._compute_workspace_fingerprint(sub)
            self.assertNotEqual(first["tree_digest"], second["tree_digest"])

            touched, changed_lines = allrounder._lane0_diff_stats(sub, second)
            self.assertIn("sub/new.txt", touched)
            self.assertEqual(changed_lines, 1)

    def test_unborn_head_check_diff_and_lane0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-q")
            _git(repo, "config", "user.email", "test@example.com")
            _git(repo, "config", "user.name", "Test")

            (repo / "app.ts").write_text("// @ts-ignore\nconst x: number = 'y';\n", encoding="utf-8")
            _git(repo, "add", "app.ts")
            gate = allrounder.run_check_gate(repo, check_diff=True)
            joined = "\n".join(gate["errors"])
            self.assertNotIn("git diff HEAD failed", joined)
            self.assertIn("added suppression", joined)

            for i in range(6):
                (repo / f"f{i}.py").write_text("x = 1\n" * 50, encoding="utf-8")
            _git(repo, "add", ".")
            lane0 = allrounder.run_check_gate(repo, lane=0)
            self.assertIn("LANE0_OVERFLOW", lane0["failure_codes"])

    def test_receipt_staleness_in_repo_subdirectory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)
            sub = repo / "sub"
            sub.mkdir()
            (sub / "app.py").write_text("x = 1\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-qm", "init")

            proof = allrounder.run_prove_run(sub, ["python3", "-c", "import sys; sys.exit(0)"], lane=1)
            self.assertEqual(proof["exit_code"], 0)
            self.assertEqual(proof["fingerprint"].get("unreadable"), [])

            (sub / "app.py").write_text("x = 2\n", encoding="utf-8")
            gate = allrounder.run_check_gate(sub, lane=1)
            self.assertFalse(gate["passed"])
            self.assertIn("RECEIPT_STALE", gate["failure_codes"])

    def test_receipt_recorded_on_dirty_tree_is_stale_after_revert(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)
            target = repo / "test_app.py"
            target.write_text("assert False\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-qm", "init")

            target.write_text("assert True\n", encoding="utf-8")
            proof = allrounder.run_prove_run(repo, ["python3", "test_app.py"], lane=1)
            self.assertEqual(proof["exit_code"], 0)

            _git(repo, "checkout", "--", "test_app.py")
            gate = allrounder.run_check_gate(repo, lane=1)
            self.assertFalse(gate["passed"])
            self.assertIn("RECEIPT_STALE", gate["failure_codes"])

    def test_lane0_git_still_flags_overflow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)
            for i in range(3):
                (repo / f"f{i}.py").write_text("x = 0\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-qm", "init")
            for i in range(3):
                (repo / f"f{i}.py").write_text("x = 1\n", encoding="utf-8")
            gate = allrounder.run_check_gate(repo, lane=0)
            self.assertIn("LANE0_OVERFLOW", gate["failure_codes"])

    def test_git_fingerprint_hashes_large_changed_file_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._init_repo(repo)
            big = repo / "big.bin"
            size = 2 * 1024 * 1024 + 32
            big.write_bytes(b"a" * size)
            _git(repo, "add", ".")
            _git(repo, "commit", "-qm", "init")

            big.write_bytes(b"b" * size)
            first = allrounder._compute_workspace_fingerprint(repo)
            big.write_bytes(b"c" * size)
            second = allrounder._compute_workspace_fingerprint(repo)
            self.assertNotEqual(first["tree_digest"], second["tree_digest"])


class TestAllrounderClassify(unittest.TestCase):
    def test_routes_small_script_to_lane_0(self) -> None:
        res = allrounder.classify_task(
            "Write a small bash script to rotate logs",
            files=1,
            lines=40,
        )
        self.assertEqual(res["lane"], 0)
        self.assertFalse(res["spec_required"])
        self.assertEqual([p["id"] for p in res["profiles"]], ["script"])

    def test_routes_standard_single_surface_to_lane_1(self) -> None:
        res = allrounder.classify_task(
            "Add pagination controls to the product table in React",
            files=4,
            lines=180,
        )
        self.assertEqual(res["lane"], 1)
        self.assertFalse(res["spec_required"])
        self.assertEqual(res["profiles"][0]["id"], "web")

    def test_routes_cross_platform_app_to_lane_2(self) -> None:
        res = allrounder.classify_task(
            "Build shared OAuth authentication across Android, macOS, and backend API",
            multi_component=True,
        )
        self.assertEqual(res["lane"], 2)
        self.assertTrue(res["spec_required"])
        ids = {p["id"] for p in res["profiles"]}
        self.assertTrue({"android", "macos", "backend"}.issubset(ids))

    def test_routes_ai_eval_task_to_lane_3(self) -> None:
        res = allrounder.classify_task(
            "Optimize RAG retriever and build an MCP server eval harness",
        )
        self.assertEqual(res["lane"], 3)
        self.assertTrue(res["spec_required"])
        self.assertEqual(res["profiles"][0]["id"], "ai")

    def test_detect_repo_profiles_on_temp_android_and_desktop_repos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "build.gradle.kts").write_text("", encoding="utf-8")
            (t / "package.json").write_text(json.dumps({"devDependencies": {"electron": "30.0.0"}}), encoding="utf-8")
            detected = allrounder.detect_repo_profiles(t)
            self.assertIn("android", detected)
            self.assertIn("desktop", detected)


class TestAllrounderScaffoldAndGate(unittest.TestCase):
    def test_scaffold_respects_lane_and_no_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            out1 = allrounder.run_scaffold(dest, lane=0, target="script")
            self.assertFalse((dest / "SPEC.md").exists())
            self.assertIn("AGENTS.md", out1["created"])
            self.assertIn("CONTEXT_LEDGER.md", out1["created"])

            (dest / "AGENTS.md").write_text("custom rules\n", encoding="utf-8")
            out2 = allrounder.run_scaffold(dest, lane=2, target="macos")
            self.assertIn("AGENTS.md", out2["skipped"])
            self.assertIn("SPEC.md", out2["created"])
            self.assertEqual((dest / "AGENTS.md").read_text(encoding="utf-8"), "custom rules\n")
            self.assertTrue((dest / "SPEC.md").exists())

            gate = allrounder.run_check_gate(dest, strict_ledger=True)
            self.assertTrue(gate["passed"], msg=str(gate))

    def test_check_gate_blocks_stubs_secrets_and_bad_skill_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            allrounder.run_scaffold(repo, lane=2, target="backend")
            bad_py = repo / "app.py"
            bad_py.write_text("# " + "TO" + "DO: finish parser\nx = 1\n", encoding="utf-8")
            bad_swift = repo / "ViewModel.swift"
            bad_swift.write_text("// " + "FIX" + "ME: wire keychain\n", encoding="utf-8")
            skill_dir = repo / "skills" / "demo-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: wrong-name\nallowed-tools: [read_file, edit_file]\n---\n",
                encoding="utf-8",
            )
            gate = allrounder.run_check_gate(repo, strict_ledger=True)
            self.assertFalse(gate["passed"])
            joined = "\n".join(gate["errors"])
            self.assertIn("app.py:1: forbidden stub", joined)
            self.assertIn("ViewModel.swift:1: forbidden stub", joined)
            self.assertIn("name 'wrong-name' != directory 'demo-skill'", joined)
            self.assertIn("allowed-tools must be a space-separated string", joined)

    def test_cli_invocation_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(BIN), "classify", "--task", "Build Windows WPF desktop installer", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["profiles"][0]["id"], "desktop")
        self.assertIn(payload["lane"], (0, 1, 2, 3))
        self.assertGreaterEqual(len(payload["active_phases"]), 4)

    def test_phases_command_reports_nine_inclusive_phases(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(BIN), "phases", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["total_phases"], 9)
        self.assertEqual([p["id"] for p in payload["phases"]], list(range(1, 10)))
        lane0 = allrounder.classify_task("Small bash script", files=1, lines=20)
        lane2 = allrounder.classify_task("Cross-platform auth migration", multi_component=True)
        self.assertEqual(len(lane0["active_phases"]), 6)
        self.assertEqual(len(lane2["active_phases"]), 9)

    def test_verify_ledger_detects_stale_and_syncs_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "app.py"
            src.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            ledger_dir = root / "verify"
            ledger_dir.mkdir()
            ledger = ledger_dir / "ledger.tsv"
            ledger.write_text("id\tfile\tsha256\tproperty\tstatus\np1\tapp.py\toutdated00000000\tinvariant\tstale\n", encoding="utf-8")

            stale_res = allrounder.run_verify_ledger(root)
            self.assertFalse(stale_res["passed"])
            self.assertEqual(stale_res["stale"], ["p1"])

            sync_res = allrounder.run_verify_ledger(root, sync=True)
            self.assertTrue(sync_res["passed"])
            self.assertEqual(sync_res["entries"][0]["status"], "verified")

            src.write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
            after_edit = allrounder.run_verify_ledger(root)
            self.assertFalse(after_edit["passed"])
            self.assertEqual(after_edit["stale"], ["p1"])

    def test_check_gate_catches_pack_and_manifest_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cmd_dir = root / "skills" / "allrounder-workflow" / "commands"
            cmd_dir.mkdir(parents=True)
            (cmd_dir / "README.md").write_text("# Commands\n", encoding="utf-8")
            (cmd_dir / "allrounder-demo.md").write_text("# Demo\n", encoding="utf-8")
            (root / "skills" / "release-manifest.json").write_text('{"files":{}}', encoding="utf-8")
            wf = root / "workflows" / "allrounder"
            wf.mkdir(parents=True)
            (wf / "upstream-sources.json").write_text(
                '{"sources":[{"id":99,"adopted":[{"local_files":["skills/missing.md"]}]}]}',
                encoding="utf-8",
            )
            skill_wf = root / "skills" / "allrounder-workflow"
            (skill_wf / "upstream-sources.json").write_text('{"sources":[]}', encoding="utf-8")
            gate = allrounder.run_check_gate(root)
            self.assertFalse(gate["passed"])
            joined = "\n".join(gate["errors"])
            self.assertIn("missing matching .toml", joined)
            self.assertIn("missing /allrounder-demo", joined)
            self.assertIn("missing entry for skills/allrounder-workflow/commands/allrounder-demo.md", joined)
            self.assertIn("missing local_file skills/missing.md", joined)
            self.assertIn("mirror drift: workflows/allrounder/upstream-sources.json != skills/allrounder-workflow/upstream-sources.json", joined)

    def test_greenfield_classify_and_declared_profile_detection(self) -> None:
        res = allrounder.classify_task("Build a Habit Tracker web app")
        self.assertEqual(res["lane"], 2)
        self.assertTrue(res["spec_required"])

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "package.json").write_text('{"name":"demo","version":"1.0.0"}', encoding="utf-8")
            (proj / "AGENTS.md").write_text("- **Target Profile:** `web`\n", encoding="utf-8")
            profiles = allrounder.detect_repo_profiles(proj)
            self.assertIn("web", profiles)
            self.assertNotIn("backend", profiles)

    def test_prove_run_redaction_lane0_and_receipt_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "README.md").write_text("# Doc\n", encoding="utf-8")
            # Bare check-gate remains backward-compatible
            bare = allrounder.run_check_gate(proj)
            self.assertTrue(bare["passed"])

            # Lane 0 doc-only <= 2 files passes without receipt
            l0_ok = allrounder.run_check_gate(proj, lane=0)
            self.assertTrue(l0_ok["passed"])

            # Lane 1 without receipt fails with RECEIPT_MISSING
            l1_miss = allrounder.run_check_gate(proj, lane=1)
            self.assertFalse(l1_miss["passed"])
            self.assertIn("RECEIPT_MISSING", l1_miss["failure_codes"])

            # Proxy-only command fails RECEIPT_PROXY_ONLY
            allrounder.run_prove_run(proj, ["python3", "-c", "print('14 passed')"], lane=1)
            l1_proxy = allrounder.run_check_gate(proj, lane=1)
            self.assertFalse(l1_proxy["passed"])
            self.assertIn("RECEIPT_PROXY_ONLY", l1_proxy["failure_codes"])

            # Failing real command -> RECEIPT_NONZERO_EXIT, then passing re-run replaces it
            (proj / "test_ok.py").write_text("assert True\n", encoding="utf-8")
            # Add to git so fingerprint doesn't change between runs
            subprocess.run(["git", "add", "test_ok.py"], cwd=proj, capture_output=True)
            subprocess.run(["git", "commit", "-m", "add test_ok"], cwd=proj, capture_output=True)
            bad = allrounder.run_prove_run(proj, ["python3", "-m", "unittest", "nonexistent_mod"], lane=1)
            self.assertNotEqual(bad["exit_code"], 0)
            l1_bad = allrounder.run_check_gate(proj, lane=1)
            self.assertIn("RECEIPT_NONZERO_EXIT", l1_bad["failure_codes"])

            # Redaction + passing re-run
            good = allrounder.run_prove_run(proj, ["python3", "-m", "py_compile", "test_ok.py"], lane=1)
            self.assertEqual(good["exit_code"], 0)
            # Commit the state after good run so fingerprint matches
            subprocess.run(["git", "add", "test_ok.py"], cwd=proj, capture_output=True)
            subprocess.run(["git", "commit", "-m", "test_ok after good"], cwd=proj, capture_output=True)
            # Run same command again (replaces previous entry in receipt)
            good2 = allrounder.run_prove_run(proj, ["python3", "-m", "py_compile", "test_ok.py"], lane=1)
            self.assertEqual(good2["exit_code"], 0)
            l1_ok = allrounder.run_check_gate(proj, lane=1)
            self.assertTrue(l1_ok["passed"], l1_ok["errors"])

            # Dirty edit invalidates receipt -> RECEIPT_STALE
            (proj / "test_ok.py").write_text("assert True\n# v3\n", encoding="utf-8")
            l1_stale = allrounder.run_check_gate(proj, lane=1)
            self.assertFalse(l1_stale["passed"])
            self.assertIn("RECEIPT_STALE", l1_stale["failure_codes"])

            # Redaction helper scrubs secrets
            red = allrounder._redact_text("Authorization: Bearer secret_token_12345\nAPI_KEY=supersecret\n")
            self.assertNotIn("secret_token_12345", red)
            self.assertNotIn("supersecret", red)


class TestArtifactNaming(unittest.TestCase):
    """Canonical artifact resolution for check-gate --artifact (#7)."""

    FIXTURES = ROOT / "tests" / "fixtures"
    REPO = ROOT.parent.parent

    def _write(self, root: Path, name: str, content: str) -> None:
        (root / "workflow-run").mkdir(exist_ok=True)
        (root / "workflow-run" / name).write_text(content, encoding="utf-8")

    def test_auxiliary_artifact_not_validated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "P1-substrate.md", (self.FIXTURES / "P1-substrate.md").read_text(encoding="utf-8"))
            self._write(root, "P1-capabilities.md", "not a phase artifact")
            out = allrounder.run_check_gate(root, artifact=True, phase="P1")
            artifact_errors = [e for e in out["errors"] if "P1-" in e]
            self.assertEqual(artifact_errors, [])

    def test_auxiliary_only_reports_missing_canonical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root, "P1-capabilities.md", "not a phase artifact")
            out = allrounder.run_check_gate(root, artifact=True, phase="P1")
            joined = "\n".join(out["errors"])
            self.assertIn("ARTIFACT_MISSING", out["failure_codes"])
            self.assertIn("expected workflow-run/P1-substrate.md", joined)
            self.assertIn("found auxiliary: P1-capabilities.md", joined)

    def test_invalid_phase_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = allrounder.run_check_gate(Path(tmp), artifact=True, phase="P10")
            self.assertIn("ARTIFACT_INVALID", out["failure_codes"])

    def test_all_phase_mode_accepts_subset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("P1-substrate.md", "P5-execute.md"):
                self._write(root, name, (self.FIXTURES / name).read_text(encoding="utf-8"))
            out = allrounder.run_check_gate(root, artifact=True)
            self.assertNotIn("ARTIFACT_MISSING", out["failure_codes"])

    def test_documented_artifact_names_are_canonical_or_auxiliary(self) -> None:
        import re

        skill_md = self.REPO / "skills" / "allrounder-workflow" / "SKILL.md"
        templates = self.REPO / "skills" / "allrounder-workflow" / "templates"
        if not skill_md.is_file():
            self.skipTest("allrounder-workflow skill not present in this distribution")
        slugs = {f"P{item['id']}": item["slug"] for item in allrounder.PHASES}
        auxiliary = {"capabilities.md", "state.json", "tickets.json"}
        pattern = re.compile(r"workflow-run/(P\d+)-([A-Za-z0-9_-]+)(\.md|\.json)")
        offenders = []
        for doc in [skill_md, *sorted(templates.glob("*.template.md"))]:
            for i, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
                for match in pattern.finditer(line):
                    phase, tail, ext = match.groups()
                    name = f"{tail}{ext}"
                    canonical = f"{slugs.get(phase)}.md"
                    if ext == ".md" and name != canonical and name not in auxiliary:
                        offenders.append(f"{doc.name}:{i}: {match.group(0)}")
                    elif ext != ".md" and name not in auxiliary:
                        offenders.append(f"{doc.name}:{i}: {match.group(0)}")
        self.assertEqual(offenders, [])


class TestPartialResultPolicy(unittest.TestCase):
    """PARTIAL Result handling in check-gate --artifact (#12)."""

    def _artifact(self, rows: list[str], *, status: str = "PASS", risk: bool = True) -> str:
        risk_row = "| AR1 | fallback oracle | test | 2026-12-31 |" if risk else ""
        return (
            "# P6 · Verify\n"
            f"- Status: {status}\n"
            "- Round: 1/5\n"
            "## Exit criteria\n"
            "| # | Criterion | Result | Oracle | Evidence |\n"
            "|---|---|---|---|---|\n"
            + "\n".join(rows) + "\n\n"
            "## Evidence\n- command output\n"
            "## Findings\n"
            "| ID | Severity | File:line | Issue | Disposition | Fix |\n"
            "|---|---|---|---|---|---|\n"
            "## Accepted risks\n"
            "| ID | Rationale | Approver | Expiry |\n"
            "|---|---|---|---|\n"
            + (risk_row + "\n" if risk_row else "")
            + "\n## Ledger delta\n"
            "### Modified Files\n- a\n### Active Modules\n- b\n### Active Errors\n- c\n"
            "### Architectural Invariants\n- d\n### Pending Tasks\n- e\n### Operational Constraints\n- f\n"
            "## Next-phase inputs\n- g\n"
        )

    def _gate(self, rows: list[str], **kwargs: object) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "workflow-run").mkdir()
            (root / "workflow-run" / "P6-verify.md").write_text(self._artifact(rows, **kwargs), encoding="utf-8")  # type: ignore[arg-type]
            return allrounder.run_check_gate(root, artifact=True, phase="P6")

    def test_partial_with_accepted_risk_passes(self) -> None:
        out = self._gate(["| 1 | c | PARTIAL | static | e |"])
        joined = "\n".join(out["errors"])
        self.assertNotIn("requires Result=PARTIAL", joined)
        self.assertNotIn("Status=PASS but", joined)
        self.assertNotIn("PARTIAL_RELEASE_BLOCKED", out["failure_codes"])

    def test_partial_without_risk_blocks_release(self) -> None:
        out = self._gate(["| 1 | c | PARTIAL | static | e |"], risk=False)
        self.assertIn("PARTIAL_RELEASE_BLOCKED", out["failure_codes"])

    def test_fallback_oracle_cannot_pass(self) -> None:
        out = self._gate(["| 1 | c | PASS | static | e |"])
        self.assertIn("requires Result=PARTIAL", "\n".join(out["errors"]))

    def test_invalid_result_rejected(self) -> None:
        out = self._gate(["| 1 | c | GREEN | static | e |"])
        self.assertIn("invalid Result 'GREEN'", "\n".join(out["errors"]))

    def test_prove_oracle_note_keeps_row_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "workflow-run").mkdir()
            (root / "workflow-run" / "P6-verify.md").write_text(
                self._artifact(["| 1 | c | PARTIAL | static | e |"]), encoding="utf-8"
            )
            rc = allrounder.main([
                "prove-oracle", "--root", str(root), "--phase", "P6", "--oracle", "static",
                "--command", f"{sys.executable} -c pass",
            ])
            self.assertEqual(rc, 0)
            self.assertEqual(allrounder._validate_artifact(root, "P6"), [])

    def test_malformed_row_rejected(self) -> None:
        out = self._gate(["| 1 | c | PASS |"])
        self.assertIn("malformed exit criteria row", "\n".join(out["errors"]))

    def _gate_with_finding(self, disposition: str) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "workflow-run").mkdir()
            text = self._artifact(["| 1 | c | PARTIAL | real | e |"])
            row = f"| F1 | major | app.py:1 | issue text | {disposition} | done |\n"
            text = text.replace("|---|---|---|---|---|---|\n", "|---|---|---|---|---|---|\n" + row, 1)
            (root / "workflow-run" / "P6-verify.md").write_text(text, encoding="utf-8")
            return allrounder.run_check_gate(root, artifact=True, phase="P6")

    def test_fixed_disposition_read_from_header(self) -> None:
        out = self._gate_with_finding("fixed")
        self.assertNotIn("open blocker/major", "\n".join(out["errors"]))

    def test_deferred_disposition_still_blocks_pass(self) -> None:
        out = self._gate_with_finding("deferred")
        self.assertIn("open blocker/major", "\n".join(out["errors"]))


class TestReceiptExcludes(unittest.TestCase):
    """Proof receipts stay valid across orchestrator-owned doc edits (#15)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q")
        (self.repo / "app.py").write_text("assert True\n", encoding="utf-8")
        (self.repo / "CONTEXT_LEDGER.md").write_text("# Ledger\n", encoding="utf-8")
        (self.repo / "SPEC.md").write_text("# Spec\n", encoding="utf-8")
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "SPEC-notes.md").write_text("# Notes\n", encoding="utf-8")
        (self.repo / "my file.md").write_text("# Space\n", encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-qm", "init")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _prove(self) -> None:
        res = allrounder.run_prove_run(self.repo, [sys.executable, "-m", "py_compile", "app.py"], lane=1)
        self.assertEqual(res["exit_code"], 0)

    def _codes(self, root: Path | None = None) -> list[str]:
        return allrounder.run_check_gate(root or self.repo, lane=1)["failure_codes"]

    def test_ledger_and_spec_edits_keep_receipt(self) -> None:
        self._prove()
        (self.repo / "CONTEXT_LEDGER.md").write_text("# Ledger v2\n", encoding="utf-8")
        (self.repo / "SPEC.md").write_text("# Spec v2\n", encoding="utf-8")
        self.assertNotIn("RECEIPT_STALE", self._codes())

    def test_app_edit_stales_receipt(self) -> None:
        self._prove()
        (self.repo / "app.py").write_text("assert True  # v2\n", encoding="utf-8")
        self.assertIn("RECEIPT_STALE", self._codes())

    def test_nested_and_special_names_are_not_excluded(self) -> None:
        self._prove()
        (self.repo / "docs" / "SPEC-notes.md").write_text("# Notes v2\n", encoding="utf-8")
        self.assertIn("RECEIPT_STALE", self._codes())
        self._prove()
        (self.repo / "my file.md").write_text("# Space v2\n", encoding="utf-8")
        self.assertIn("RECEIPT_STALE", self._codes())

    def test_verify_ledger_does_not_stale_receipt(self) -> None:
        self._prove()
        (self.repo / "verify").mkdir()
        (self.repo / "verify" / "ledger.tsv").write_text("id\tfile\tsha256\tproperty\tstatus\n", encoding="utf-8")
        self.assertNotIn("RECEIPT_STALE", self._codes())

    def test_freeze_toggle_keeps_receipt(self) -> None:
        self._prove()
        (self.repo / ".allrounder-freeze").write_text("", encoding="utf-8")
        self.assertNotIn("RECEIPT_STALE", self._codes())

    def test_rename_mixed_paths_still_stale(self) -> None:
        self._prove()
        _git(self.repo, "mv", "SPEC.md", "spec_moved.py")
        self.assertIn("RECEIPT_STALE", self._codes())

    def test_subdirectory_root_still_excludes_ledger(self) -> None:
        sub = self.repo / "sub"
        sub.mkdir()
        (sub / "worker.py").write_text("assert True\n", encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-qm", "sub")
        res = allrounder.run_prove_run(sub, [sys.executable, "-m", "py_compile", "worker.py"], lane=1)
        self.assertEqual(res["exit_code"], 0)
        (self.repo / "CONTEXT_LEDGER.md").write_text("# Ledger v3\n", encoding="utf-8")
        self.assertNotIn("RECEIPT_STALE", self._codes(sub))
        (sub / "worker.py").write_text("assert True  # v2\n", encoding="utf-8")
        self.assertIn("RECEIPT_STALE", self._codes(sub))


class TestProveOracle(unittest.TestCase):
    """prove-oracle defers the artifact write and matches the Oracle column exactly (#8)."""

    def test_missing_artifact_runs_command_and_defers_write(self) -> None:
        import contextlib
        import io

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                rc = allrounder.main([
                    "prove-oracle", "--root", str(root), "--phase", "P6", "--oracle", "static",
                    "--command", f"{sys.executable} -c pass",
                ])
            self.assertEqual(rc, 0)
            self.assertIn("oracle result not recorded", err.getvalue())
            self.assertFalse((root / "workflow-run").exists())

    def test_rewrites_only_exact_oracle_row(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "workflow-run").mkdir()
            art = root / "workflow-run" / "P6-verify.md"
            art.write_text(
                "# P6\n## Exit criteria\n| # | Criterion | Result | Oracle | Evidence |\n|---|---|---|---|---|\n"
                "| 1 | static check mentioned in criterion | PARTIAL | real | e1 |\n"
                "| 2 | other | PARTIAL | static | e2 |\n",
                encoding="utf-8",
            )
            rc = allrounder.main([
                "prove-oracle", "--root", str(root), "--phase", "P6", "--oracle", "static",
                "--command", f"{sys.executable} -c pass",
            ])
            self.assertEqual(rc, 0)
            rows = [ln for ln in art.read_text(encoding="utf-8").splitlines() if ln.startswith(("| 1 ", "| 2 "))]
            self.assertNotIn("prove-oracle", rows[0])
            self.assertIn("prove-oracle rc=0", rows[1])
            self.assertEqual(len(rows[1].split("|")[1:-1]), 5)


class TestTranspilerFidelityVerification(unittest.TestCase):
    """Tests for Build-Time Transpiler Fidelity Verification (check-gate --verify-transpiler-fidelity)."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        # Create minimal vendor manifest
        self.vendor_dir = self.root / "vendor" / "upstream"
        self.vendor_dir.mkdir(parents=True)
        self.manifest_path = self.root / "vendor" / "upstream" / "vendor-manifest.json"
        self.manifest = {
            "schema_version": "1.0.0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "sources": [
                {
                    "id": 1,
                    "repo": "test/owner-repo",
                    "sha": "a" * 40,
                    "vendored_at": "2026-12-12",
                    "license": "MIT",
                    "status": "vendored",
                    "skip_reason": None,
                    "files": [
                        {"upstream_path": "skills/TEST.md", "local_path": "vendor/upstream/test__owner-repo/skills/TEST.md", "blob_sha1": "b" * 40}
                    ],
                    "transpiler_output_hash": "",
                    "last_verified_at": "",
                    "source_files": [
                        {"upstream_path": "skills/TEST.md", "vendor_path": "vendor/upstream/test__owner-repo/skills/TEST.md", "blob_sha1": "b" * 40}
                    ]
                }
            ]
        }
        self.manifest_path = self.root / "vendor" / "upstream" / "vendor-manifest.json"
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")

        # Create build/compiled/ artifact with correct semantic_hash
        self.build_root = self.root / "build" / "compiled" / "test__owner-repo" / "01-test"
        self.build_root.mkdir(parents=True)
        self.component_md = self.build_root / "component.md"
        self.component_md.write_text(
            "---\n"
            "name: test-owner-repo-01-test\n"
            "kind: transpiled-upstream-component\n"
            "origin_repo: test/owner-repo\n"
            "origin_sha: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n"
            "origin_source: vendor\n"
            "license: MIT\n"
            "mechanism: Test mechanism\n"
            "target_phases: [P1, P2]\n"
            "component: 01-test\n"
            "source_sha: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\n"
            "source_path: vendor/upstream/test__owner-repo/skills/TEST.md\n"
            "transpiled_at: 2026-12-12T10:00:00+00:00\n"
            "semantic_hash: sha256:test_hash_123\n"
            "contract_version: 1.0\n"
            "source_files:\n"
            "  - upstream_path: skills/TEST.md\n"
            "    vendor_path: vendor/upstream/test__owner-repo/skills/TEST.md\n"
            "    blob_sha1: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\n"
            "distilled_files:\n"
            "  - local_path: skills/test/SKILL.md\n"
            "    content_sha256: sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc\n"
            "---\n"
            "# Test mechanism\n\nTranspiled from `test/owner-repo` at `aaaaaaaa` (vendor, MIT).\n\n## Intended product targets\n\n- `skills/test/SKILL.md`\n\n## Upstream components\n\n### `skills/TEST.md`\n\n```text\nTest content\n```\n\n## Source Locations (Reference Plane)\n\nThe original source files are available at the pinned SHA in the vendor snapshot:\n\n- `vendor/upstream/test__owner-repo/skills/TEST.md`\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_semantic_hash_determinism(self) -> None:
        """Test that semantic hash computation is deterministic."""
        from scripts.build_skills import compute_semantic_hash
        
        extracted = {
            "mechanism": "Test mechanism",
            "target_phases": ["P1", "P2"],
            "local_files": ["skills/test/SKILL.md"],
            "excerpt_signatures": {
                "vendor/upstream/test__owner-repo/skills/TEST.md": "sha256:abc123"
            }
        }
        
        hash1 = compute_semantic_hash(extracted)
        hash2 = compute_semantic_hash(extracted)
        self.assertEqual(hash1, hash2)
        self.assertTrue(hash1.startswith("sha256:"))
        self.assertEqual(len(hash1), 71)  # "sha256:" + 64 hex chars

    def test_gate_pass_when_artifact_matches_manifest(self) -> None:
        """Test gate PASS when artifact semantic_hash matches manifest."""
        # Update manifest with matching hash
        self.manifest["sources"][0]["transpiler_output_hash"] = "sha256:test_hash_123"
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=False)
        self.assertTrue(out["passed"], msg=str(out))
        self.assertNotIn("TRANSPILER_FIDELITY_FAILED", out["failure_codes"])

    def test_verify_transpiler_fidelity_resolves_manifest_repo_dirname(self) -> None:
        """The manifest repo dirname resolves via the inlined helper."""
        self.manifest["sources"][0]["transpiler_output_hash"] = "sha256:test_hash_123"
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=False)
        messages = "\n".join(out.get("warnings", []) + out.get("errors", []))
        self.assertNotIn("no matching manifest entry", messages)

    def test_gate_fail_on_semantic_hash_mismatch(self) -> None:
        """Test gate FAIL with field-level diff on semantic hash mismatch."""
        self.manifest["sources"][0]["transpiler_output_hash"] = "sha256:wrong_hash_456"
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=False)
        self.assertFalse(out["passed"])
        self.assertIn("TRANSPILER_FIDELITY_FAILED", out["failure_codes"])
        # Check for field-level diff in errors
        joined = "\n".join(out["errors"])
        self.assertIn("semantic_hash mismatch", joined)

    def test_gate_stale_transpiled_at(self) -> None:
        """Test gate STALE when transpiled_at exceeds threshold."""
        # Update component.md with old transpiled_at
        old_date = "2020-01-01T10:00:00+00:00"
        content = self.component_md.read_text(encoding="utf-8")
        content = content.replace("2026-12-12T10:00:00+00:00", old_date)
        self.component_md.write_text(content, encoding="utf-8")
        
        self.manifest["sources"][0]["transpiler_output_hash"] = "sha256:test_hash_123"
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=False, max_staleness_days=7)
        self.assertFalse(out["passed"])
        joined = "\n".join(out["warnings"])
        self.assertIn("transpiled_at is", joined)

    def test_gate_contract_version_mismatch(self) -> None:
        """Test gate CONTRACT_VERSION_MISMATCH."""
        self.manifest["sources"][0]["transpiler_output_hash"] = "sha256:test_hash_123"
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=False, contract_version="2.0")
        self.assertFalse(out["passed"])
        joined = "\n".join(out["errors"])
        self.assertIn("contract_version mismatch", "\n".join(out["errors"]))

    def test_migration_legacy_requires_source_tree(self) -> None:
        """Test that migration requires source tree."""
        # Create a legacy component.md without semantic_hash
        legacy_build = self.root / "build" / "compiled" / "legacy__repo" / "01-test"
        legacy_build.mkdir(parents=True)
        (legacy_build / "component.md").write_text(
            "---\nname: legacy-repo-01-test\nkind: transpiled-upstream-component\n"
            "origin_repo: legacy/repo\norigin_sha: dddddddddddddddddddddddddddddddddddddddd\n"
            "origin_source: vendor\nlicense: MIT\nmechanism: Legacy\n"
            "target_phases: [P1]\ncomponent: 01-test\n---\n# Legacy\n",
            encoding="utf-8"
        )
        
        # Run migration dry-run
        from scripts.build_skills import _migrate_legacy_component
        result = IMPL._migrate_legacy_component(
            self.root,
            self.root / "build" / "compiled" / "legacy__repo" / "01-test" / "component.md",
            {"sources": []},
            {},
            apply=False
        )
        self.assertEqual(result["status"], "needs_source_tree")

    def test_backward_compat_legacy_artifacts(self) -> None:
        """Test backward compat with legacy artifacts (no semantic_hash)."""
        # Create component without semantic_hash
        legacy_build = self.root / "build" / "compiled" / "legacy__repo" / "01-test"
        legacy_build.mkdir(parents=True)
        (legacy_build / "component.md").write_text(
            "---\nname: legacy-repo-01-test\nkind: transpiled-upstream-component\n"
            "origin_repo: legacy/repo\norigin_sha: dddddddddddddddddddddddddddddddddddddddd\n"
            "origin_source: vendor\nlicense: MIT\nmechanism: Legacy\n"
            "target_phases: [P1]\ncomponent: 01-test\n---\n# Legacy\n",
            encoding="utf-8"
        )
        
        # Without strict mode, should warn but not fail
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=False)
        # Should have warnings about missing fields but not fail
        self.assertTrue(any("missing required frontmatter field" in e for e in out["warnings"]))
        
        # With strict mode, should fail
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=True)
        self.assertFalse(out["passed"])
        self.assertIn("TRANSPILER_FIDELITY_FAILED", out["failure_codes"])

    def test_allow_list_skips_verification(self) -> None:
        """Test that allow_list skips verification for specific components."""
        self.manifest["sources"][0]["transpiler_output_hash"] = "sha256:wrong_hash"
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")
        
        # Component ID is "01-test" (from component.md frontmatter)
        out = IMPL.run_check_gate(self.root, verify_transpiler_fidelity=True, strict=False, allow_list=["01-test"])
        self.assertTrue(out["passed"])
        self.assertTrue(any("skipped via allow-list" in w for w in out["warnings"]))

if __name__ == "__main__":
    unittest.main()
