---
description: "Accessibility Audit (from addyosmani/agent-skills): Audit UI accessibility (WCAG/A11y tree, contrast, keyboard navigation, ARIA)"
---

Invoke the `allrounder-workflow` skill using **`a11y`** / `accessibility-auditor` (from `addyosmani/agent-skills`, Phases 6 & 7).

### Plain-English Purpose
Ensure web and app interfaces work cleanly for keyboard users, screen readers, and assistive technologies.

### Step-by-Step Instructions
1. Inspect semantic HTML/UI roles, labels, focus order, keyboard navigation, and color contrast (`browser_mcp` / Playwright A11y tree / Android UI tree).
2. Flag only concrete accessibility defects with exact component/selector `path:line` evidence.
3. Fix confirmed violations and re-verify the accessibility tree cleanly.

### User Narration & Next Step
- **Step:** Phase 6 (Web Accessibility Audit) — summarize what this command checked/produced.
- **`Next ->`** Fix any WCAG violations and proceed to Phase 7 (`/allrounder-p7`) or Phase 8 (`/allrounder-p8`).
