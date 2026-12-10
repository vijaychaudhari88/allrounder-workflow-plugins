#!/usr/bin/env python3
"""Unit tests for the Allrounder ecosystem scanner."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SCAN_SCRIPT = REPO_ROOT / "skills" / "allrounder-setup" / "scripts" / "scan_ecosystem.py"


def _load_scan():
    spec = importlib.util.spec_from_file_location("scan_ecosystem", SCAN_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class ScanEcosystemTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = _load_scan()

    def test_nested_servers_block_is_unwrapped_in_mcp_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / ".mcp.json").write_text(
                json.dumps({"mcp": {"servers": {"jcodemunch": {}, "qmd": {}}}}),
                encoding="utf-8",
            )
            names = [m["name"] for m in self.mod.scan_mcp_servers(proj, home=proj / "home")]
            self.assertIn("jcodemunch", names)
            self.assertIn("qmd", names)
            self.assertNotIn("servers", names)

    def test_direct_mcp_servers_block_still_yields_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / ".mcp.json").write_text(
                json.dumps({"mcpServers": {"browser_mcp": {}, "terminal_mcp": {}}}),
                encoding="utf-8",
            )
            names = [m["name"] for m in self.mod.scan_mcp_servers(proj, home=proj / "home")]
            self.assertIn("browser_mcp", names)
            self.assertIn("terminal_mcp", names)

    def test_unconfigured_mcp_schema_dir_is_not_reported_as_server(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            mcp_dir = home / ".gemini" / "antigravity-cli" / "mcp"
            (mcp_dir / "configured-server").mkdir(parents=True)
            (mcp_dir / "stale-tool-group").mkdir()
            (home / ".gemini" / "antigravity-cli" / "mcp_config.json").write_text(
                json.dumps({"mcpServers": {"configured-server": {}}}),
                encoding="utf-8",
            )
            names = [m["name"] for m in self.mod.scan_mcp_servers(root / "proj", home=home)]
            self.assertIn("configured-server", names)
            self.assertNotIn("stale-tool-group", names)

    def test_empty_mcp_config_does_not_report_schema_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            mcp_dir = home / ".gemini" / "antigravity-cli" / "mcp"
            (mcp_dir / "stale-tool-group").mkdir(parents=True)
            (home / ".gemini" / "antigravity-cli" / "mcp_config.json").write_text(
                json.dumps({"mcpServers": {}}), encoding="utf-8"
            )
            names = [m["name"] for m in self.mod.scan_mcp_servers(root / "proj", home=home)]
            self.assertNotIn("stale-tool-group", names)

    def test_absent_mcp_config_falls_back_to_schema_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            (home / ".gemini" / "antigravity-cli" / "mcp" / "configured-server").mkdir(parents=True)
            names = [m["name"] for m in self.mod.scan_mcp_servers(root / "proj", home=home)]
            self.assertIn("configured-server", names)

    def test_skill_keyword_matching_respects_word_boundaries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / "skills"
            (skills / "fast-edit").mkdir(parents=True)
            (skills / "fast-edit" / "SKILL.md").write_text(
                "---\nname: fast-edit\ndescription: Fast file editing\n---\n",
                encoding="utf-8",
            )
            (skills / "ast-index").mkdir()
            (skills / "ast-index" / "SKILL.md").write_text(
                "---\nname: ast-index\ndescription: AST index for code navigation\n---\n",
                encoding="utf-8",
            )
            found = {
                s["name"]: s
                for s in self.mod.scan_installed_skills(
                    root / "proj", home=root / "home", extra_skill_dirs=[skills]
                )
            }
            self.assertFalse(found["fast-edit"]["token_saving"])
            self.assertTrue(found["ast-index"]["token_saving"])


if __name__ == "__main__":
    unittest.main()
