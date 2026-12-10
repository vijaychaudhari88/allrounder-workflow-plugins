# UI Redline Passes (from `heydamir/unslop`)

Use this progressive-disclosure reference during **Phase 7 (`design_critic`)** or **`/allrounder-ui-unslop`** when reviewing frontend/UI changes (Next.js, React, Vue, Svelte, Tailwind, HTML/CSS).

## Core Safety Constraints (Enforce First)
1. **No Unverifiable Claims:** Flag marketing fluff such as *"Loved by 10,000+ teams"* or *"10x faster"*. Make claims quiet and specific if confirmed true by the user/repo, or delete them.
2. **No Fake Features or Trend-Swapping:** Never rename the product, invent placeholder data/features, or swap generic AI slop for another cliché trend (glassmorphism, neon glows, heavy bento grids).

## 9 Ordered Redline Passes

| Pass | Rule | Anti-Slop Target |
|---|---|---|
| **1. Spacing** | Strict `4px` grid; tighter spacing inside groups than between them; consistent sizing for equal elements. | Remove one-off magic values (e.g., `mt-[13px]`, inconsistent card padding). |
| **2. Color** | One tinted neutral ramp, 3 text roles (primary/secondary/muted), and 1 accent color used sparingly. | Ban hue-to-hue gradients, random glows, and colored drop shadows. |
| **3. Icons** | Unified line icon set (existing project icons or Lucide) at consistent sizes and stroke widths. | Replace random emojis in UI chrome, headings, and feature lists. |
| **4. Copy** | Short, direct labels in plain language. | Ban exclamation marks, greeting headlines (*"Welcome back!"*), hype adjectives, and unverifiable claims. |
| **5. Typography** | Limit weights (`400` and `500`, max `600`); sentence case; `tabular-nums` for metrics/tables. | Block wide-tracked uppercase micro-labels and excessive font weight variance. |
| **6. Layout** | Real app proportions for dashboards, asymmetric heroes where appropriate, single primary action per view. | Preserve core structural order while fixing cramped or over-padded hero/card ratios. |
| **7. Details** | Coherent nested border radii (`outer >= inner + padding`), `<kbd>` keycaps for shortcuts, single-accent charts, minimal stat cards (number + context only). | Strip noisy badges, sparklines-on-everything, and mismatched radii. |
| **8. Visuals** | Show the real product interface; restrict generated imagery to landing heroes if needed. | Remove decorative floating blobs, orbs, and abstract SVG filler. |
| **9. Motion** | Keep only purposeful micro-interactions with clean easing. | Remove pointless looping animations and `transition-all`. |
