# RTL Layout & Mirroring Checklist (from `heydamir/unslop`)

Load this reference when the UI supports right-to-left (RTL) locales (Arabic, Hebrew, Persian, Urdu) or sets `dir="rtl"`.

## Checklist
1. **Logical Properties Over Physical Sides:**
   - Use `ms-*`/`me-*`, `ps-*`/`pe-*`, `start-*`/`end-*` (or CSS `margin-inline-start`, `padding-inline-end`, `inset-inline-start`, `text-align: start`) instead of `left`/`right` (`ml-*`, `pr-*`).
2. **Directional Icons Only:**
   - Mirror navigation/flow icons (`arrow-left/right`, `chevron-left/right`, `sidebar-toggle`, `back/forward`) when `dir="rtl"`.
   - Do **not** mirror non-directional icons (checkmarks, clocks, search magnifying glass, media play/pause, brand logos).
3. **Numbers, Code & Bidi Isolation:**
   - Keep code snippets, URLs, phone numbers, and numeric metrics LTR (`dir="ltr"` / `unicode-bidi: isolate`) with `tabular-nums`.
4. **Charts, Tables & Borders:**
   - Verify table column alignment (`text-start`), border accents (`border-s-2`), and scroll/drawer entry directions match RTL flow.
