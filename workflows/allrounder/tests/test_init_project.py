import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[3]
INIT_SCRIPT = REPO_ROOT / "skills" / "allrounder-setup" / "scripts" / "init-project.py"


def _load_init():
    spec = importlib.util.spec_from_file_location("init_project", INIT_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class InitProjectTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = _load_init()

    def test_fresh_init_creates_expected_files_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "package.json").write_text('{"name": "demo"}', encoding="utf-8")

            res1 = self.mod.init_project(proj, with_spec=True)
            self.assertEqual(res1["profile"], "web")
            for rel in (
                ".out-of-scope/",
                ".out-of-scope/README.md",
                "docs/adr/",
                "docs/adr/README.md",
                "GLOSSARY.md",
                "SCOPE.md",
                "CONTEXT_LEDGER.md",
                "SPEC.md",
                "AGENTS.md",
                ".gitignore",
                ".ignore",
                ".agentignore",
            ):
                self.assertIn(rel, res1["created"])
            self.assertTrue((proj / "AGENTS.md").is_file())
            self.assertLess(len((proj / "AGENTS.md").read_text(encoding="utf-8").splitlines()), 200)

            res2 = self.mod.init_project(proj, with_spec=True)
            self.assertEqual(res2["created"], [])
            self.assertEqual(res2["updated"], [])
            self.assertIn("AGENTS.md", res2["unchanged"])
            self.assertIn("CONTEXT_LEDGER.md", res2["unchanged"])
            self.assertIn("SPEC.md", res2["unchanged"])

    def test_updates_existing_agent_and_ignore_files_without_clobbering(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "AGENTS.md").write_text("# Custom Rules\n- Keep my existing rules.\n", encoding="utf-8")
            (proj / "CLAUDE.md").write_text("# Claude Specific\n- Preserve this too.\n", encoding="utf-8")
            (proj / ".gitignore").write_text("custom_build/\n", encoding="utf-8")

            res = self.mod.init_project(proj, profile="ai", target="claude", mode="copy")
            self.assertIn("AGENTS.md", res["updated"])
            self.assertIn("CLAUDE.md", res["updated"])
            self.assertIn(".gitignore", res["updated"])
            self.assertIn("evals/cases/", res["created"])

            agents_text = (proj / "AGENTS.md").read_text(encoding="utf-8")
            claude_text = (proj / "CLAUDE.md").read_text(encoding="utf-8")
            gitignore_text = (proj / ".gitignore").read_text(encoding="utf-8")

            self.assertIn("Keep my existing rules.", agents_text)
            self.assertIn(self.mod.MD_START, agents_text)
            self.assertIn("Preserve this too.", claude_text)
            self.assertIn(self.mod.MD_START, claude_text)
            self.assertIn("custom_build/", gitignore_text)
            self.assertIn(self.mod.HASH_START, gitignore_text)
            self.assertTrue((proj / ".claude" / "skills" / "allrounder-setup" / "SKILL.md").is_file())
            self.assertTrue((proj / ".claude" / "commands" / "allrounder-init.md").is_file())
            copied_skill = (proj / ".claude" / "skills" / "allrounder-workflow" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(".claude/skills/allrounder-workflow/bin/allrounder.py", copied_skill)
            self.assertNotIn("python3 skills/allrounder-workflow/", copied_skill)

    def test_dry_run_makes_no_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            res = self.mod.init_project(proj, dry_run=True)
            self.assertTrue(res["dry_run"])
            self.assertIn("AGENTS.md", res["created"])
            self.assertFalse((proj / "AGENTS.md").exists())
            self.assertFalse((proj / ".out-of-scope").exists())

    def test_interactive_prompts_and_auto_detect_harness(self) -> None:
        inst = self.mod._load_install_module()
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (proj / ".claude").mkdir()
            self.assertEqual(inst.detect_harness(proj, env={}), "claude")
            self.assertEqual(inst.detect_harness(proj, env={"OPENCODE": "1"}), "opencode")

            answers = iter(["", "", "2", "2"])  # default backend, default SPEC=True, auto-detected harness symlink, dry-run
            # Isolate the ambient harness env: the intent here is project-local
            # marker detection (.claude), not whichever harness runs the tests.
            with mock.patch.dict(os.environ, {}, clear=True):
                chosen = self.mod.prompt_interactive_options(proj, input_fn=lambda _: next(answers))
            self.assertEqual(chosen["profile"], "backend")
            self.assertTrue(chosen["with_spec"])
            self.assertEqual(chosen["target"], "claude")
            self.assertEqual(chosen["mode"], "symlink")
            self.assertTrue(chosen["dry_run"])

    def test_init_scans_ecosystem_and_enforces_token_savers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "app"
            fake_home = root / "home"
            proj.mkdir()
            fake_home.mkdir()

            # Fake project external skills (one token-saving, one QA)
            tok_skill = proj / ".claude" / "skills" / "graph-navigator" / "SKILL.md"
            qa_skill = proj / ".claude" / "skills" / "playwright-auditor" / "SKILL.md"
            tok_skill.parent.mkdir(parents=True)
            qa_skill.parent.mkdir(parents=True)
            tok_skill.write_text("---\nname: graph-navigator\ndescription: Query AST index to save tokens\n---\n", encoding="utf-8")
            qa_skill.write_text("---\nname: playwright-auditor\ndescription: Browser UI accessibility check\n---\n", encoding="utf-8")

            # Fake MCP config (token-saving MCP + browser MCP)
            (proj / ".mcp.json").write_text(
                '{"mcpServers":{"agy-fast_fast":{},"jcodemunch":{},"browser_mcp":{}}}',
                encoding="utf-8",
            )

            fake_bins = {
                "rtk": "/usr/bin/rtk",
                "graphify": "/usr/bin/graphify",
                "pytest": "/usr/bin/pytest",
                "plannotator": "/usr/bin/plannotator",
            }
            res = self.mod.init_project(
                proj,
                home=fake_home,
                which_fn=lambda name: fake_bins.get(name),
            )

            self.assertIn("ECOSYSTEM_TOOLS.md", res["created"])
            ts = res["ecosystem"]["strict_token_savers"]
            self.assertIn("rtk", ts["cli"])
            self.assertIn("graphify", ts["cli"])
            self.assertIn("agy-fast_fast", ts["mcp"])
            self.assertIn("jcodemunch", ts["mcp"])
            self.assertIn("graph-navigator", ts["skills"])

            eco_doc = (proj / "ECOSYSTEM_TOOLS.md").read_text(encoding="utf-8")
            self.assertIn("Strict Token-Saving Mandate", eco_doc)
            self.assertIn("playwright-auditor", eco_doc)
            self.assertIn("pytest", eco_doc)
            self.assertIn("plannotator", eco_doc)
            agents_doc = (proj / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("ECOSYSTEM_TOOLS.md", agents_doc)
            self.assertIn("graphify, rtk", agents_doc)

    def test_with_hooks_wires_runtime_hooks_idempotently(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            settings = proj / ".claude" / "settings.json"
            settings.parent.mkdir(parents=True)
            settings.write_text('{"env":{"FOO":"bar"}}\n', encoding="utf-8")

            res1 = self.mod.init_project(proj, with_hooks=True)
            self.assertIn(".claude/settings.json", res1["updated"])
            self.assertIn(".gemini/settings.json", res1["created"])
            data = json.loads(settings.read_text(encoding="utf-8"))
            self.assertEqual(data["env"]["FOO"], "bar")
            self.assertIn("check_careful.py", json.dumps(data["hooks"]["PreToolUse"]))
            self.assertIn("check_freeze.py", json.dumps(data["hooks"]["PreToolUse"]))
            self.assertIn("session_start_map.py", json.dumps(data["hooks"]["SessionStart"]))
            gdata = json.loads((proj / ".gemini" / "settings.json").read_text(encoding="utf-8"))
            self.assertIn("check_careful.py", json.dumps(gdata["hooks"]["BeforeTool"]))

            res2 = self.mod.init_project(proj, with_hooks=True)
            self.assertIn(".claude/settings.json", res2["unchanged"])
            self.assertIn(".gemini/settings.json", res2["unchanged"])

    def test_standalone_installed_plugin_resolves_bundled_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            skills_dir = proj / ".agent" / "skills"
            shutil.copytree(REPO_ROOT / "skills" / "allrounder-setup", skills_dir / "allrounder-setup")
            shutil.copytree(
                REPO_ROOT / "skills" / "allrounder-workflow",
                skills_dir / "allrounder-workflow",
            )
            installed_init = skills_dir / "allrounder-setup" / "scripts" / "init-project.py"
            spec = importlib.util.spec_from_file_location("installed_init_project", installed_init)
            installed_mod = importlib.util.module_from_spec(spec)
            assert spec is not None and spec.loader is not None
            spec.loader.exec_module(installed_mod)

            installed_mod.init_project(proj, with_spec=True)
            ledger_text = (proj / "CONTEXT_LEDGER.md").read_text(encoding="utf-8")
            spec_text = (proj / "SPEC.md").read_text(encoding="utf-8")
            self.assertGreater(len(ledger_text), 100)
            self.assertGreater(len(spec_text), 100)
            self.assertIn("## 1. Problem & Success Outcome", spec_text)
            self.assertIn(".agent/skills/allrounder-workflow/bin/allrounder.py", (proj / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertTrue((proj / "CLAUDE.md").is_file())
            self.assertIn("node_modules/", (proj / ".gitignore").read_text(encoding="utf-8"))
            self.assertIn("dist/", (proj / ".gitignore").read_text(encoding="utf-8"))

    def test_hooks_session_map_and_yaml_scalar_ecosystem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            skill_dir = proj / ".agent" / "skills" / "browser-deep-research"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: browser-deep-research\ndescription: >-\n  Run keyless, token-bounded deep web research.\n---\n",
                encoding="utf-8",
            )
            self.mod.init_project(proj, with_hooks=True, home=proj)
            gdata = json.loads((proj / ".gemini" / "settings.json").read_text(encoding="utf-8"))
            g_dump = json.dumps(gdata["hooks"]["BeforeTool"])
            self.assertIn("run_command", g_dump)
            self.assertIn("edit_file", g_dump)
            self.assertIn("--root", g_dump)

            eco = (proj / "ECOSYSTEM_TOOLS.md").read_text(encoding="utf-8")
            self.assertIn("Run keyless, token-bounded deep web research.", eco)
            self.assertNotIn("STRICT TOKEN-SAVER: Invoke `browser-deep-research`", eco)

            sess_script = REPO_ROOT / "skills" / "allrounder-setup" / "scripts" / "hooks" / "session_start_map.py"
            sess_spec = importlib.util.spec_from_file_location("session_start_map", sess_script)
            sess_mod = importlib.util.module_from_spec(sess_spec)
            assert sess_spec is not None and sess_spec.loader is not None
            sess_spec.loader.exec_module(sess_mod)
            banner = sess_mod.build_session_map(proj)
            self.assertIn("- **Token-Saving CLI Tools:**", banner)


    def test_with_hooks_preserves_unparsable_settings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            settings = proj / ".claude" / "settings.json"
            settings.parent.mkdir(parents=True)
            broken = '{"permissions": {"allow": ["Bash"]},}\n'
            settings.write_text(broken, encoding="utf-8")

            res = self.mod.init_project(proj, with_hooks=True)

            self.assertEqual(settings.read_text(encoding="utf-8"), broken)
            self.assertFalse((proj / ".claude" / "settings.json.bak").exists())
            self.assertTrue(any("invalid JSON" in w for w in res["warnings"]))
            self.assertIn(".gemini/settings.json", res["created"])

    def test_with_hooks_preserves_non_object_settings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            settings = proj / ".claude" / "settings.json"
            settings.parent.mkdir(parents=True)
            original = '["not", "an", "object"]\n'
            settings.write_text(original, encoding="utf-8")

            res = self.mod.init_project(proj, with_hooks=True)

            self.assertEqual(settings.read_text(encoding="utf-8"), original)
            self.assertTrue(any("expected a JSON object" in w for w in res["warnings"]))

    def test_with_hooks_backs_up_settings_before_rewrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            settings = proj / ".claude" / "settings.json"
            settings.parent.mkdir(parents=True)
            original = '{"env": {"FOO": "bar"}}\n'
            settings.write_text(original, encoding="utf-8")

            self.mod.init_project(proj, with_hooks=True)

            backup = proj / ".claude" / "settings.json.bak"
            self.assertTrue(backup.is_file())
            self.assertEqual(backup.read_text(encoding="utf-8"), original)

    def test_agents_md_uses_target_skills_dir_when_pack_is_external(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            res = self.mod.init_project(proj, target="opencode", mode="symlink")

            agents_text = (proj / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn(".opencode/skills/allrounder-workflow/bin/allrounder.py", agents_text)
            self.assertIn(".opencode/skills/allrounder-workflow/SKILL.md", agents_text)
            self.assertNotIn(".agent/skills", agents_text)
            self.assertFalse((proj / ".agent").exists())
            self.assertTrue(any(".opencode/skills" in action for action in res["harness_actions"]))

    def test_agents_md_uses_env_var_when_pack_is_external(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            proj.mkdir()
            self.mod.init_project(proj)
            agents_text = (proj / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("${ALLROUNDER_SKILLS:?set to the installed skills dir}", agents_text)

    def test_managed_block_preserves_content_on_malformed_markers(self) -> None:
        cases = {
            "only start": f"keep\n{self.mod.MD_START}\nstale\nIMPORTANT USER RULE\n",
            "inverted": f"keep\n{self.mod.MD_END}\nmiddle\n{self.mod.MD_START}\nstale\nIMPORTANT USER RULE\n",
        }
        for label, existing in cases.items():
            with self.subTest(label):
                updated, status = self.mod._upsert_managed_block(existing, "BLOCK", self.mod.MD_START, self.mod.MD_END)
                self.assertEqual(status, "skipped")
                self.assertEqual(updated, existing)
                self.assertIn("IMPORTANT USER RULE", updated)
                again, status2 = self.mod._upsert_managed_block(updated, "BLOCK", self.mod.MD_START, self.mod.MD_END)
                self.assertEqual(status2, "skipped")
                self.assertEqual(again, updated)

        existing = f"keep\n{self.mod.MD_END}\ntrailer\n"
        updated, status = self.mod._upsert_managed_block(existing, "BLOCK", self.mod.MD_START, self.mod.MD_END)
        self.assertEqual(status, "updated")
        self.assertEqual(updated.count(self.mod.MD_START), 1)
        self.assertEqual(updated.count(self.mod.MD_END), 1)
        self.assertIn("BLOCK", updated)
        self.assertIn("keep", updated)
        self.assertIn("trailer", updated)
        again, status2 = self.mod._upsert_managed_block(updated, "BLOCK", self.mod.MD_START, self.mod.MD_END)
        self.assertEqual(status2, "unchanged")
        self.assertEqual(again, updated)

    def test_agents_md_with_malformed_block_is_untouched_and_warned(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            original = f"# Rules\n{self.mod.MD_START}\nstale\nIMPORTANT USER RULE\n"
            (proj / "AGENTS.md").write_text(original, encoding="utf-8")

            res = self.mod.init_project(proj, profile="custom")

            self.assertEqual((proj / "AGENTS.md").read_text(encoding="utf-8"), original)
            self.assertIn("AGENTS.md", res["unchanged"])
            self.assertTrue(any("AGENTS.md" in w and "malformed" in w for w in res["warnings"]))

    def test_with_spec_fills_profile_build_gate_and_oracle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            self.mod.init_project(proj, profile="backend", with_spec=True)

            spec = (proj / "SPEC.md").read_text(encoding="utf-8")
            self.assertIn("Strict compiler/typecheck + unit suite + schema compatibility check", spec)
            self.assertIn("Ephemeral DB/container integration", spec)
            self.assertNotIn("<syntax / typecheck / check-gate command>", spec)
            self.assertNotIn("<Playwright A11y / adb test / xcodebuild / IPC / dry-run / 20-case AI eval>", spec)

    def test_scripts_profile_alias_normalizes_to_script(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "deploy.sh").write_text("#!/bin/sh\n", encoding="utf-8")
            self.assertEqual(self.mod.detect_profile(proj), "script")
            res = self.mod.init_project(proj, profile="scripts")
            self.assertEqual(res["profile"], "script")

    def test_game_profile_is_supported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            res = self.mod.init_project(proj, profile="game", with_spec=True)

            self.assertEqual(res["profile"], "game")
            spec = (proj / "SPEC.md").read_text(encoding="utf-8")
            self.assertIn("Headless engine import", spec)
            self.assertIn("Headless physics/FSM/input-response driver", spec)

    def test_target_all_covers_every_supported_harness(self) -> None:
        markers = {
            "antigravity": ".agent/skills",
            "claude": ".claude/skills",
            "codex": ".codex/skills",
            "cursor": ".cursor/skills",
            "deepseek": ".deepseek/skills",
            "devin": ".devin/skills",
            "gemini": ".gemini/skills",
            "hermes": ".hermes/skills",
            "kimi": ".kimi/skills",
            "opencode": ".opencode/skills",
            "windsurf": ".windsurf/skills",
        }
        with tempfile.TemporaryDirectory() as tmp:
            res = self.mod.init_project(Path(tmp), target="all", dry_run=True)
            joined = "\n".join(res["harness_actions"])
            for harness, marker in markers.items():
                self.assertIn(marker, joined, harness)

    def test_with_hooks_skips_unsupported_target_with_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            res = self.mod.init_project(proj, with_hooks=True, target="opencode", dry_run=True)

            self.assertFalse((proj / ".claude").exists())
            self.assertFalse((proj / ".gemini").exists())
            self.assertTrue(any("opencode" in w and "hook" in w.lower() for w in res["warnings"]))

    def test_with_hooks_wires_only_the_requested_harness(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            res = self.mod.init_project(proj, with_hooks=True, target="claude", mode="symlink")

            self.assertIn(".claude/settings.json", res["created"])
            self.assertNotIn(".gemini/settings.json", res["created"])
            self.assertTrue((proj / ".claude" / "settings.json").is_file())
            self.assertFalse((proj / ".gemini" / "settings.json").exists())


    def test_target_auto_without_detectable_harness_warns_and_skips(self) -> None:
        fake_inst = mock.Mock()
        fake_inst.detect_harness.return_value = None
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            with mock.patch.object(self.mod, "_load_install_module", return_value=fake_inst):
                res = self.mod.init_project(proj, target="auto", with_hooks=True)

            self.assertEqual(res["harness_actions"], [])
            self.assertTrue(any("Could not detect an active harness" in w for w in res["warnings"]))
            self.assertTrue(any("undetected harness" in w for w in res["warnings"]))
            self.assertFalse((proj / ".claude" / "settings.json").exists())
            self.assertFalse((proj / ".gemini" / "settings.json").exists())
            self.assertFalse((proj / ".agent").exists())

    def test_interactive_without_detectable_harness_hides_auto_options(self) -> None:
        fake_inst = mock.Mock()
        fake_inst.detect_harness.return_value = None
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            answers = iter(["", "", "2", "1"])  # default profile, SPEC default, all-harnesses copy, apply
            with mock.patch.object(self.mod, "_load_install_module", return_value=fake_inst):
                chosen = self.mod.prompt_interactive_options(proj, input_fn=lambda _: next(answers))

            self.assertEqual(chosen["target"], "all")
            self.assertEqual(chosen["mode"], "copy")
            self.assertFalse(chosen["dry_run"])


if __name__ == "__main__":
    unittest.main()
