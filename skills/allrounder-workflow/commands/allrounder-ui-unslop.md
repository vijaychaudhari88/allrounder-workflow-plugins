---
description: "UI Unslop (from heydamir/unslop): 9-pass senior-designer redline audit to turn generic AI/vibecoded UI into a disciplined interface"
---

Invoke the `allrounder-p7-review` skill (`design_critic` / `ui-unslop` pattern from `heydamir/unslop`, Phase 7).

### Plain-English Purpose
Audit a frontend screen, dashboard, or landing page like a senior designer doing a redline pass—stripping AI visual clichés (purple gradients, random emojis, glowing orbs, magic spacing, hype copy) across 9 ordered passes without inventing fake features or swapping to another trend.

### Step-by-Step Instructions
1. **Load references as needed:** Read [`ui-redline-passes.md`](../../allrounder-p7-review/references/ui-redline-passes.md) (and [`rtl-checklist.md`](../../allrounder-p7-review/references/rtl-checklist.md) if RTL locales are supported).
2. **Enforce Core Safety Constraints first:**
   - Flag/remove unverifiable marketing claims (e.g., *"Loved by 10,000+ teams"*, *"10x faster"*) unless verified.
   - Never rename the product, invent placeholder features/data, or trade one aesthetic cliché (glassmorphism/neon/bento) for another.
3. **Run the 9 Ordered Passes** on the target UI files:
   1. **Spacing** (`4px` grid, group proximity, eliminate magic `mt-[13px]` values)
   2. **Color** (1 tinted neutral ramp, 3 text roles, 1 sparing accent; no hue-to-hue gradients/glows/colored shadows)
   3. **Icons** (replace UI emojis with unified line icons)
   4. **Copy** (ban exclamation marks, greeting headlines, hype words; keep labels direct)
   5. **Typography** (weights `400`/`500`/max `600`, sentence case, `tabular-nums`, no wide-tracked uppercase labels)
   6. **Layout** (real app proportions, asymmetric hero if landing page, single primary action)
   7. **Details** (coherent nested radii, `<kbd>` keycaps, 1-accent charts, minimal stat cards)
   8. **Visuals** (strip decorative blobs/orbs; show real product UI)
   9. **Motion** (remove looping animations and `transition-all`; keep purposeful micro-interactions)
4. **Verify:** Re-run build/lint/UI checks (and visual/browser inspection if available) to prove zero regressions.

### User Narration & Next Step
- **Step:** Phase 6–7 (9-Pass UI Redline + RTL) — summarize what this command checked/produced.
- **`Next ->`** Re-verify browser layout/accessibility (`/allrounder-p6` / `/allrounder-a11y`), then Phase 8 (`/allrounder-p8`).
