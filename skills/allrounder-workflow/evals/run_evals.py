#!/usr/bin/env python3
"""Offline skill routing, harness pack, and guardrail hook eval runner."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BIN_DIR = ROOT / "skills" / "allrounder-workflow" / "bin"
HOOKS_DIR = ROOT / "skills" / "allrounder-setup" / "scripts" / "hooks"
CASES_PATH = Path(__file__).resolve().parent / "trigger-cases.json"

if str(BIN_DIR) not in sys.path:
    sys.path.insert(0, str(BIN_DIR))
import allrounder  # noqa: E402

_CC_SPEC = importlib.util.spec_from_file_location("check_careful", HOOKS_DIR / "check_careful.py")
assert _CC_SPEC is not None and _CC_SPEC.loader is not None
check_careful = importlib.util.module_from_spec(_CC_SPEC)
_CC_SPEC.loader.exec_module(check_careful)

_CF_SPEC = importlib.util.spec_from_file_location("check_freeze", HOOKS_DIR / "check_freeze.py")
assert _CF_SPEC is not None and _CF_SPEC.loader is not None
check_freeze = importlib.util.module_from_spec(_CF_SPEC)
_CF_SPEC.loader.exec_module(check_freeze)

_MD_SPEC = importlib.util.spec_from_file_location(
    "md_section", ROOT / "skills" / "allrounder-workflow" / "scripts" / "md_section.py"
)
assert _MD_SPEC is not None and _MD_SPEC.loader is not None
md_section = importlib.util.module_from_spec(_MD_SPEC)
_MD_SPEC.loader.exec_module(md_section)


def main() -> int:
    data = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    failures: list[str] = []
    passed = 0

    for case in data["classify_cases"]:
        res = allrounder.classify_task(
            task=case["task"],
            explicit_targets=case["targets"].split(",") if "targets" in case else None,
            files=case.get("files"),
            lines=case.get("lines"),
            multi_component=case.get("multi_component", False),
            high_risk=case.get("high_risk", False),
            ai_task=case.get("ai_task", False),
        )
        got_profile = res["profiles"][0]["id"] if res["profiles"] else None
        if res["lane"] != case["expected_lane"] or got_profile != case["expected_profile"]:
            failures.append(
                f"{case['id']}: expected lane={case['expected_lane']} profile={case['expected_profile']}, "
                f"got lane={res['lane']} profile={got_profile}"
            )
        else:
            passed += 1

    for idx, hcase in enumerate(data["hook_cases"], 1):
        verdict = check_careful.inspect_command(hcase["cmd"])
        if verdict["allowed"] != hcase["expected_allowed"]:
            failures.append(f"hook-{idx} ({hcase['cmd']}): expected allowed={hcase['expected_allowed']}")
        else:
            passed += 1

    # Verify phase skills & commands preserve self-explaining Next -> narration and valid CLI flags
    skills_dir = ROOT / "skills"
    cmd_dir = skills_dir / "allrounder-workflow" / "commands"
    for p_skill in sorted(skills_dir.glob("allrounder-p*/SKILL.md")):
        txt = p_skill.read_text(encoding="utf-8")
        if "Next ->" not in txt or "scaffold --root" in txt:
            failures.append(f"narration/cli check failed in {p_skill.relative_to(ROOT).as_posix()}")
        else:
            passed += 1
    for cp in sorted(cmd_dir.glob("allrounder*")):
        if cp.name == "README.md" or cp.suffix not in {".md", ".toml"}:
            continue
        txt = cp.read_text(encoding="utf-8")
        if "Next ->" not in txt or "scaffold --root" in txt:
            failures.append(f"command narration/cli check failed in {cp.relative_to(ROOT).as_posix()}")
        else:
            passed += 1

    # Verify check_freeze lock lifecycle & md_section extraction
    with tempfile.TemporaryDirectory() as ftmp:
        if check_freeze.main(["--root", ftmp, "--enable", "--json"]) != 0 or check_freeze.main(["--root", ftmp, "--json"]) != 2:
            failures.append("check_freeze --enable failed to lock")
        elif check_freeze.main(["--root", ftmp, "--disable", "--json"]) != 0 or check_freeze.main(["--root", ftmp, "--json"]) != 0:
            failures.append("check_freeze --disable failed to unlock")
        else:
            passed += 1

    sample_md = "# Alpha\nhello\n## Beta\ntarget-body\n# Gamma\nother\n"
    extracted = md_section.extract_section(sample_md, "Beta")
    if extracted is None or "target-body" not in extracted or "other" in extracted:
        failures.append("md_section extract_section failed")
    else:
        passed += 1

    # Verify standalone allrounder CLI execution against an external empty directory
    with tempfile.TemporaryDirectory() as ext_tmp:
        ext = Path(ext_tmp)
        doc = allrounder.run_doctor(ext)
        scf = allrounder.run_scaffold(ext, lane=1, target="backend")
        if not isinstance(doc.get("tools"), dict) or "CONTEXT_LEDGER.md" not in scf.get("created", []):
            failures.append("standalone doctor/scaffold check on external dir failed")
        else:
            passed += 1

    # Verify no Markdown links inside skills/ point outside skills/ (100% self-contained)
    import re
    outside_refs: list[str] = []
    for md in sorted(skills_dir.rglob("*.md")):
        for m in re.finditer(r"\[[^\]]+\]\(([^)#\s]+)(?:#[^)]*)?\)", md.read_text(encoding="utf-8")):
            href = m.group(1)
            if href.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            target = (md.parent / href).resolve()
            if not target.exists() or not str(target).startswith(str(skills_dir.resolve())):
                outside_refs.append(f"{md.relative_to(ROOT).as_posix()} -> {href}")
    if outside_refs:
        failures.append("self-contained link check failed: " + "; ".join(outside_refs[:5]))
    else:
        passed += 1

    total = passed + len(failures)
    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        print(f"EVALS FAILED ({passed}/{total} passed)", file=sys.stderr)
        return 1

    print(f"EVALS PASSED ({passed}/{total} cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
