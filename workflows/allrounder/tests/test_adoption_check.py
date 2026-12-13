#!/usr/bin/env python3
"""Unit tests for the adoption-protocol consistency gate (scripts/adoption_check.py)."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "adoption_check.py"

spec = importlib.util.spec_from_file_location("adoption_check", SCRIPT)
if spec is None or spec.loader is None:
    raise ImportError(f"cannot load {SCRIPT}")
adoption_check = importlib.util.module_from_spec(spec)
sys.modules["adoption_check"] = adoption_check
spec.loader.exec_module(adoption_check)

DERIVED = [
    f"skills/allrounder-p{i}-{suffix}/SKILL.md" for i, suffix in (
        (1, "substrate"), (2, "triage"), (3, "spec"), (4, "architect"), (5, "execute"),
        (6, "verify"), (7, "review"), (8, "security"), (9, "release"),
    )
] + ["skills/allrounder-setup/SKILL.md", "skills/token-economy/SKILL.md"]

SOURCE_FILE = "vendor/upstream/owner__repo/SKILL.md"


def build_fixture(root: Path) -> dict:
    payload = b"# upstream skill\n"
    source_sha = "a" * 40
    registry = {
        "schema_version": "1.0.0",
        "cadence_days": 30,
        "sources": [
            {
                "id": 1, "name": "repo", "repo": "owner/repo", "url": "https://github.com/owner/repo",
                "tier": "tier-1-skills", "last_seen_sha": source_sha,
                "adopted": [{
                    "mechanism": "example mechanism", "target_phases": ["P3", "P5"],
                    "upstream_paths": ["SKILL.md"], "local_files": ["skills/allrounder-p3-spec/SKILL.md"],
                }],
            },
            {
                "id": 2, "name": "closed", "repo": "owner/closed", "url": "https://github.com/owner/closed",
                "tier": "tier-2-misc", "last_seen_sha": "b" * 40, "adopted": [],
            },
        ],
    }
    for rel in adoption_check.REGISTRIES:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(registry), encoding="utf-8")

    vendor_file = root / SOURCE_FILE
    vendor_file.parent.mkdir(parents=True, exist_ok=True)
    vendor_file.write_bytes(payload)
    (vendor_file.parent / "LICENSE").write_text("MIT", encoding="utf-8")

    manifest = {
        "schema_version": "1.0.0",
        "sources": [
            {
                "id": 1, "repo": "owner/repo", "sha": source_sha, "baseline_sha": source_sha, "license": "MIT",
                "status": "vendored", "skip_reason": None,
                "files": [{"upstream_path": "SKILL.md", "local_path": SOURCE_FILE,
                           "blob_sha1": adoption_check.git_blob_sha1(payload)}],
            },
            {
                "id": 2, "repo": "owner/closed", "sha": "b" * 40, "license": "None",
                "status": "skipped", "skip_reason": "license not allowed: None", "files": [],
            },
        ],
    }
    manifest_path = root / adoption_check.MANIFEST
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    (root / adoption_check.NOTICE).write_text("## owner/repo (MIT)\n", encoding="utf-8")

    for rel in DERIVED:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        body = "# skill\n\n## Sources and References (Vendor Provenance)\n" if rel in DERIVED else "# skill\n"
        path.write_text(body, encoding="utf-8")

    record = root / adoption_check.RECORDS_DIR / "001-repo.md"
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(
        "# Adoption Record\n\n## S0 Intake\n## S1 Screen\n## S2 Fit\n\n"
        "## Decision\n`DISTILL`\n\n## S7 Evidence\n## S8 Ship and Rollback\n",
        encoding="utf-8",
    )
    return registry


class AdoptionCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.registry = build_fixture(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def codes(self) -> list[str]:
        return [f["code"] for f in adoption_check.collect(self.root)]

    def test_clean_fixture_has_no_errors(self) -> None:
        self.assertEqual([f for f in adoption_check.collect(self.root) if f["level"] == "ERROR"], [])

    def test_mirror_drift_detected(self) -> None:
        self.registry["sources"][0]["last_seen_sha"] = "c" * 40
        mirror = adoption_check.REGISTRIES[1]
        (self.root / mirror).write_text(json.dumps(self.registry), encoding="utf-8")
        self.assertIn("MIRROR_DRIFT", self.codes())

    def test_blob_mismatch_detected(self) -> None:
        (self.root / SOURCE_FILE).write_bytes(b"tampered\n")
        self.assertIn("SNAPSHOT_BLOB_MISMATCH", self.codes())

    def test_skipped_source_requires_reason(self) -> None:
        manifest_path = self.root / adoption_check.MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["sources"][1]["skip_reason"] = ""
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertIn("SKIP_REASON_MISSING", self.codes())

    def test_non_allowlisted_vendored_license_reported(self) -> None:
        manifest_path = self.root / adoption_check.MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["sources"][0]["license"] = "GPL-3.0"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        # Gate disabled (default): visible NOTE, not an error
        levels = {f["level"] for f in adoption_check.collect(self.root) if f["code"] == "LICENSE_NOT_ALLOWED"}
        self.assertEqual(levels, {"NOTE"})
        # Gate enforced: hard error
        with mock.patch.object(adoption_check, "LICENSE_GATE_ENFORCED", True):
            levels = {f["level"] for f in adoption_check.collect(self.root) if f["code"] == "LICENSE_NOT_ALLOWED"}
        self.assertEqual(levels, {"ERROR"})

    def test_missing_local_file_detected(self) -> None:
        (self.root / "skills/allrounder-p3-spec/SKILL.md").unlink()
        self.assertIn("LOCAL_FILE_MISSING", self.codes())

    def test_attribution_required_in_derived_skills(self) -> None:
        path = self.root / "skills/allrounder-p6-verify/SKILL.md"
        path.write_text("# skill\n", encoding="utf-8")
        self.assertIn("ATTRIBUTION_MISSING", self.codes())

    def test_state_matches_baseline_no_finding(self) -> None:
        # R == S == B: consistent, nothing emitted
        self.assertNotIn("SNAPSHOT_AHEAD_OF_BASELINE", self.codes())
        self.assertNotIn("SNAPSHOT_BEHIND_BASELINE", self.codes())
        self.assertNotIn("SNAPSHOT_MISMATCH", self.codes())

    def test_state_behind_baseline_warn(self) -> None:
        # S == B, R != B: registry advanced since snapshot -> WARN
        manifest_path = self.root / adoption_check.MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["sources"][0]["sha"] = "a" * 40  # matches baseline
        manifest["sources"][0]["baseline_sha"] = "a" * 40
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        registry_path = adoption_check.REGISTRIES[0]
        registry = json.loads((self.root / registry_path).read_text(encoding="utf-8"))
        registry["sources"][0]["last_seen_sha"] = "c" * 40  # advanced baseline
        for rel in adoption_check.REGISTRIES:
            (self.root / rel).write_text(json.dumps(registry), encoding="utf-8")
        self.assertIn("SNAPSHOT_BEHIND_BASELINE", self.codes())

    def test_state_ahead_of_baseline_error(self) -> None:
        # R == B, S != B: snapshot newer than baseline -> ERROR
        manifest_path = self.root / adoption_check.MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["sources"][0]["sha"] = "d" * 40
        manifest["sources"][0]["baseline_sha"] = "a" * 40
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertIn("SNAPSHOT_AHEAD_OF_BASELINE", self.codes())

    def test_state_mismatch_error(self) -> None:
        # all three differ -> ERROR
        manifest_path = self.root / adoption_check.MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["sources"][0]["sha"] = "d" * 40
        manifest["sources"][0]["baseline_sha"] = "c" * 40
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertIn("SNAPSHOT_MISMATCH", self.codes())

    def test_strict_exits_one_on_error(self) -> None:
        # An ERROR state fails both plain and strict runs; a WARN state fails
        # only under --strict.
        manifest_path = self.root / adoption_check.MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["sources"][0]["sha"] = "d" * 40
        manifest["sources"][0]["baseline_sha"] = "a" * 40
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(adoption_check.main(["--root", str(self.root), "--strict"]), 1)

        # WARN-only state: plain run passes, strict run fails.
        manifest["sources"][0]["sha"] = "a" * 40
        manifest["sources"][0]["baseline_sha"] = "a" * 40
        registry_path = adoption_check.REGISTRIES[0]
        registry = json.loads((self.root / registry_path).read_text(encoding="utf-8"))
        registry["sources"][0]["last_seen_sha"] = "c" * 40
        for rel in adoption_check.REGISTRIES:
            (self.root / rel).write_text(json.dumps(registry), encoding="utf-8")
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(adoption_check.main(["--root", str(self.root)]), 0)
        self.assertEqual(adoption_check.main(["--root", str(self.root), "--strict"]), 1)


if __name__ == "__main__":
    unittest.main()
