---
signature_version: 2
task_id: HARPIA-STACK-AGENT-SKILLS-001
kind: standard
status: deprecated
date: '2026-12-04'
module: engine, agents, skills, config, mcp
objective: Implement implement_stack to validate supported backend-only, frontend-only,
  and combined stacks and materialize their required project agents and skills for
  OpenCode, Codex, and Claude Code.
scope_summary: Add typed stack validation, declarative agent selection, native materialization,
  and project.yml agent inventory; ensure security and context reviewers and select
  domain reviewers conditionally.
keywords:
- agents
- catalog
- frontend
- harness
- mcp
- reviewers
- skills
- stack
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-001.md
accepted_findings: []
result_summary: Implementation stopped after only frontend-only stack-plan model and
  resolver changes. Independent reviews confirmed that the implement_stack workflow
  and most acceptance criteria were not delivered.
verification_summary: 'Fresh checks: focused suite 102 passed; full suite 401 passed;
  Ruff, mypy (79 files), wheel build, and diff check passed. The declared MCP test
  exited 4 because tests/test_mcp_implement_stack.py is absent. Reviewer and QA/gate
  reports are recorded in the archived task.'
source_path: .harpia/tasks/current.md
---

# Task: Implement stack agent and skill materialization

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-04"
    authorized_by: operator
    scope: "Task-header normalization only: the architect constructs the version-2 header directly from the checked-in task-signing contract because Harpia MCP sign_task is unavailable."
    skipped_stages:
      - sign_task-mcp-call
    reason: "The operator explicitly instructed the architect to sign the task directly. Header fields, normalization, keyword bounds, and YAML shape were checked against src/harpia/tasks/signing.py; no MCP signing result was produced."
```

## Status and authorization

- Status: active; implementation authorized
- Type: standard
- Authorization: The operator approved the final implement_stack proposal and explicitly authorized launching the canonical development cycle on 2026-12-04. The operator explicitly authorized the architect to construct the task header directly when Harpia MCP signing was unavailable.
- Origin task: none
- Replacement task: none
- Optional gate selection: The operator explicitly selected `qa-engineer` and `mcp-specialist`. Harpia MCP `select_gates` was unavailable; this selection is the operator's choice, not an automated selector/Ollaya result.

## Objective

Implement `implement_stack` as a typed engine use case and MCP tool. It validates the operator-approved stack selection and creates only its applicable project agents and native skill resources. Persist the project agent inventory in `.harpia/project.yml`, including always-on reviewers and skills, so the project architect can determine which agents are available.

## Context and approved decisions

- Relevant context read: `AGENTS.md` and `.harpia/context/{index,current_state,architecture,modules,decisions}.md`.
- No unrelated `.harpia/tasks/current.md` existed when this task was created.
- Existing code includes typed `ApprovedStackPlan`, catalog-backed skill resolution, agent/skill registries, role-based skill composition, a bounded project writer, skill materialization for all three harnesses, and reviewer-only native agent materialization.
- Current `ApprovedStackPlan` requires backend language and cannot represent frontend-only projects. No approved complete-stack manifests or starter templates exist.
- Valid selections may be backend-only, frontend-only, or both. Framework, frontend, and database selections are optional. No framework and no primary database are represented as explicit approved selections where the catalog provides sentinels. Do not infer missing technology choices.
- Support OpenCode, Codex, and Claude Code. Render required skill IDs in each native agent definition. Claude Code supports a `skills` preload field; OpenCode and Codex receive explicit required-skill instructions in agent content and the native skill resource. Do not claim identical automatic preload behavior across harnesses.
- `reviewer` and `reviewer-2` remain available for all implemented stacks and receive relevant selected-stack skills.
- `security-reviewer` and `context-reviewer` are always-on project agents. Ensure each agent and canonical skill exists. Preserve a valid existing native agent without rewriting it; still ensure its required skill resources and project inventory exist.
- Add `design-reviewer` only for frontend stacks. Add `database-reviewer` for a selected primary database or auxiliary store. Attach relevant stack skills to reviewers. Select `backend-developer`, `frontend-developer`, and `database-specialist` only for applicable components.
- Canonical definitions remain in `libraries/agents/registry.yml` and `libraries/skills/registry.yml`. `.harpia/project.yml` is the project-specific inventory; native files are materialized outputs, not the source of truth.
- Do not reuse the existing `ProjectConfig.agents` field, which stores harness/model declarations. Add a distinct, strictly validated inventory field and preserve existing metadata.
- Do not create application directories, starter files, source code, dependency files, or run project commands. Parent directories needed only for native agent/skill files may be created.
- User explicitly selected optional gates `qa-engineer` and `mcp-specialist`. The reviewer pair and final context-reviewer remain required.
- Harpia MCP `sign_task` and `select_gates` were unavailable. The operator authorized manual task-header normalization; the gate choice is the operator's explicit selection. Do not claim MCP signing or automated gate-selection evidence.

## Scope and non-goals

### Included

- Evolve the typed stack model and resolver for backend-only, frontend-only, and combined selections with catalog validation.
- Define and validate declarative component-to-agent mappings and resolve canonical skills per agent.
- Add typed `ImplementStackRequest`, result, errors, engine use case, and explicit dispatcher route.
- Add a thin MCP `implement_stack` tool and typed translation/presentation for the approved stack selection and harness.
- Generalize native project-agent materialization for all three harnesses; include each agent's required skill IDs in its native definition.
- Materialize portable skills through the existing bounded writer.
- Add a distinct project-level agent inventory to `ProjectConfig` and `templates/project/.harpia/project.yml`; update initialization to record initially materialized reviewer/adopter agents.
- Make ensure behavior idempotent. Preserve valid existing native agent targets; create missing required agents/skills; report preserved/conflicting targets deterministically.
- Always ensure security/context reviewers and canonical skills; conditionally materialize design/database reviewers.
- Add focused coverage for stack shapes, agent/skill mapping, all harnesses, inventory, reviewer conditions, existing targets, idempotency, confirmation/write failure, MCP, and init.
- Update relevant factual context after verified implementation via final context-reviewer handoff.

### Excluded

- Application source/folder creation, starter templates, dependency manifests, or build/run commands.
- Stack recommendation, inferred technology choices, new technologies, or compatibility/version guarantees not represented by the current catalog.
- Importing/reconciling arbitrary user edits from native harness files.
- Changing permission semantics, executing agents or project-defined commands, or adding a CLI command.
- Silently replacing native agent/skill files. Existing native agents are preserved.
- Automated MCP gate-selector classification; the operator explicitly selected the gates.
- Commit or push.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, `decisions.md`
- `src/harpia/skills/{models,planning,composition,materialization}.py`
- `src/harpia/agents/{models,loader,planning,materialization}.py`
- `src/harpia/catalog/models.py`
- `catalog/stacks/technologies.yml`
- `src/harpia/config/project_config.py`
- `templates/project/.harpia/project.yml`
- `src/harpia/engine/{requests,dispatcher}.py`
- `src/harpia/engine/use_cases/implement_stack.py` (new)
- `src/harpia/adapters/mcp/{contracts,translator,server}.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- Focused test files under `tests/` for the behaviors above. Record any additional exact test path here before creating it.

No other files may be changed without an explicit operator-approved scope amendment.

## Acceptance criteria

- [ ] Accept supported backend-only, frontend-only, and combined selections; reject an empty selection and invalid catalog relationships.
- [ ] Framework, frontend, and storage remain optional; explicit no-framework/no-primary-database sentinels do not load sentinel skills.
- [ ] Never infer technologies, agents, or skills from descriptions, aliases, model output, or absent selections.
- [ ] Component-to-agent selection is declarative, validated against the agent registry, and deterministic.
- [ ] Each generated native agent lists canonical required skill IDs, and each required skill is available in that harness's skill directory.
- [ ] Tests cover OpenCode, Codex, and Claude Code formats; do not represent Codex/OpenCode prompt instructions as native preload fields.
- [ ] The general reviewer pair is always represented and receives relevant selected-stack skills.
- [ ] Security/context reviewers are always ensured with canonical role skills. Preserve existing valid files; ensure missing skill resources and inventory entries regardless.
- [ ] `design-reviewer` is absent without frontend and present with frontend; `database-reviewer` is absent without primary/auxiliary storage and present with it.
- [ ] Backend, frontend, and database implementation agents are selected only for applicable components.
- [ ] Project YAML records agent IDs and resolved skills separately from existing model declarations. Init records its initial materialized agents.
- [ ] Repeating the operation with the same project/stack/harness is idempotent and preserves existing user files.
- [ ] Writes are root-contained and applied through the bounded writer after the required approval boundary; failures are not reported as success.
- [ ] Engine and MCP use shared typed requests; MCP input/output validation is tested.
- [ ] No application folders/files, templates, dependency files, or project commands are created/run.
- [ ] Implementer and architect run all declared verification; record exact commands, exit codes, warnings, and limitations.

## Verification

- `uv run pytest tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py tests/test_agent_skill_bindings.py tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_skill_materialization.py tests/test_project_config.py tests/test_init.py`
- `uv run pytest tests/test_mcp_implement_stack.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `uv build --wheel --out-dir /tmp/opencode/harpia-implement-stack-build`
- `git diff --check`

Create `tests/test_mcp_implement_stack.py` if absent. Do not omit a declared command silently; report environment blockers and exit codes.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; launch independently and keep initial reports isolated.
- Optional gates selected by operator: `qa-engineer`, `mcp-specialist`.
- Gate selection source: direct operator choice; MCP `select_gates` unavailable. No automated/Ollaya classification is claimed.
- Context reviewer: required after implementation, tests, and code review, before promotion.
- Report actual reviewer model-family availability; do not claim diversity without evidence.

## Worktree plan

Not parallelized. Stack request/resolution, project inventory, and three-harness rendering share contracts and files.

## Risks and open decisions

- Native skill activation differs. Test serialized artifacts and distinguish required prompt instructions from Claude's documented preload field.
- Strict project configuration forbids unknown fields; inventory updates must preserve and validate existing project metadata.
- Existing agent files may be user-edited. Preserve them; path existence alone does not prove generated content is current.
- Manual header normalization and direct gate selection are recorded process limitations, not MCP-produced evidence.
- Review identified one unresolved edge case: whether `server-rendered` without a backend framework is a valid frontend-only selection. See `HARPIA-STACK-AGENT-SKILLS-001-MED-003`; it is pending operator disposition.

## Completion evidence

### Implementer report and architect verification

- The implementer reported incomplete delivery. Changes are limited to
  `src/harpia/skills/models.py`, `src/harpia/skills/planning.py`, and
  `tests/test_approved_stack_planning.py`. The changes allow frontend-only stack
  plans and reject plans with neither backend nor frontend selections.
- Not implemented: `implement_stack`, agent selection/materialization, skill
  binding/materialization changes, project agent inventory, initialization
  inventory changes, MCP contract/adapter, and MCP-specific tests.
- Architect independently inspected the diff and reran:
  - `uv run pytest tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py tests/test_agent_skill_bindings.py tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_skill_materialization.py tests/test_project_config.py tests/test_init.py`
    — exit 0; 102 passed.
  - `uv run pytest tests/test_mcp_implement_stack.py` — exit 4; test file does
    not exist.
  - `uv run pytest` — exit 0; 401 passed.
  - `uv run ruff check .` — exit 0; all checks passed.
  - `uv run mypy` — exit 0; no issues in 79 source files.
  - `uv build --wheel --out-dir /tmp/opencode/harpia-implement-stack-build`
    — exit 0; wheel built successfully.
  - `git diff --check` — exit 0; no output.
- An initial local header byte-serialization comparison exited 1 because the
  manually constructed YAML folded lines differed from canonical line wrapping.
  The task header was adjusted and then validated successfully against the local
  `sign_task`/`serialize_header` implementation. No MCP signing result exists.
- No application/harness behavior was verified, since the corresponding
  implementation is absent. No commit or push was performed.

### Independent review and gates

- `reviewer` independently confirmed the missing primary workflow as High.
  Independently reran the focused tests (102 passed), the missing MCP test
  (exit 4), and `git diff --check` (exit 0); did not rerun other checks.
- `reviewer-2` independently confirmed the missing workflow, the missing MCP
  test, and uncovered untested resolver branches and stack-shape edge cases.
  Fresh results: focused 102 passed; target MCP test exit 4; full suite 401
  passed; Ruff, mypy (79 files), wheel, and diff check exit 0.
- `qa-engineer` independently confirmed that the required workflow is absent.
  Fresh results match the architect's 102 focused tests, 401 full tests, missing
  MCP test exit 4, Ruff, mypy, wheel, and diff-check results.
- `mcp-specialist` confirmed the required MCP input, translator, presenter,
  engine request/route, and focused test are absent; MCP test exits 4.
- The reports were initially isolated. The reviewer pair was launched
  independently. `reviewer-2` reported model family `mimo`; `reviewer` and the
  implementer's model-family identity are not confirmed here, so full
  cross-family diversity is not claimed.
- Selected gates were `qa-engineer` and `mcp-specialist`, explicitly chosen by
  the operator. MCP `select_gates` was unavailable; no automated/Ollaya gate
  selection evidence is claimed.

## Deviation report and operator disposition

Findings are ordered by severity. The task is incomplete; no promotion or
context-reviewer handoff is requested before operator disposition.

### High — HARPIA-STACK-AGENT-SKILLS-001-HIGH-001 — Core implement_stack delivery absent

- **Source:** Implementer report; independent reports from `reviewer`,
  `reviewer-2`, `qa-engineer`, and `mcp-specialist`; architect repository
  inspection.
- **File and line:** `.harpia/tasks/current.md:57, 80-90, 122-137`; required but
  absent `src/harpia/engine/use_cases/implement_stack.py` and
  `tests/test_mcp_implement_stack.py`.
- **Violated criterion:** Task objective and acceptance criteria requiring a
  typed use case/MCP tool, agent and skill materialization, inventory/init
  integration, reviewer selection, and associated tests.
- **Evidence:** The working diff changes only the stack model, stack skill
  resolver, and one focused test. There is no `ImplementStackRequest` or
  `implement_stack` implementation in `src/`; the MCP adapter, project
  inventory, and initialization are unchanged. The declared MCP test command
  exits 4 because the file is absent.
- **Cause:** Only the first stack-model/resolver slice was implemented.
- **Impact:** The operator-facing capability and most acceptance criteria are
  not delivered. The passing suite and build do not test missing behavior.
- **Potential solution:** Complete the already approved task scope and focused
  tests, or obtain an explicit scope amendment.
- **Disposition:** Confirmed, blocking. Await operator decision; no automatic
  correction or promotion.

### Medium — HARPIA-STACK-AGENT-SKILLS-001-MED-002 — New resolver branches lack focused tests

- **Source:** Independent `reviewer-2` report; architect inspection.
- **File and line:** `src/harpia/skills/planning.py:141-151`;
  `src/harpia/skills/models.py:201-205`;
  `tests/test_approved_stack_planning.py:189-199`.
- **Violated criterion:** Task lines 89 and 137 require focused stack-shape
  coverage and verification of declared behavior.
- **Evidence:** The added test covers frontend-only success and empty-plan
  rejection, but does not test runtime without backend, framework without
  backend, or frontend technology without rendering mode.
- **Cause:** The single added test exercises only part of the newly added
  validation paths.
- **Impact:** New rejection/validation branches can regress without a focused
  test; the partial implementation's test coverage is incomplete.
- **Potential solution:** Add explicit model/resolver tests for each new branch
  before considering the partial slice complete.
- **Disposition:** Confirmed; remains for a corrective cycle or other
  operator-authorized work.

### Medium — HARPIA-STACK-AGENT-SKILLS-001-MED-003 — Server-rendered frontend-only selection is unresolved

- **Source:** Independent `reviewer-2` report.
- **File and line:** `src/harpia/skills/models.py:193-205`;
  `src/harpia/skills/planning.py:155-181`;
  `catalog/stacks/technologies.yml:108-124`.
- **Violated criterion:** Acceptance criterion at task line 122 requires invalid
  catalog relationships to be rejected; the approved frontend-only contract
  does not specify whether this particular rendering mode can stand alone.
- **Evidence:** A plan with only `frontend_rendering_mode="server-rendered"`
  passes model validation and resolves a `server-rendered` skill. The catalog
  has no frontend technology IDs for this mode, while framework-specific
  server-rendering validation runs only when a backend framework is present.
- **Cause:** Existing resolver validates server-rendering compatibility only
  for a selected backend framework, and does not define the meaning of this
  mode in a frontend-only plan.
- **Impact:** `implement_stack` could accept a frontend-only selection that
  names server rendering without a catalog-defined rendering technology or
  backend framework.
- **Potential solution:** Operator decision: reject this shape unless a
  supported backend framework is selected, or explicitly define it as a valid
  partial frontend selection and add tests.
- **Disposition:** Pending operator decision; not resolved by the current
  changeset.

### Low — HARPIA-STACK-AGENT-SKILLS-001-LOW-004 — Runtime-without-backend diagnostic is misleading

- **Source:** Independent `reviewer-2` report.
- **File and line:** `src/harpia/skills/planning.py:141-145`.
- **Violated criterion:** No direct acceptance failure; limited diagnostic
  quality on an invalid stack selection.
- **Evidence:** A frontend selection with `runtime="nodejs"` raises a mismatch
  message saying the runtime does not belong to backend language `None`, rather
  than saying a runtime requires a backend language.
- **Cause:** One error branch combines the missing-language and
  runtime/language-mismatch conditions.
- **Impact:** An adapter may present a confusing validation error.
- **Potential solution:** Split the missing-language condition into a specific
  “runtime requires a backend language” error.
- **Disposition:** Confirmed, non-blocking; defer unless included in an
  operator-authorized corrective scope.

### Low — HARPIA-STACK-AGENT-SKILLS-001-LOW-005 — Invalid storage-only plan reports as empty

- **Source:** Independent `reviewer-2` report; task contract comparison.
- **File and line:** `src/harpia/skills/models.py:193-200`;
  `.harpia/tasks/current.md:65, 122`.
- **Violated criterion:** No direct selection-behavior failure: the approved
  task requires a backend language or frontend selection. The diagnostic
  wording is imprecise for a non-empty storage-only request.
- **Evidence:** A plan containing a database selection but no backend/frontend
  component is rejected with “at least one component must be selected.”
- **Cause:** The validator's message does not name which component kinds
  satisfy the requirement.
- **Impact:** A client may interpret the error as an empty request rather than
  a missing backend/frontend selection.
- **Potential solution:** State that a valid stack requires a backend language
  or a frontend selection.
- **Disposition:** Confirmed limited diagnostic issue; no operator decision
  needed because storage-only is outside the approved backend/frontend stack
  shapes.

### Informational — HARPIA-STACK-AGENT-SKILLS-001-INFO-006 — Partial model/resolver slice is clean under checks run

- **Source:** Independent `reviewer-2` report and architect verification.
- **File and line:** `src/harpia/skills/models.py:165-205`;
  `src/harpia/skills/planning.py:131-153`.
- **Violated criterion:** None.
- **Evidence:** The partial change is limited to the approved stack model,
  resolver, and focused test; the full suite, Ruff, mypy, wheel build, and diff
  check passed. The frontend-only case is covered.
- **Cause:** Not applicable.
- **Impact:** No regression or unsafe side effect was identified in the
  delivered slice; this does not establish completion of the task.
- **Potential solution:** None for this observation.
- **Disposition:** Informational; does not reduce or resolve the High finding.

## Operator disposition

The operator authorized a corrective cycle. Accepted findings are listed in the
replacement task header and body. This origin task is preserved as deprecated;
its original deviation evidence remains unchanged above.

## Deprecation and corrective task linkage

- Status: deprecated after operator-authorized correction request on 2026-12-04.
- Replacement: `.harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-001.md`
- Accepted findings transferred to the corrective task:
  `HARPIA-STACK-AGENT-SKILLS-001-HIGH-001`,
  `HARPIA-STACK-AGENT-SKILLS-001-MED-002`,
  `HARPIA-STACK-AGENT-SKILLS-001-MED-003`,
  `HARPIA-STACK-AGENT-SKILLS-001-LOW-004`, and
  `HARPIA-STACK-AGENT-SKILLS-001-LOW-005`.
- Informational finding `HARPIA-STACK-AGENT-SKILLS-001-INFO-006` is not a
  corrective finding and was not transferred.
- Original implementation, verification, independent reports, and deviation
  evidence above are preserved.
