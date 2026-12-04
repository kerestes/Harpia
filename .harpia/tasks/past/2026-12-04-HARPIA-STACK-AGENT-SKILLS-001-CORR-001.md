---
signature_version: 2
task_id: HARPIA-STACK-AGENT-SKILLS-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-04'
module: engine, agents, skills, config, mcp
objective: Complete the approved implement_stack workflow and correct its accepted
  review findings.
scope_summary: Finish stack validation, engine/MCP implementation, three-harness agent/skill
  materialization, project inventory/init, and accepted validation diagnostics/tests.
keywords:
- agents
- corrective
- implement-stack
- mcp
- reviewers
- skills
origin_task: .harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001.md
replacement_task: .harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-002.md
accepted_findings:
- harpia-stack-agent-skills-001-high-001
- harpia-stack-agent-skills-001-low-004
- harpia-stack-agent-skills-001-low-005
- harpia-stack-agent-skills-001-med-002
- harpia-stack-agent-skills-001-med-003
result_summary: Corrective slice implemented the accepted model/resolver changes and
  tests but remained incomplete. High-001 and MED-003 remain unresolved; the hybrid
  frontend-only coverage finding was added to the replacement scope.
verification_summary: 'Fresh checks: focused suite 106 passed; full suite 405 passed;
  Ruff, mypy (79 files), wheel build, and diff check passed. The declared MCP test
  exited 4 because tests/test_mcp_implement_stack.py is absent. Independent reviews
  and gates confirm the core workflow is missing.'
source_path: .harpia/tasks/current.md
---

# Task: Complete implement_stack corrective findings

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-STACK-AGENT-SKILLS-001
    origin_task: .harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001.md
    accepted_findings:
      - HARPIA-STACK-AGENT-SKILLS-001-HIGH-001
      - HARPIA-STACK-AGENT-SKILLS-001-MED-002
      - HARPIA-STACK-AGENT-SKILLS-001-MED-003
      - HARPIA-STACK-AGENT-SKILLS-001-LOW-004
      - HARPIA-STACK-AGENT-SKILLS-001-LOW-005
```

## Status and authorization

- Status: active; corrective implementation authorized
- Type: corrective
- Authorization: The operator agreed to the proposed corrective scope and explicitly authorized launching this corrective cycle on 2026-12-04.
- Origin task: `.harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001.md`
- Replacement task: none
- Accepted findings: `HARPIA-STACK-AGENT-SKILLS-001-HIGH-001`,
  `HARPIA-STACK-AGENT-SKILLS-001-MED-002`,
  `HARPIA-STACK-AGENT-SKILLS-001-MED-003`,
  `HARPIA-STACK-AGENT-SKILLS-001-LOW-004`, and
  `HARPIA-STACK-AGENT-SKILLS-001-LOW-005`.
- Gate preference carried forward from explicit operator choice: `qa-engineer`
  and `mcp-specialist`. The current `select_gates` MCP call failed with
  “Unable to select gates for the supplied project”; therefore these gates
  remain the operator's explicit selection, not an automated selector/Ollaya
  result.

## Objective

Complete the approved `implement_stack` capability: validate backend-only,
frontend-only, and combined stacks; select and render applicable agents with
their required skills for OpenCode, Codex, and Claude Code; persist the project
agent inventory; and expose the use case through MCP. Correct the accepted
validation-test and diagnostic findings from the origin task.

## Context and approved decisions

- The origin task, implementation checkpoint, architect verification, and
  independent reviewer/gate reports are archived at
  `.harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001.md`.
- The origin task's only implementation changes are the partial
  `ApprovedStackPlan`/resolver frontend-only support and one focused test. Keep
  and complete this slice; do not describe the origin task as promoted.
- The operator accepted the proposed resolution of
  `MED-003`: `server-rendered` is invalid without a selected backend framework
  whose catalog entry supports server rendering. Other supported frontend-only
  selections remain valid. Enforce this through catalog-backed validation and
  tests.
- All original approved decisions remain: all three harnesses; backend-only,
  frontend-only, or combined plans; no application folder/source generation;
  declarative agent selection; project.yml agent inventory distinct from the
  existing model-declaration field; always ensure `security-reviewer` and
  `context-reviewer`; `design-reviewer` only for frontend; `database-reviewer`
  for primary or auxiliary storage; general reviewer pair always available and
  given relevant stack skills.
- `libraries/agents/registry.yml` and `libraries/skills/registry.yml` remain
  canonical resource registries. Native agent/skill files are generated outputs,
  not the project inventory source of truth.
- Skills are portable, but agent-skill activation differs by harness. Claude
  Code supports the native `skills` preload field; OpenCode and Codex require
  the required skill IDs/instructions in agent content and the skill resource
  to be present. Do not claim identical automatic preload behavior.
- Preserve existing native agent files; ensure missing skills and inventory
  entries even if an agent file already exists. Never silently replace an
  existing target.
- The operator selected `qa-engineer` and `mcp-specialist` in the origin cycle.
  Reconfirm/record their selection for this cycle; do not treat the original
  unavailable selector call as automated evidence.

## Scope and non-goals

### Included

- Complete the typed approved-stack model/resolver for catalog-valid backend,
  frontend, and combined selections. Preserve explicit canonical IDs, catalog
  relationship validation, and no-inference behavior.
- Reject `server-rendered` without a selected backend framework whose catalog
  entry declares supported server rendering.
- Add focused tests for frontend-only, backend-only, combined, empty, invalid
  relationships, rendering constraints, and the added fail-closed branches.
- Add a typed `ImplementStackRequest`, result, errors, engine use case, and
  explicit dispatch route.
- Add the thin MCP `implement_stack` contract, translator, tool, and structured
  result presentation.
- Add deterministic component-to-agent mappings and resolve canonical role and
  stack skills for each selected agent/reviewer.
- Materialize native agents and skills for OpenCode, Codex, and Claude Code.
  Include mandatory skill IDs in each native agent definition using the
  documented harness-specific mechanism.
- Ensure `reviewer`, `reviewer-2`, `security-reviewer`, and
  `context-reviewer`; preserve existing valid agent artifacts and ensure all
  required skill resources.
- Select `backend-developer`, `frontend-developer`, and `database-specialist`
  only for applicable stack components. Select `design-reviewer` only when
  frontend is present and `database-reviewer` when primary or auxiliary storage
  is selected.
- Add a strict project agent inventory field to `.harpia/project.yml`, separate
  from existing harness/model declarations. Record initial agents during
  initialization.
- Ensure repeat invocations are idempotent and all file writes use the bounded
  project writer with root containment, preservation, and accurate failure
  reporting.
- Correct the accepted runtime-without-backend and storage-only diagnostics.
- Add focused engine, catalog, agent, skill, project-config/init, writer, and MCP
  tests. Include regression coverage for all accepted findings.

### Excluded

- Application source folders/files, stack starter templates, dependency
  manifests, project command execution, or code generation.
- Adding catalog technologies or inventing compatibility/version guarantees.
- Replacing user-owned harness files or importing their edits into canonical
  Harpia resources.
- Changes to permission semantics, automated stack recommendation, or CLI
  integration.
- Any findings not listed in the signed `accepted_findings` metadata.
- Commit or push.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/context/current_state.md`, `architecture.md`, `modules.md`,
  `decisions.md` (only through the final context-reviewer handoff)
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
- Focused test files under `tests/`, including new
  `tests/test_mcp_implement_stack.py`. Record any additional exact test path
  before creating it.

No other files may be changed without an explicit operator-approved scope amendment.

## Acceptance criteria

- [ ] Valid backend-only, frontend-only, and combined stack shapes resolve;
  empty plans and invalid catalog relationships fail closed.
- [ ] `server-rendered` frontend selection without a supporting backend framework
  is rejected; catalog-valid client-rendered/hybrid frontend-only plans remain
  valid.
- [ ] Added model/resolver branches have direct focused regression tests,
  including runtime/framework without backend and frontend technology without a
  rendering mode.
- [ ] `implement_stack` is available through a typed engine request and thin MCP
  tool; MCP input/output validation and error boundaries are tested.
- [ ] Agent selection is deterministic and catalog/registry-backed. No
  description, alias, model output, or missing selection is used to infer a
  technology, agent, or skill.
- [ ] Every generated agent lists its canonical required skill IDs; required
  skills are available in the correct native location for each of the three
  harnesses.
- [ ] General reviewers are always represented with relevant selected-stack
  skills. Security/context reviewers and their canonical skills are always
  ensured. Existing valid native agent files are preserved.
- [ ] Design reviewer is selected only with frontend; database reviewer only
  with primary/auxiliary storage. Developer roles are selected only for
  applicable domains.
- [ ] Project YAML has a validated agent/skill inventory separate from model
  declarations, and `init` records its initial materialized agents.
- [ ] Repeating the operation is idempotent; project-root containment,
  preservation, and write-failure behavior are tested.
- [ ] No application folders/files, templates, dependency manifests, or project
  commands are created/run.
- [ ] All declared verifications run; exact outcomes and limitations are
  recorded. Do not claim MCP signing/gate selection evidence unless it exists.

## Verification

- `uv run pytest tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py tests/test_agent_skill_bindings.py tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_skill_materialization.py tests/test_project_config.py tests/test_init.py`
- `uv run pytest tests/test_mcp_implement_stack.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `uv build --wheel --out-dir /tmp/opencode/harpia-implement-stack-corr-001-build`
- `git diff --check`

Record exact commands, exit codes, warnings, and environment limitations.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated.
- Optional gates: operator-preferred `qa-engineer` and `mcp-specialist`, subject
  to the explicit operator selection. The current selector call failed; no
  automated classification is claimed.
- Context reviewer: required after implementation, tests, and review, before
  promotion.
- Report model-family identities where available; do not claim diversity without
  evidence.

## Worktree plan

Not parallelized. Stack, agent/skill composition, project inventory, and
three-harness rendering share contracts and files.

## Risks and open decisions

- Harnesses differ in how they load skills into agents; generated content must
  distinguish native preload from required prompt instructions.
- Project YAML is strict; preserve existing fields and validate inventory
  entries against canonical registries.
- Existing user-edited agent targets must remain preserved and reported.
- The operator's `server-rendered` decision is implemented for a missing
  framework but not for the `no-framework` sentinel; this remaining case is
  recorded as a deviation below.

## Completion evidence

### Implementer report and architect verification

- The implementer reported incomplete delivery. It added model/resolver
  validation and focused tests for backend/frontend selection shapes,
  runtime/framework without backend, server-rendered without backend framework,
  storage-only diagnostics, and frontend technology without rendering mode.
- Changed implementation files remain limited to
  `src/harpia/skills/models.py`, `src/harpia/skills/planning.py`, and
  `tests/test_approved_stack_planning.py`. The engine/MCP use case, agent/skill
  mapping and materialization, project inventory, and init integration remain
  absent.
- Architect independently ran:
  - The declared focused suite — exit 0; 106 passed.
  - `uv run pytest tests/test_mcp_implement_stack.py` — exit 4; file absent.
  - `uv run pytest` — exit 0; 405 passed.
  - `uv run ruff check .` — exit 0.
  - `uv run mypy` — exit 0; 79 source files.
  - `uv build --wheel --out-dir /tmp/opencode/harpia-implement-stack-corr-001-build`
    — exit 0.
  - `git diff --check` — exit 0.
- Architect also directly checked the unresolved sentinel case:
  `backend_language="python"`, `framework="no-framework"`,
  `frontend_rendering_mode="server-rendered"` resolves successfully to
  `("python", "server-rendered")`, contrary to the approved requirement.
  A hybrid frontend-only plan resolves to `("hybrid",)`, but no focused test
  covers that case.
- `opencode.jsonc` remains an untracked local file outside task scope and was not
  modified. No commit or push occurred.

### Independent reviewers and gates

- `reviewer` confirmed High-001 remains blocking and independently identified
  the `no-framework`/server-rendered gap under MED-003. It reran the focused
  suite (106 passed), the missing MCP test (exit 4), and `git diff --check`
  (exit 0).
- `reviewer-2` confirmed High-001 and MED-003 remain unresolved, reported the
  hybrid frontend-only focused-test gap, and found MED-002, LOW-004, and
  LOW-005 appear fixed. It ran focused tests (106 passed) and diff check (0);
  it did not rerun full suite, Ruff, mypy, or wheel.
- `qa-engineer` confirmed High-001 remains blocking and found the accepted
  stack-model corrections covered by tests. It independently ran focused
  (106 passed), full suite (405 passed), MCP test (exit 4), Ruff, mypy (79
  files), wheel, and diff check.
- `mcp-specialist` confirmed the MCP request/tool/translation/presentation and
  focused MCP test are still absent; the MCP test command exits 4.
- Reviewer reports were initially isolated. `reviewer-2` reported model family
  `mimo`; `reviewer` and implementer family identity are not confirmed, so full
  cross-family diversity is not claimed.
- The operator explicitly selected `qa-engineer` and `mcp-specialist`. The
  current `select_gates` MCP call failed with “Unable to select gates for the
  supplied project”; the gates are therefore recorded as the operator's choice,
  not automated selector/Ollaya output.

## Deviation report and operator disposition

Findings are ordered by severity. The task is incomplete; the operator has
authorized a replacement corrective task. No promotion or context-reviewer
handoff occurred.

### High — HARPIA-STACK-AGENT-SKILLS-001-HIGH-001 — Core implement_stack workflow remains absent

- **Source:** Implementer report; independent reports from `reviewer`,
  `reviewer-2`, `qa-engineer`, and `mcp-specialist`; architect inspection.
- **File and line:** `.harpia/tasks/current.md:67-73, 120-144, 189-205`;
  required but absent `src/harpia/engine/use_cases/implement_stack.py` and
  `tests/test_mcp_implement_stack.py`.
- **Violated criterion:** Task objective and acceptance criteria requiring a
  typed engine/MCP workflow, agent and skill materialization, project
  inventory/init integration, and tests.
- **Evidence:** The diff still changes only `ApprovedStackPlan`, its resolver,
  and focused tests. No `ImplementStackRequest`, use case, dispatcher route, MCP
  tool, materialization, or project inventory is present. The MCP test command
  exits 4 because its test file is absent.
- **Cause:** The corrective implementation again stopped at stack-plan
  validation/resolution.
- **Impact:** The operator-facing capability and most acceptance criteria remain
  undelivered; passing tests/build do not verify absent behavior.
- **Potential solution:** Complete the approved corrective scope in a new
  operator-authorized cycle.
- **Disposition:** Confirmed, blocking; no automatic follow-up cycle.

### Medium — HARPIA-STACK-AGENT-SKILLS-001-MED-003 — `no-framework` bypasses server-rendering validation

- **Source:** Independent reports from `reviewer` and `reviewer-2`; architect
  direct reproduction.
- **File and line:** `src/harpia/skills/planning.py:157-169`;
  `catalog/stacks/technologies.yml:51-61`.
- **Violated criterion:** Task lines 83-87 and 183-185 require server-rendered
  selection to have a selected backend framework whose catalog entry supports
  server rendering.
- **Evidence:** The resolver rejects an absent framework and explicit
  `supported: false`, but accepts
  `python` + `no-framework` + `server-rendered`, resolving
  `("python", "server-rendered")`. The `no-framework` entry has no
  `server_rendering` declaration.
- **Cause:** The guard treats the `no-framework` sentinel as a framework and
  only rejects an explicit unsupported declaration, not missing support
  metadata.
- **Impact:** A server-rendered plan without a catalog-supported backend
  renderer can pass validation.
- **Potential solution:** Require the selected framework to explicitly declare
  `server_rendering.supported is True`; add a `no-framework` regression test.
- **Disposition:** Confirmed, unresolved; blocks closing MED-003.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-LOW-001 — Hybrid frontend-only shape lacks focused coverage

- **Source:** Independent `reviewer-2` report; architect direct resolver probe.
- **File and line:** `.harpia/tasks/current.md:183-185`;
  `tests/test_approved_stack_planning.py:189-199`.
- **Violated criterion:** Acceptance criterion 2 names valid client-rendered and
  hybrid frontend-only selections; criterion 3 requires direct focused tests.
- **Evidence:** A hybrid frontend-only plan resolves to `("hybrid",)`, but the
  focused frontend-only test covers only client-rendered plus React.
- **Cause:** The added test covers client-rendered and omits the named hybrid
  case.
- **Impact:** The approved hybrid behavior is not protected against regression.
- **Potential solution:** Add a focused hybrid frontend-only assertion.
- **Disposition:** Confirmed, non-blocking by itself; not yet operator-accepted
  as a finding for another corrective cycle.

### Informational — HARPIA-STACK-AGENT-SKILLS-001-CORR-INFO-001 — Accepted model/resolver findings appear corrected

- **Source:** `reviewer-2`, `qa-engineer`, and architect verification.
- **File and line:** `src/harpia/skills/models.py:193-207`;
  `src/harpia/skills/planning.py:141-153`;
  `tests/test_approved_stack_planning.py:202-236`.
- **Violated criterion:** None for these individual accepted findings.
- **Evidence:** Tests cover runtime/framework without backend, frontend technology
  without rendering mode, empty/storage-only diagnostics, and server-rendered
  without a backend framework. Runtime and storage-only diagnostics are clearer.
- **Cause:** Not applicable.
- **Impact:** MED-002, LOW-004, and LOW-005 appear addressed; this does not
  resolve the remaining MED-003 sentinel case or High-001.
- **Potential solution:** Retain the focused tests and close only after the
  end-to-end task passes review.
- **Disposition:** Informational, not promotion evidence.

## Deprecation and corrective task linkage

- Status: deprecated after the operator authorized a subsequent corrective
  cycle on 2026-12-04.
- Replacement: `.harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-002.md`
- Remaining accepted findings transferred:
  `HARPIA-STACK-AGENT-SKILLS-001-HIGH-001`,
  `HARPIA-STACK-AGENT-SKILLS-001-MED-003`, and
  `HARPIA-STACK-AGENT-SKILLS-001-CORR-LOW-001`.
- The prior corrective findings MED-002, LOW-004, and LOW-005 were considered
  addressed by the prior slice; HIGH-001 and MED-003 remain unresolved.
- Original implementation, verification, and review reports above are
  preserved. No promotion or context-reviewer handoff occurred.
