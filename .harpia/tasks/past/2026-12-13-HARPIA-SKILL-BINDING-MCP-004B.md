---
signature_version: 2
task_id: HARPIA-SKILL-BINDING-MCP-004B
kind: standard
status: deprecated
date: '2026-12-13'
module: engine/mcp/skills/agents
objective: Add planner/adopter MCP skill discovery and one-time project skill binding,
  with fixed implement_stack baseline materialization and a post-bind harness restart
  handoff.
scope_summary: Implement body-free skill listing, project.yml bindings, flexible non-identity
  binding, two-phase materialization, MCP contracts, planner/adopter contracts, and
  focused verification.
keywords:
- adopter
- binding
- materialization
- mcp
- planner
- skills
origin_task: null
replacement_task: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
accepted_findings: []
result_summary: Task implemented and reviewed; operator requested a corrective cycle
  covering all confirmed findings grouped by lifecycle/idempotency, two-phase composition,
  filesystem safety/ownership, contract/test evidence, and governance records.
verification_summary: 'Implementer perimeter: 285 passed. Corrected architect suite:
  1530 passed in 12m27.39s. Ruff and mypy passed. Independent review and selected
  gates submitted findings; corrective scope is authorized and no promotion occurred.'
source_path: null
---

# HARPIA-SKILL-BINDING-MCP-004B — Skill discovery and project binding

## Lifecycle events

events: []

## Status and authorization

- Status: active.
- Type: standard.
- Authorization: The operator explicitly authorized the canonical cycle on 2026-12-13.
- Origin task: `.harpia/tasks/future/stack-skill-schema-evolution/004B-skill-binding-mcp.md`
- Replacement task: none.

## Objective

Provide planner and adopter with a body-free MCP skill listing and a one-time,
project-owned skill binding operation. Keep `implement_stack` as the first,
fixed materialization phase for the minimum agent and stack skill set; let
planner/adopter bind additional project-context skills in a second phase,
materialize those additions, and hand off with an explicit harness restart and
selection of `architect`.

## Approved decisions and current facts

- The registry/package schema and the internal `SkillSummary` projection are
  inputs from 004A and are not redesigned here.
- Automatic composition is limited to agent-base skills and skills directly
  required by the explicit stack. Stack-derived skills are routed to relevant
  component agents rather than copied to every generated agent.
- API skills are not automatically selected merely because Java or another
  language is selected. Usage, renderer, integration, external-technology, and
  other contextual choices are not inferred by `implement_stack`.
- `applies_to` describes automatic stack selection only. It is not a semantic
  restriction on a planner/adopter binding.
- Only `identity` skills are excluded from project binding. Both `definition`
  and `contextual` skills may become project-core bindings when the
  planner/adopter and operator choose them.
- `compatible_roles` is advisory metadata for discovery, not a binding
  rejection rule. The binding operation still validates that the target agent
  exists and that declared dependencies/conflicts are structurally valid.
- Bindings are project configuration, not a second coordination store. They are
  persisted in the existing `.harpia/project.yml` under the decided strict
  project-configuration field. The operation is one project-onboarding action:
  an identical retry is safe, while a divergent later binding requires an
  explicitly designed reconfiguration operation and is outside this task.
- `harpia init` bootstraps planner/adopter and does not consume bindings.
  `dev setup` remains the fixed Harpia contributor setup and does not consume
  project bindings.
- `implement_stack` is the first phase. `bind_skills` is a distinct second
  phase that persists the project binding and materializes the selected
  additions through the existing bounded materialization boundary. The current
  harness session is not assumed to hot-reload; the final handoff must tell the
  operator to restart the harness and choose `architect`.
- No backward-compatibility or migration path is required for the new binding
  shape or generated artifacts.
- The future 006 task now contains a required review of existing usage and
  rendering skills. No 006 skill content is changed by this task.

## Scope and non-goals

### Included

- A project-independent, body-free `list_skills` MCP operation exposing the
  frozen metadata projection with classification, activations, applicability,
  advisory role metadata, dependencies, and conflicts.
- An exact-instance-bound `bind_skills` MCP operation accepting one target
  agent and one or more skill IDs, with deterministic project configuration
  persistence and second-phase native materialization.
- Typed engine requests, use cases, dispatcher wiring, translators, closed MCP
  input/output schemas, and sanitized validation-boundary registration.
- A bound composition group that can contain definition and contextual skills,
  preserving deterministic order and permission-plan separation.
- Updates to the existing skill composition and agent/materialization paths so
  the fixed `implement_stack` phase and the second `bind_skills` phase share
  the same canonical materialization logic without changing effective
  permissions.
- Planner/adopter contract updates: inspect, list, propose, obtain explicit
  user confirmation, bind, complete materialization, and issue the restart/
  `architect` handoff. Neither agent writes project files directly.
- Focused tests for project configuration, flexible bindings, composition,
  two-phase materialization, MCP contracts, planner/adopter contracts, and
  permission preservation.

### Excluded

- Changes to the registry schema, skill bodies, package contents, catalog
  entities, catalog selectors, or stage-006 skill content.
- Automatic semantic inference of whether a skill is appropriate for a project,
  framework, language, or target agent.
- Automatic API, renderer, rendering-mode, external-technology, batch, worker,
  or CLI selection from a stack language or framework.
- A second binding file, a separate `update_stack` operation, harness hot
  reload, or dynamic external skill loading.
- `harpia init` or `dev setup` consumption of project bindings.
- Backward-compatible migration of old binding formats or old generated
  artifacts.
- Changes to the effective permission model.

## Permitted files

- `src/harpia/engine/use_cases/` (new listing/binding use cases)
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/config/project_config.py` and related project-config loading/
  serialization code needed for the project-owned binding field
- `src/harpia/skills/composition.py`
- `src/harpia/skills/contextual.py` and related typed selection models only as
  needed for the bound composition group
- `src/harpia/agents/planning.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `libraries/agents/planner.md`
- `libraries/agents/adopter.md`
- Focused tests covering the included behavior

Do not modify `libraries/skills/registry.yml`, catalog resources, skill
package bodies, or stage-006 content in this task.

## Acceptance criteria

- [ ] `list_skills` returns all registered skill metadata without bodies and
      does not require a project instance.
- [ ] `bind_skills` resolves the exact local instance before reading or
      writing project state and validates target agent and skill IDs before
      applying any write.
- [ ] `definition` and `contextual` skills can be project-bound; `identity`
      skills cannot be rebound through this operation.
- [ ] `applies_to` and `compatible_roles` do not reject a confirmed semantic
      binding; declared dependencies and conflicts remain enforced.
- [ ] Project bindings are stored in `.harpia/project.yml` deterministically;
      an identical retry is idempotent and a divergent second binding fails
      closed without a silent replacement.
- [ ] `implement_stack` materializes only the fixed minimum automatic set in
      phase one and does not infer usage-mode or API skills.
- [ ] `bind_skills` materializes the confirmed bound skills and links them to
      their explicit target agents in the configured harness during phase two.
- [ ] The materialized agent/skill composition preserves permission plans and
      the operation never broadens effective permissions.
- [ ] The planner/adopter contracts contain the two-phase flow, explicit user
      confirmation, and the restart-harness/choose-`architect` handoff.
- [ ] `harpia init` and `dev setup` behavior remains outside binding
      consumption, and no registry, catalog, package, or skill-body file is
      changed.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_project_config.py tests/test_agent_skill_bindings.py tests/test_hierarchical_skill_planning.py tests/test_skill_materialization.py tests/test_mcp_skills.py tests/test_agent_materialization.py tests/test_planner_materialization.py tests/test_init.py tests/test_dev_setup.py -q`
- Add focused binding/MCP tests as needed; the implementer runs only the
  focused perimeter tests and does not run the complete repository suite.

### Architect full-suite gate

- `uv run pytest`

### Other checks

- `uv run ruff check .`
- `uv run mypy`

The architect records exact commands, exit codes, warnings, and available
duration evidence. Reviewers and gates use this evidence and do not rerun the
repository suite by default.

## Delegation and review

- Named implementer: `backend-developer`.
- Mandatory independent reviewers: `reviewer` and `reviewer-2`.
- Optional gates are selected by Harpia MCP `select_gates` from the currently
  available canonical registered gate IDs. The operator requested to inspect
  the selector result before giving final launch authority.
- Final handoff: `context-reviewer` after implementation, perimeter tests,
  architect full-suite verification, and independent reviews; the architect
  validates the context diff before any promotion.

## Reviewer model resolution

- Operation: `resolve_reviewer_models`
- Harness: `OpenCode`
- Semantics: distinct
- `reviewer`: requested `mimo/mimo-V2.6-pro`, source `installation`,
  materialized status `matched`; harness attestation not returned.
- `reviewer-2`: requested `openai/gpt-5.6-luna`, source `installation`,
  materialized status `matched`; harness attestation not returned.
- Cross-family diversity is disclosed from the resolver's distinct assignment;
  launched-session attestation remains unavailable.
- Launch limitation: the harness rejected the resolver's exact
  `reviewer` model ID `mimo/mimo-V2.6-pro` as unavailable. The local model
  catalog exposes `mimo/mimo-v2.6-pro`, but no normalization or substitution
  has been authorized. `reviewer` is therefore not launched or attested yet;
  operator disposition is required.

## Gate selection record

- Operation: `select_gates`
- Resolved instance: `inst_fcdde3ecbb114856b2296cc61e4cd3e6`
- Resolved root: `/home/kerestes/Documentos/Emporio_Mkt/git/Harpia`
- Answers:
  - `http-api-reviewer`: no
  - `mcp-protocol-reviewer`: yes
  - `dba-reviewer`: no
  - `screen-design-reviewer`: no
  - `system-design-reviewer`: yes
  - `qa-regression-reviewer`: yes
  - `auth-and-secrets-reviewer`: yes
  - `cli-reviewer`: no
  - `performance-reviewer`: no
  - `concurrency-reviewer`: no
  - `observability-reviewer`: no
  - `filesystem-reviewer`: yes
  - `security-reviewer`: yes
- Tool-suggested gates: `mcp-protocol-reviewer`, `system-design-reviewer`,
  `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `filesystem-reviewer`,
  `security-reviewer`
- Operator-selected gates: `mcp-protocol-reviewer`, `filesystem-reviewer`,
  `system-design-reviewer`
- Unclear gates: none.
- Tool confirmation required: false.
- Operator launch confirmation: explicit selection received on 2026-12-13;
  the operator narrowed the tool suggestion to the three listed gates.

## Verification evidence

- Implementer perimeter:
  `uv run pytest tests/test_project_config.py tests/test_agent_skill_bindings.py tests/test_hierarchical_skill_planning.py tests/test_skill_materialization.py tests/test_mcp_skills.py tests/test_agent_materialization.py tests/test_planner_materialization.py tests/test_init.py tests/test_dev_setup.py -q`
  — exit 0, 285 passed, 9m40s.
- Implementer lint:
  `uv run ruff check .` — exit 0.
- Implementer types:
  `uv run mypy` — exit 0.
- Architect full suite:
  `uv run pytest` — exit 1, 1528 passed, 2 failed in 11m46.74s.
  Failures:
  - `tests/test_architect_cycle_contract.py::test_readme_mcp_contracts_match_implemented_tools`
    — README MCP contract text does not match the existing contract assertion.
  - `tests/test_context_review_bootstrap.py::test_onboarding_agents_handoff_and_request_independent_context_reviews`
    — planner/adopter contract no longer contains the required
    `explicit context-bootstrap prompt` wording.
- Progression: blocked before review launch. No reviewer or optional gate may
  be launched until an authorized correction is applied and the complete
  suite is rerun.

## Authorized corrective scope

- On 2026-12-14 the operator authorized a limited correction after the
  architect suite failure.
- The MCP contract assertion was aligned with the sibling repository's
  correction: the contract is verified in `docs/mcp-interface.md`, not by
  duplicating the interface table in `README.md`. This correction is intended
  to avoid merge divergence with `../Harpia_Skills`.
- The adopter contract was restored to contain the exact phrase
  `explicit context-bootstrap prompt`; the context-reviewer bootstrap remains
  an essential required project step and was not removed or weakened.
- Corrective files: `tests/test_architect_cycle_contract.py` and
  `libraries/agents/adopter.md`.
- The complete architect suite must be rerun before any review launch.

## Review submissions and consolidation

- `resume_findings` returned five participants actually present:
  - `reviewer`: 5 findings, report persisted at
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B/reviewer.md`,
    submission SHA-256
    `fb21f36023bbf39f376451a91ca4cc584d61667d2a4afba1a1cf800eed8ff0ba`.
  - `reviewer-2`: 1 finding, report persisted at
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B/reviewer-2.md`,
    submission SHA-256
    `73d78df829f306d1c3d5d720f589e9d5b1744349c1c808fcc0a5f5ba1c052`.
  - `mcp-protocol-reviewer`: 1 finding, report persisted at
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B/mcp-protocol-reviewer.md`,
    submission SHA-256
    `967b6a5485bcd9e722fecfa53dc9225a57aea29f92c60a6e69fafe255624c31f`.
  - `filesystem-reviewer`: 3 findings, report persisted at
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B/filesystem-reviewer.md`,
    submission SHA-256
    `d17abf5d2c928fd02e1fabaeec4c6075ac0be6b41dc37b03a5e2eae7b6af880b`.
  - `system-design-reviewer`: 1 finding, report persisted at
    `.harpia/tasks/findings/HARPIA-SKILL-BINDING-MCP-004B/system-design-reviewer.md`,
    submission SHA-256
    `9342eb166b5ca172d3306bc0639c40f8e0331bad03eb6859a81a2bec998be4ee`.
- The initial advisory submission was malformed because it omitted the
  advisory `content` field; it returned `human_review_required` with
  `finding_malformed` and no automatic action.
- The corrected advisory submission returned `human_review_required` for all
  ten consolidated entries, with no automatic correction or promotion.
  Diagnostics were primarily `review_context_unavailable`; this advisory
  result is not acceptance, rejection, correction, or promotion evidence.
- The reviewer model record is corrected: `reviewer` relaunched successfully
  with operator-authorized normalized request `mimo/mimo-v2.6-pro`, derived
  from resolver value `mimo/mimo-V2.6-pro`; harness attestation was not
  returned and is not claimed.

## Operator disposition: corrective cycle requested

- On 2026-12-14 the operator requested correction of all confirmed findings
  before any new review cycle.
- The operator approved the following correction axes:
  1. **Binding lifecycle and idempotency:** preserve identical retries,
     reject divergent reconfiguration, and block `implement_stack` after a
     completed `bind_skills` through an explicit project marker.
  2. **Two-phase composition:** preserve the complete phase-one approved-stack
     composition when binding phase two, and keep project inventory/native
     materialization consistent.
  3. **Filesystem safety and ownership:** reject symlinks/special files before
     reads, replace existing generated agent files only when their current
     bytes are byte-identical to the canonical generated baseline, preserve
     user-modified files with a closed conflict, and address the project
     configuration write-boundary race.
  4. **Contract and evidence completeness:** document `list_skills` and
     `bind_skills` in `docs/mcp-interface.md` and add focused tests for
     definition binding, bound permission preservation, composition order,
     planner/adopter handoff, and the lifecycle marker.
  5. **Governance records:** align the permitted-file perimeter and record the
     operator-authorized reviewer-model normalization and unattested status.
- The inventory finding is resolved by the explicit lifecycle marker contract:
  after `bind_skills` succeeds, a later `implement_stack` call must fail
  closed rather than silently rebuild phase-one inventory.
- The corrective implementer may be called repeatedly. After each implementer
  result, the architect must inspect the full diff and run the declared
  correction checks before any review launch. If any axis remains incomplete,
  append the remaining correction scope and call the implementer again.
- The same optional gates selected for this cycle are authorized for the
  eventual corrective review: `mcp-protocol-reviewer`,
  `filesystem-reviewer`, and `system-design-reviewer`. This authorization
  does not launch them before the architect's correction analysis is complete.

## Final architect verification evidence

- Corrected architect full suite:
  `uv run pytest` — exit 0, 1530 passed, 12m27.39s.
- Architect lint:
  `uv run ruff check .` — exit 0, all checks passed.
- Architect types:
  `uv run mypy` — exit 0, no issues found in 102 source files.
- The initial full-suite failure and the authorized correction remain recorded
  above; the corrected run is the current gate evidence.
- Application and test files are now frozen for review. Later changes to those
  files invalidate this evidence and require another architect-owned full-suite
  run.
