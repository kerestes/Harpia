---
signature_version: 2
task_id: HARPIA-TASK-AUTHORING-ROLE-001
kind: standard
status: promoted
date: '2026-12-28'
module: skills, agents
objective: Promote task-authoring to a definition role skill of the architect so implement_stack
  materializes it natively.
scope_summary: Reclassify task-authoring from contextual to definition with role activation,
  add it to the architect's registered skills (agents registry + architect.md frontmatter),
  and update the pinned skill-registry test list/count and the skills README. No engine
  change. Existing-project architect-inventory migration is a separate operational
  follow-up outside this task.
keywords:
- architect
- implement-stack
- role-skill
- skill-classification
- task-authoring
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: 'Promoted task-authoring from a contextual skill to a definition role
  skill of the architect so implement_stack materializes it natively. Reclassified
  in libraries/skills/registry.yml (classification: definition, activations: [role],
  applies_to: [] kept, compatible_roles line removed); added task-authoring to the
  architect skills in libraries/agents/registry.yml and libraries/agents/architect.md;
  updated libraries/skills/README.md (task-authoring row to definition, total still
  86) and the pinned tests tests/test_skill_loader.py and tests/test_agent_skill_bindings.py.
  6 files, +9/-6, all within the permitted list; no engine/context/header edits by
  the implementer. Final context review corrected the skill-library counts in current_state.md
  and decisions.md to 56 definition / 15 identity / 15 contextual (total 86). Operator
  decision: load task-authoring through implement_stack rather than the optional bind_skills
  phase, explicitly accepting that it is no longer served by MCP load_skill/search_skills.
  Known deferred consequence: existing project architect-inventories (Harpia, windows-portability)
  record five architect skills and would hit the inventory-conflict check on a later
  implement_stack rerun; migration is a separate operational follow-up.'
verification_summary: 'Implementer perimeter (backend-developer): uv run pytest tests/test_skill_loader.py
  tests/test_agent_skill_bindings.py tests/test_skill_packaging.py tests/test_agent_materialization.py
  = 102 passed, TDD RED->GREEN. Architect hard gate: uv run pytest = 2271 passed,
  exit 0, duration 2607.14s (43:27), 2 pre-existing FastMCPDeprecationWarnings unrelated
  to the change; uv run ruff check . clean; uv run mypy clean (144 source files).
  Independent architect diff inspection: 6 files, +9/-6, within the permitted list.
  Implementation triage (advisory, jev-1.14.0): assessed, OBJ-001..OBJ-004 reported_coverage.
  Review: reviewer (openai/gpt-5.6-luna) 1 Low + reviewer-2 (mimo/mimo-v2.6-pro) 1
  Informational, both regression-protection test-hardening observations with no delivered
  defect; reviewer-2 confirmed via supplemental read-only probe that the registry
  entry is correct and stack selection is fail-closed. Step-12 advisory harpia_review_findings
  returned finding_malformed (recorded as a limitation; System One dispositions taken
  from resume_findings front matter: reviewer finding consistent, reviewer-2 finding
  human_review_required/finding_budget_exceeded). Operator accepted the two findings
  as non-blocking residual and approved promotion; test pins deferred to the operational
  follow-up. Final context-reviewer updated current_state.md and decisions.md counts
  to 56/15/15; architect validated the context diff against independent registry counts
  (56/15/15=86). Application/test files were frozen after the passing suite; no post-suite
  application/test change occurred.'
source_path: null
---

# Task: Promote task-authoring to an architect role skill

## Status and authorization

- Status: active
- Type: standard
- Authorization: Operator confirmed the proposed scope (reclassify `task-authoring` to a definition role skill of the architect, update the pinned tests and the skills README; existing-project inventory migration deferred to an operational follow-up) and gave explicit authorization to launch the canonical development cycle on 2026-12-28.
- Origin task: none
- Replacement task: none

## Objective

Make `task-authoring` natively available via `implement_stack` by promoting it from a contextual skill to a definition role skill of the `architect`, so every stack-materialized project carries the task-authoring capability the canonical cycle requires.

## Plan objectives

- OBJ-001: Reclassify `task-authoring` in `libraries/skills/registry.yml` from `classification: contextual` to `classification: definition` and grant it `role` activation so `_validate_role_skills` accepts it as a role skill; keep `applies_to: []`.
- OBJ-002: Add `task-authoring` to the architect's registered `skills:` in `libraries/agents/registry.yml` and in the `libraries/agents/architect.md` frontmatter.
- OBJ-003: Update the pinned assertions that encode the previous state: `tests/test_skill_loader.py` (remove `task-authoring` from the ordered contextual list; contextual count 16 to 15; keep the README-row/definition projection consistent) and `tests/test_agent_skill_bindings.py` (`EXPECTED_ROLE_SKILLS["architect"]` gains `task-authoring`).
- OBJ-004: Update `libraries/skills/README.md` so the `task-authoring` row shows `definition`; the total-count sentence stays accurate (total remains 86).

## Context and approved decisions

- `task-authoring` is registered as `classification: contextual`, `activations: [task]`, `applies_to: []` (`libraries/skills/registry.yml`). The architect canonical procedure (`libraries/agents/architect.md`, "Load `task-authoring`") and `.harpia/tasks/README.md` require it, but `implement_stack` materializes only role and approved-stack skills, and contextual skills require a separate one-time `bind_skills` phase that was never run on the active projects.
- Operator decision (2026-12-28): load `task-authoring` through `implement_stack` rather than relying on the optional binding phase. The operator explicitly accepts the consequence that `task-authoring` will no longer be served by `load_skill`/`search_skills` (those serve only `contextual` skills; the loader rejects non-contextual IDs).
- Definition role skills in this registry use `activations: [role, approved-plan]` (for example `safe-scaffolding`, `testing-strategy`, `backend-architecture`); identity role skills use `[role]` (for example `project-governance`).
- Known consequence, deliberately deferred: existing project inventories (Harpia, windows-portability) record the architect with five skills; after this change a later `implement_stack` rerun on those instances would hit the inventory-conflict check. Migration is an operational follow-up outside this task.

## Scope and non-goals

### Included

- Bounded edits to the permitted files below.
- Choose the activation list for the reclassified `task-authoring` (`[role]` or `[role, approved-plan]`, matching the existing definition-role-skill pattern) and justify the choice in the implementer report.

### Excluded

- No engine changes under `src/harpia/**`; no change to the `load_skill`/`search_skills`/`bind_skills` contracts.
- No migration of existing project inventories (`.harpia/project.yml` of the Harpia and windows-portability instances) — separate operational follow-up.
- No adopter/planner fallback (neither agent creates tasks) and no architect `load_skill` fallback (after reclassification `task-authoring` is no longer contextual, so `load_skill` would reject it).
- No edits to `.harpia/context/**` (the final context-reviewer owns that), no commit, no promotion.

## Permitted files

- `libraries/skills/registry.yml`
- `libraries/skills/README.md`
- `libraries/agents/registry.yml`
- `libraries/agents/architect.md`
- `tests/test_skill_loader.py`
- `tests/test_agent_skill_bindings.py`
- `.harpia/tasks/current.md` body only, appended at EOF without editing the signed header.

Additional test files only if a pinned assertion outside the above fails; each addition must be justified in the implementer report.

## Acceptance criteria

- [ ] The `task-authoring` entry in `libraries/skills/registry.yml` has `classification: definition` and includes `role` in `activations`; `applies_to` remains `[]`.
- [ ] `task-authoring` appears in the architect `skills:` list in both `libraries/agents/registry.yml` and the `libraries/agents/architect.md` frontmatter.
- [ ] `tests/test_skill_loader.py` reflects the new classification: `task-authoring` absent from the contextual list, contextual count updated, and any definition/README-row projection consistent.
- [ ] `tests/test_agent_skill_bindings.py` `EXPECTED_ROLE_SKILLS["architect"]` includes `task-authoring`.
- [ ] `libraries/skills/README.md` shows `task-authoring` as `definition` and the total-count sentence remains accurate.
- [ ] `uv run pytest` passes completely (no registry-validation, skill-composition, or agent-materialization regressions).
- [ ] `uv run ruff check .` and `uv run mypy` remain clean.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_skill_loader.py tests/test_agent_skill_bindings.py tests/test_skill_packaging.py tests/test_agent_materialization.py` — covers the skill-registry metadata/classification, role-skill bindings, packaging counts, and agent materialization affected by the change. Expected: all pass after the edits.

### Architect full-suite gate

- `uv run pytest` — the architect runs the complete suite exactly once after implementer perimeter tests pass and before reviewers/gates are launched. Expected: all collected tests pass.

### Other checks

- `uv run ruff check .` (owner: architect) — expected clean.
- `uv run mypy` (owner: architect) — expected clean.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not rerun repository test suites unless the architect explicitly authorizes the exact command in this task.
- Reviewers/gates may run supplemental task-specific custom tests only in isolated `/tmp/opencode/HARPIA-TASK-AUTHORING-ROLE-001/` workspaces without modifying the repository.
- Application/test changes after the architect's passing suite invalidate that evidence and require the architect to rerun the full suite before promotion.

## Optional gate selection

Before launch, the architect passes only available registered optional gate IDs and the repository directory to Harpia MCP `select_gates`. If all answers are definite, launch with `yes` gates only. Include each `unclear` gate as `yes` and ask the operator to authorize launch with the complete proposed set. A pending result requires manual handling. The independent reviewer pair and final context-reviewer remain separate.

## Agents, reviewers, and context

- Implementer: `backend-developer`
- Independent reviewers: `reviewer` and `reviewer-2` (initial reports isolated; models resolved via `resolve_reviewer_models`)
- Optional gates available to the selector: all 13 registered optional gates (http-api-reviewer, mcp-protocol-reviewer, dba-reviewer, screen-design-reviewer, system-design-reviewer, qa-regression-reviewer, auth-and-secrets-reviewer, cli-reviewer, performance-reviewer, concurrency-reviewer, observability-reviewer, filesystem-reviewer, security-reviewer)
- Ollaya gate answers: all 13 gates `no` (status `selected`, no `unclear`, no `pending`)
- Suggested gates: none (`suggested_gates` empty); no optional gate launched; operator confirmation not required
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review, before promotion.

## Worktree plan

Not parallelized. Single bounded change owned by the implementer; no child tasks.

## Risks and open decisions

- Reclassification changes the skill taxonomy; the pinned tests and README counts must stay coherent (OBJ-003/OBJ-004 + complete suite cover this).
- If `approved-plan` activation is chosen, confirm empty `applies_to` still prevents `task-authoring` from being selected as a stack skill; the complete-suite registry validation covers this.
- Existing-project inventory divergence on a later `implement_stack` rerun is a known, deferred consequence (operational follow-up), not fixed here.

## Lifecycle events

```yaml
events: []
```

## Architect verification record

- Implementer perimeter (reported, backend-developer): `uv run pytest tests/test_skill_loader.py tests/test_agent_skill_bindings.py tests/test_skill_packaging.py tests/test_agent_materialization.py` -> 102 passed, exit 0. TDD RED (2 failed) -> GREEN (102 passed).
- Implementation triage (advisory, model jev-1.14.0): `status: assessed`; OBJ-001..OBJ-004 all `reported_coverage`. This is an advisory comparison against an unverified report, not proof of implementation or completion.
- Architect hard gate — complete suite: `uv run pytest` -> **2271 passed, 2 warnings, exit 0**; duration 2607.14s (43:27); 2026-12-28 21:42:46Z -> 22:26:15Z. The 2 warnings are pre-existing `FastMCPDeprecationWarning`s in `tests/test_stack_integration_phase4.py` (`Tool.inputSchema`/`outputSchema` deprecation), unrelated to this change.
- Architect other checks: `uv run ruff check .` -> All checks passed, exit 0. `uv run mypy` -> Success, no issues found in 144 source files, exit 0.
- Independent diff inspection: 6 files, +9/-6, all within the permitted list; no `src/harpia/**`, `.harpia/context/**`, or signed-header edits; the `compatible_roles: []` removal is consistent with the definition-entry pattern and the registry still validates (perimeter and packaging tests load it).
- Application/test files are FROZEN after this passing suite. Any later application/test change invalidates this evidence and requires a new architect-owned full-suite run before promotion.

## Reviewer model resolution (launch-time)

- Resolved via Harpia MCP `resolve_reviewer_models` immediately before launch; harness OpenCode; semantics `distinct`; `materialized_drift: true`.
- Requested assignment: `reviewer` -> `openai/gpt-5.6-luna` (source `project`, materialized status `matched`); `reviewer-2` -> `mimo/mimo-v2.6-pro` (source `project`, materialized status `drifted` — the native file carries `openai/gpt-5.6-luna`, but the live resolution is authoritative and was passed explicitly per launch).
- Both requested models were confirmed active/available in the harness (via the OpenCode models lookup) before launch.
- Attestation: the subagent launch mechanism does not return model metadata for the launched session, so both models are recorded as requested-but-unattested.
- Cross-family: the resolver reports distinct models from distinct providers (`openai` vs `mimo`), which indicates distinct families; this is resolver-reported, not independently attested, so no stronger family-diversity claim is made.

## Finding analysis and deviation report

- `resume_findings` returned two present participants (`reviewer`, `reviewer-2`); no optional gates were launched (`select_gates`: all `no`).
- Ordered deviation report (descending severity):
  1. **Low** — `reviewer-task-authoring-registry-oracle-001` (participant `reviewer`): the pinned registry test checks the reclassified `classification` but not `task-authoring`'s exact `activations`/`applies_to`; a future edit could make it stack-derived without a focused failure. System One (via `resume_findings`): disposition `consistent` (`no_suspicion_detected`), no triage tags, no alerts.
  2. **Informational** — `R2-001` (participant `reviewer-2`): the OBJ-003 test edit pins `classification == "definition"` but not `applies_to == ()` / `activations == ("role",)`; regression-protection gap only, no delivered defect. System One (via `resume_findings`): disposition `human_review_required`, diagnostic `finding_budget_exceeded`.
- Both findings converge on the same underlying test-hardening gap. The delivered registry entry is correct (`definition`, `activations: [role]`, `applies_to: []`), confirmed by reviewer-2's supplemental read-only probe and the passing complete suite. No finding is a delivered defect; both are regression-protection (test-hardening) observations.
- Step-12 advisory `harpia_review_findings` (no `participant_id`) returned `status: human_review_required` with per-finding `diagnostics: ["finding_malformed"]` and empty `original_content`. This advisory call is recorded as uncertain / not-a-successful-review (limitation: the submitted finding objects lacked the `evidence`/`detail` fields the analyzer expected); the consolidated System One dispositions above are taken from the authoritative `resume_findings` front matter instead. Automatic correction: false; automatic promotion: false.
- Applying the proposed test pins now would unfreeze `tests/test_skill_loader.py` (post-suite boundary) and require a new architect-owned full-suite run before promotion; the alternative is to defer the test hardening to the planned operational follow-up and accept the interim gap.
- Disposition: operator approved promotion ("testes nao bloqueiam. pode promover"). The two test-hardening findings (Low `reviewer-task-authoring-registry-oracle-001`, Informational `R2-001`) are accepted as non-blocking residual; the proposed test pins (`applies_to == ()`, `activations == ("role",)` in `tests/test_skill_loader.py`) are deferred to the planned operational follow-up (existing-project inventory migration). No corrective cycle. Final context review updated the skill counts in `current_state.md` and `decisions.md` to 56 definition / 15 identity / 15 contextual; the architect validated that context diff against independent registry counts.
