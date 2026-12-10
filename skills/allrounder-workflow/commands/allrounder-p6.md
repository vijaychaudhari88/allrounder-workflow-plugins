---
description: "Phase 6 (Platform Runtime Verification): Run real build, runtime, UI/device, or AI eval checks for your target platform (Lanes 0-3)"
---

Invoke the `allrounder-workflow` skill at **Phase 6: Multi-Layer Target Verification & AI Evals** (runs on **all tasks**, Lanes `0–3`).

### Plain-English Purpose
Unit tests alone are not enough—verify the software on the **actual target platform** it runs on (browser, Android device, macOS/Desktop app, Backend server, CLI script, or AI evaluation harness).

### Step-by-Step Instructions
1. **Run the Target Profile runtime oracle (`skills/allrounder-workflow/references/03-target-profiles.md`):**
   - **web:** Typecheck + production build + browser accessibility tree (`Playwright` / `browser_mcp`) + console/network error check + permanent `.spec` test.
   - **android:** `./gradlew` lint & unit tests + single-owner `adb` / UI-tree check + `AndroidManifest.xml` permission diff audit.
   - **macos:** `swift test` / `xcodebuild` (or remote macOS runner when on Linux/Termux) + XCTest + entitlements audit.
   - **desktop:** Strict build + headless IPC/logic tests + WebView/Playwright checks (Electron/Tauri) + display smoke checklist.
   - **backend:** Strict compiler/typecheck + ephemeral DB integration tests + held-out tests + targeted mutation testing.
   - **script:** `bash -n` / `shellcheck` / Python `ast.parse` + `--dry-run` in `$TMPDIR` + idempotency check.
   - **ai:** Static `SKILL.md` / JSON-schema validation + paired A/B offline eval against the Phase 3 `>=20`-case baseline.
   - **game:** Engine/headless driver checks + hardware/extension manifest validation.
   - **custom:** Domain-specific oracle per profile definition.
2. **Enforce the Verification Iron Law & `floor-guard`:**
   - Never claim "tests pass" without running them *after* the final edit and observing the exact pass/fail counts.
   - Never delete, skip, or weaken existing test assertions (`floor-guard`) just to make a check turn green.

### Exit Gate (When Is Phase 6 Done?)
All Target Profile runtime checks and held-out/eval metrics pass after the last edit.

### User Narration & Next Step
Tell the user clearly:
- **Step:** Phase 6/9 (Platform Runtime Verification) — exact Target Profile runtime checks executed and observed pass counts.
- **Useful Slash Commands Here:** `/allrounder-a11y` (accessibility audit), `/allrounder-webperf` (web performance/Core Web Vitals), `/allrounder-p6` (re-run runtime oracle).
- **`Next ->`** Phase 7 (`/allrounder-p7` for Lanes `1–3`) or skip to Phase 8 (`/allrounder-p8` for Lane `0`).
