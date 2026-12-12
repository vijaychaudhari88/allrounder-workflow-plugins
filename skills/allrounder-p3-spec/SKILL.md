---
name: allrounder-p3-spec
description: Phase 3 (Alignment, Adaptive Spec & Output Contracts): Clarify ambiguities concisely and lock a 1-page SPEC.md (EARS/GWT + Non-Goals) or >=20-case offline AI eval baseline before coding.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 2-3)
allowed-tools: read_file write_file edit_file ask_question
---

# Phase 3: Alignment, Adaptive Spec & Output Contracts (`L2–L3`)

Use this modular skill for **Lanes `2–3`** before writing production code (`interview-me`, `grill-with-docs`, `to-questionnaire`, `to-spec`, `egm-draft`, `constraints`).

## Checklist
1. **Bounded Interrogation & Explicit Assumptions (`<=2` rounds):** Ask focused multiple-choice questions (`to-questionnaire` / `ask_question`), stress-test against docs (`grill-with-docs`), surface numbered `ASSUMPTIONS I'M MAKING` before drafting, and reframe vague goals into measurable metrics.
2. **Phase 0 Capability Map (Multi-Capability Requests Only):** When one request spans independently testable modules, gate an acyclic `spec/capability-map.md` (kebab-case `module-id`, `Depends on`, `Build order`) first, then spec each module (`spec/SPEC-<module-id>.md`). *(Details: [references/spec-driven-gates.md](references/spec-driven-gates.md).)*
3. **Lane 2 (`SPEC.md` / `SPEC-<change>.md` `<HARD-GATE>`):** Create `SPEC.md` (`V[N]`, from `skills/allrounder-workflow/templates/SPEC.template.md`) or a post-ship delta (`SPEC-DELTA.template.md`) containing `EARS`/`GWT` criteria, explicit `Deferred (V2)` non-goals, boundaries, and output contracts. *(Respect existing project spec tools such as OpenSpec without duplicating.)*
4. **Same-Turn Hard Stop:** After saving `SPEC.md` or `SPEC-<change>.md`, summarize open questions, request approval, and **end your turn immediately**—never start Phase 4 planning or coding in the same turn.
5. **Lane 3 (AI/RAG/MCP Baseline):** Pin a `>=20`-case offline evaluation dataset (`evals/cases/*.json`) *before* tuning prompts, retrievers, or agent loops.
6. **4-Verb Plan & Diff Review (`/allrounder-plan-review` / `plannotator`):** Route revision rounds through structured inline annotations (`STRIKE` scope removal, `REPLACE` exact swap, `COMMENT` line question, `APPROVE` lock) and review only the **round-over-round plan delta** when iterating (or invoke `plannotator` if detected in `ECOSYSTEM_TOOLS.md`).

## Exit Gate
User approves `SPEC.md` / delta spec (Lane 2) or `>=20`-case offline eval baseline is locked (Lane 3). Proceed to `allrounder-p4-architect`.

## Sources and References (Vendor Provenance)
- `grill-with-docs` — `vendor/upstream/mattpocock__skills/skills/engineering/grill-with-docs/SKILL.md`
- `to-spec` — `vendor/upstream/mattpocock__skills/skills/engineering/to-spec/SKILL.md`
- `egm-draft` — `vendor/upstream/google__elephant-goldfish-model/skills/egm-draft/SKILL.md`
- `constraints` — `vendor/upstream/addyosmani__agent-skills/commands/constraints.toml`

## User Narration & Commands
Summarize drafted spec/assumptions/open questions, list useful commands (`/allrounder-interview-me` clarify requirements, `/allrounder-to-spec` structure `SPEC.md`, `/allrounder-plan-review` 4-verb `STRIKE/REPLACE/COMMENT/APPROVE` review), and state **`Next ->`** wait for user approval, then Phase 4 (`/allrounder-p4`).
