#!/usr/bin/env python3
"""Thin wrapper delegating to canonical skills/allrounder-workflow/bin/upstream_watch.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_CANONICAL_PATH = Path(__file__).resolve().parents[3] / "skills" / "allrounder-workflow" / "bin" / "upstream_watch.py"
_SPEC = importlib.util.spec_from_file_location("_upstream_watch_impl", _CANONICAL_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_IMPL = importlib.util.module_from_spec(_SPEC)
sys.modules["_upstream_watch_impl"] = _IMPL
_SPEC.loader.exec_module(_IMPL)

globals().update({k: v for k, v in vars(_IMPL).items() if not k.startswith("__")})
