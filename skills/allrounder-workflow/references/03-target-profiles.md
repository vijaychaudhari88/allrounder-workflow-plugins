# 03 · Swappable Target Profiles (Every Software, App, Script & AI Domain)

The core **9-phase** workflow stays fixed across projects. Only the **Target Profile** swaps in Phase 1 (readiness), Phase 5 (build/run loop), Phase 6 (Layer 4 real-target oracle), and Phase 8 (platform sandbox & packaging rules).

> If a project spans multiple surfaces (e.g., an Android app + Web admin + REST API + AI assistant), **compose profiles side-by-side** in Phase 2/3 and run contract integration tests at their shared API/schema boundary.

---

## Profile Quick-Selector

| Profile | Typical Targets | Primary Local / CI Build Gate | Real-Target Oracle (Layer 4) | Hard Platform Caveat |
|---|---|---|---|---|
| **[A · Web / SaaS / PWA](#a--web--saas--pwa--browser-extensions)** | Next.js, Vite, React, Vue, SSR, API routes | Typecheck (`tsc --noEmit`), bundle build, unit tests | Playwright A11y snapshots (or `browser_mcp` when Playwright CLI is absent) + `browser_eval_js` bounds/WCAG + `.spec.*` / `.test.*` | Playwright MCP is interactive, **not** CI regression; enforce SSRF/origin guard & HTML/ARIA sanitization |
| **[B · Android Apps](#b--android-apps)** | Kotlin, Jetpack Compose, Java, Flutter, React Native, Capacitor | `./gradlew testDebugUnitTest assembleDebug` + Kotlin/Lint | `@mobilenext/mobile-mcp` / `adb-mcp` UI tree + instrumentation tests | Never run two `uiautomator`-based tools concurrently on the same emulator/device |
| **[C · macOS & Apple Native](#c--macos--apple-native-apps)** | Swift, SwiftUI, AppKit, Xcode projects, iOS/iPadOS | `swift build && swift test` / `xcodebuild` | `MobileBuildMCP` (macOS local) or cloud Mac runner (`lim` / GitHub macOS runner) + XCTest | Local stdio MCP servers fail in stateless cloud runners; non-Mac hosts (`Termux`/`Linux`) must route builds to remote Mac CI |
| **[D · PC Desktop Apps](#d--pc-desktop-apps-windows--linux)** | Electron, Tauri, Qt, GTK, WPF, WinUI3, PySide/Tkinter | Compiler/typecheck + headless domain & IPC contract suite | Electron/Tauri WebView via Playwright; native Win32/WPF/X11/Wayland via unit/headless state + VM smoke tests | **No benchmarked GUI automation MCP** exists for Win32/X11/Wayland (`03-core-architecture.md` [E33]); never mount host user configs directly |
| **[E · Backend, CLI Software & Libs](#e--backend-services-systems-software--libraries)** | REST/GraphQL/gRPC APIs, microservices, CLIs, SDKs, DB engines (Py/TS/Go/Rust/C++) | Strict compiler/types (`mypy`/`tsc`/`cargo test`/`go test ./...`) + lint | Ephemeral DB/container integration (`testcontainers`/SQLite) + contract tests + targeted mutation tests | Static `CALLS` reachability (`code-review-graph`) misses dynamic dispatch (~6% false coverage); always execute tests |
| **[F · Scripts, Automation & DevOps](#f--standalone-scripts-automation--devops)** | Bash, Python, Node/Bun, PowerShell, Terraform, Docker, CI workflows | `bash -n`/`shellcheck`/`ast.parse`/PowerShell parser + secret scan | `--dry-run` + isolated `$TMPDIR` fixture execution checking exit codes & idempotency | Guard destructive commands (`rm -rf`, `DROP`, base64/`${IFS}` bypasses) and pin CI egress allowlists |
| **[G · AI, Agents, RAG, MCP & Data](#g--ai-agents-llm-rag-mcp-evals--data-ml)** | Agent harnesses, `SKILL.md` packs, MCP servers, RAG, routers, LoRA/fine-tuning, data ETL | Static schema/`SKILL.md`/JSON validator + prefix-cache stability check + egress firewall | Pinned **`>=20`-case offline private eval** + blinded LLM/deterministic judge + transcript trace audit | Never evaluate via self-report or contaminated public leaderboards; `guidance` `ff_tokens` skips on remote OpenAI APIs |
| **[H · Games, Embedded & Extensions](#h--extension-adapters-games-embedded--browser-extensions)** | Godot/Unity/Unreal/WebGL games, firmware/IoT, Chrome/VS Code extensions | Engine headless import / cross-compiler / `manifest.json` validator | Headless FSM/physics/WebGL telemetry (`Claude-Code-Game-Studios` `one-shot-driver`) or QEMU/HIL replay | Lock binary scenes/assets (`.uasset`/`.umap`) from blind text edits; verify permission scopes |

---

## A · Web / SaaS / PWA / Browser Extensions
- **Build & Static Gate:** `tsc --noEmit` (or framework build), ESLint/Biome, Vitest/Jest unit tests, targeted Stryker mutation testing on critical business state.
- **Layer 4 Oracle (`gstack/browse` + `browser-use` + `token-economy` 5-Step QA):**
  1. Start app in isolated profile/session (`--isolated` + `--allowed-origins`, loopback `Host`/`Origin` CSRF/DNS-rebinding guard for local dev servers).
  2. Navigate primarily via CDP **Accessibility Tree** (`browser_read_page` / `ariaSnapshot()` refs), avoiding 45k–200k raw DOM token dumps, and filter hidden zero-opacity/invisible ARIA prompt-injection traps (`browser-use` `checkVisibility` + `gstack/content-security.ts` datamarking).
  3. Capture runtime telemetry (`browser_get_console_logs` for uncaught exceptions, React/SSR hydration mismatches, 4xx/5xx API calls, WebSocket events).
  4. Verify responsive layout and accessibility **mathematically first** via `browser_eval_js` (`getBoundingClientRect()` overlap checks, `>=48px` touch targets, `WCAG` contrast ratios).
  5. Test offline/persistence (`offline: true`, IndexedDB/localStorage) and commit permanent Playwright Test `.spec.ts` files for CI regression (never ship purely manual MCP clicks).
  6. Keep bulk screenshot audits inside a delegated subagent or batch-prune old frames (`browser-use` `PRUNE_IMAGES_AT=20`) to protect orchestrator cache/TTFT.

## B · Android Apps
- **Build & Static Gate:** `./gradlew lintDebug testDebugUnitTest assembleDebug` (or Flutter `flutter analyze && flutter test` / RN Metro bundle + typecheck). Never bypass ProGuard/R8 or resource shrinker checks in release builds without testing the minified APK/AAB.
- **Layer 4 Oracle (`adb` + `@mobilenext/mobile-mcp` / `adb-mcp`):**
  1. Target a dedicated emulator or USB device with explicit serial (`ANDROID_SERIAL`); **enforce single-owner `uiautomator` access** (never attach two accessibility/UI-dump tools to one device simultaneously).
  2. Drive flows by `resource-id` and accessibility content descriptions rather than hardcoded pixel taps whenever possible; pull `adb logcat` filtered to app PID for crashes/StrictMode violations.
  3. Inspect `AndroidManifest.xml` diffs on every PR touching permissions, exported activities/providers, deep links, or cleartext traffic flags.
- **Host Note (`Termux`):** On-device `adb` is available; full Gradle/NDK builds may require remote CI or workstation runner when ARM64 Termux lacks Android SDK sysroots.

## C · macOS & Apple Native Apps
- **Build & Static Gate:** `swift build && swift test` or `xcodebuild test -scheme <Scheme> -destination <Simulator/macOS>`. Audit `Info.plist`, `.entitlements`, App Sandbox flags, and code-signing identity changes carefully.
- **Layer 4 Oracle (`MobileBuildMCP` / Cloud Mac Runner):**
  1. On local macOS: use `MobileBuildMCP` (formerly XcodeBuildMCP) for structured `xcodebuild`, Simulator boot/attach, XCTest execution, and LLDB/log streaming.
  2. On non-macOS hosts (Linux, Windows, Android/Termux) or stateless CI: remember **local stdio MCP fails in stateless runners** — dispatch builds/tests to an explicit cloud Mac / remote macOS runner over SSH/Tailscale or `gh workflow run` on `macos-*` runners.
  3. For remote device QA bridges (`gstack/ios-qa` pattern): require explicit peer authentication (`Tailscale whoIs` / allowlisted loopback) failing closed on unauthorized origins.

## D · PC Desktop Apps (Windows & Linux)
- **Build & Static Gate:** Strict compilation & packaging (`electron-builder` / `tauri build` / `cargo test` / `cmake --build` + CTest / `pytest` / `dotnet test`), testing cross-OS path separators, BOM/line-ending handling, and symlinks (`fs.lstatSync` / max hop caps).
- **Layer 4 Oracle (Honest Native GUI Boundary + Hybrid WebView):**
  1. **Electron / Tauri:** Test IPC boundaries, window navigation allowlists (`electron/lib/window-url-policy.mjs` allowing only loopback HTTP/S + safe `shell.openExternal` protocols), packaged runtime binaries (`extraResources`), and Chromium WebView rendering via headless Playwright.
  2. **Pure Native (WPF / WinUI3 / Qt / GTK / Tk):** Since native Win32/X11/Wayland GUI MCP servers currently have no validated benchmark baseline (**[E33]**), separate pure application state/view-model logic into unit/integration suites verified headlessly, validate installer manifests, and gate final visual/window checks on an explicit VM/real-display smoke checklist.
  3. **Security Guardrail:** Verify local helper servers bind `127.0.0.1` with strict `Host`/`Origin` guards (`OpenHands/scripts/bind-host.mjs`) and never expose dangerous shell execution (`cmd.exe` / PowerShell `-EncodedCommand` / unquoted spaces).

## E · Backend Services, Systems Software & Libraries
- **Build & Static Gate:** Compiler/strict types (`mypy`/`pyright`, `tsc --noEmit`, `cargo clippy -- -D warnings`, `go vet`), migration forward/rollback dry-runs, API schema compatibility checks (`OpenAPI`/Protobuf/GraphQL diff).
- **Layer 4 Oracle:**
  1. Run unit + contract + property-based tests against real ephemeral infrastructure (SQLite temp DBs or containerized Postgres/Redis) with deterministic seeded fixtures and zero calls to live production endpoints (`STRIPPED_LIVE_SECRET_ENVS` pattern).
  2. Maintain held-out verification tests outside the implementation agent's working directory on critical paths (auth, billing, parsers, state machines) and verify changed branches with mutation testing in Lane 2.
  3. Enforce SBOM generation, EPSS + code-reachability vulnerability triage, and `Argo Rollouts` canary health checks for deployed services.

## F · Standalone Scripts, Automation & DevOps
- **Build & Static Gate:** Language syntax check (`bash -n`, `shellcheck`, `python3 -m py_compile` / `ast.parse`, `node --check`), workflow hardening checks (`claude-code/check_workflow_hardening.py` forbidding unguarded bypass permissions on CI), and hardcoded credential scans (`stub-audit.py`).
- **Layer 4 Oracle:**
  1. Execute scripts inside a disposable `"${TMPDIR:-/tmp}"` sandbox directory (critical on Termux where `/tmp` is non-writable) against synthetic git/file fixtures covering **both** happy paths and non-zero failure/edge paths.
  2. Test `--dry-run`, idempotency (running twice yields clean state), quoting with spaces/special characters, and exact exit codes without suppressing stderr.
  3. Protect live workstations/CI via destructive-command guards (`rm -rf /`, `git push --force`, `DROP TABLE`, `${IFS}`/base64 obfuscation, PowerShell `Remove-Item -Recurse`) and path freeze boundaries.

## G · AI, Agents, LLM, RAG, MCP, Evals & Data/ML Tasks
Covers any AI engineering task: building autonomous coding/chat agents, prompt optimization, MCP servers, `SKILL.md` packs, RAG retrievers, model routers, fine-tuning/dataset pipelines, or structured extraction tools.
- **Static & Contract Gate:**
  - `SKILL.md` packs: validate frontmatter strictly against the **6 AAIF keys** (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`), `name == parent_dir`, space-separated `allowed-tools`, and `<500` lines (`stub-audit.py` + `skill-lint.js`).
  - Tool/MCP schemas: verify static top-level schema order or small `3`-verb front doors (`route`/`menu`/`order`) so runtime discovery never busts prompt caches; add loopback `Host`/`Origin` middleware to HTTP MCP servers (`code-review-graph/http_origin_guard.py`).
  - Prompt-cache & routing sanity: confirm **zero timestamps/live counters** inside system prefixes and verify **per-thread/per-subagent model pinning** (never per-turn model switching mid-thread).
  - Constrained outputs: test structured output fallbacks explicitly (local engines support token-level `llguidance` `ff_tokens`, whereas hosted APIs like OpenAI rely on `response_format` JSON schemas).
- **Layer 4 Oracle (`Lane 3` Empirical Verification):**
  1. Lock a **pinned `>=20`-case private evaluation dataset** covering typical inputs, edge cases, adversarial/prompt-injection payloads, and cost/latency budgets **before** modifying prompts or retrieval logic.
  2. Run automated assertions + blinded multi-arm/cross-family LLM judges (`pstack/arena` rubric or `browser-use/judge.py`) capturing `correct-hypothesis rate`, `confident-but-wrong rate`, `token cost per durable outcome`, and cache hit rate.
  3. Audit logged summaries/decisions directly against raw tool transcripts (`pstack/show-me-your-work` invariant) and reject any claim lacking reproducible eval artifacts.
  4. For production/ops/SRE agents, require **Replay (historical outages) → Shadow Diagnosis → Approval-Gated Mitigation** (`04-sdlc-eight-phases.md`).

## H · Extension Adapters (Games, Embedded, Browser Extensions)
Use this template whenever a user asks for a domain outside Profiles `web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`:
1. **Games / 3D (`Claude-Code-Game-Studios` pattern):** Protect binary assets (`*.uasset`, `*.umap`) from text-edit tools; run headless engine pre-steps (`godot --headless --import`, Unity editmode/playmode XML, Chromium `--software` WebGL driver checking NaN/FPS/input-response/audio invariants into TSV telemetry).
2. **Embedded / Firmware / Hardware-in-Loop:** Split pure protocol/DSP logic into host-compiled unit suites (`C/C++/Rust` mocks) + QEMU emulation before flashing physical targets via deterministic CLI programmers.
3. **Browser / IDE Extensions:** Audit minimal manifest permissions (`host_permissions`, CSP), test across extension sandbox message boundaries, and verify packaging checksums (`manifest_version`, marketplace validators).

> **How to add a new Profile:** Define only 5 fields — **(1) Static/Compiler Gate, (2) Isolation Boundary, (3) Layer 4 Real-Target Oracle, (4) Packaging/Release Check, (5) Honest Platform Blind Spots** — and plug it cleanly into Phases 5–6 without altering Phases 1–4 or 7–9.
