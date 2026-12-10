#!/usr/bin/env python3
"""Thin wrapper delegating to canonical skills/allrounder-workflow/bin/allrounder.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_CANONICAL_PATH = Path(__file__).resolve().parents[3] / "skills" / "allrounder-workflow" / "bin" / "allrounder.py"
_SPEC = importlib.util.spec_from_file_location("_allrounder_impl", _CANONICAL_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_IMPL = importlib.util.module_from_spec(_SPEC)
sys.modules["_allrounder_impl"] = _IMPL
_SPEC.loader.exec_module(_IMPL)

globals().update({k: v for k, v in vars(_IMPL).items() if not k.startswith("__")})

if __name__ == "__main__":
    sys.exit(_IMPL.main())
