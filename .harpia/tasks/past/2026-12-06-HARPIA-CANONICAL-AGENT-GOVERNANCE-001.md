---
signature_version: 2
task_id: HARPIA-CANONICAL-AGENT-GOVERNANCE-001
kind: standard
status: promoted
date: '2026-12-06'
module: agents-governance
objective: Correct canonical agent materialization, gate availability, and finding
  analysis.
scope_summary: Make architect and concept-tester primary, expose canonical gates,
  and require MCP finding analysis in the canonical cycle.
keywords:
- agent-materialization
- architect
- canonical-cycle
- concept-tester
- finding-analysis
- gate-selection
- governance
- mcp
- optional-gates
- primary-agents
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: >-
  Promoted the narrowed agent/materialization scope: architect and
  concept-tester are primary, all five optional gates are subagents, project
  inventories are updated, and the canonical advisory finding-analysis
  documentation is aligned without changing MCP engine behavior.
verification_summary: >-
  101 focused tests and 626 full-suite tests passed; Ruff, mypy, git diff
  checks, independent reviews, selected gates, and final context handoff
  completed.
source_path: .harpia/tasks/current.md
---

# Task: Canonical agents, gates, and finding analysis

## Lifecycle events

```yaml
events:
  - type: previous-promoted-task-archived
    date: '2026-12-06'
    summary: >-
      The previously promoted current task was preserved at
      .harpia/tasks/past/2026-12-06-HARPIA-MCP-STACK-CATALOG-001-CORR-001.md
      before this new active task was created.
  - type: task-signature-created
    date: '2026-12-06'
    summary: >-
      The signed task header was produced by Harpia sign_task before the first
      active-task write.
  - type: canonical-cycle-authorized
    date: '2026-12-06'
    summary: >-
      The operator approved the plan and explicitly authorized launching the
      canonical development cycle.
  - type: gate-selection-tool-failure
    date: '2026-12-06'
    summary: >-
      Harpia MCP select_gates was called with the complete registered optional
      gate set, but returned "Unable to select gates for the supplied project".
      Local inspection shows that this checkout's project metadata does not
      match its directory, so no automatic gate selection result exists.
    available_gate_ids:
      - qa-engineer
      - security-reviewer
      - mcp-specialist
      - database-reviewer
      - design-reviewer
    directory: /home/kerestes/Documentos/EmporioB2B/Emporio_git/Harpia
  - type: operator-bypass
    authorized_at: '2026-12-06'
    authorized_by: operator
    scope: >-
      Optional-gate selection for HARPIA-CANONICAL-AGENT-GOVERNANCE-001.
    skipped_stages:
      - select_gates
    reason: >-
      The operator authorized manual selection of qa-engineer,
      security-reviewer, and mcp-specialist after the MCP selector failed
      because this checkout's project metadata does not match its directory.
  - type: implementation-complete
    date: '2026-12-06'
    summary: >-
      The named python implementer completed the materialization and regression
      test subset. Governance documentation was subsequently updated manually
      under explicit operator authorization; the MCP engine and final context
      handoff remain outside this task's completed evidence.
  - type: operator-scope-narrowing
    authorized_at: '2026-12-06'
    authorized_by: operator
    scope: >-
      Restrict the promotable objective to canonical user-facing agent and
      optional-gate materialization, inventories, and related implementation
      tests. Do not modify MCP workflow, finding-analysis, task-template, or
      canonical-cycle documentation in this task.
    skipped_stages:
      - mcp-finding-analysis-workflow-correction
      - task-template-governance-correction
      - canonical-cycle-documentation-correction
    reason: >-
      The operator stated that MCP changes are not part of this task and that
      the task is limited to agents and materialization.
  - type: operator-governance-edit
    authorized_at: '2026-12-06'
    authorized_by: operator
    scope: >-
      Manually align the canonical architect contract, task-authoring guidance,
      task templates, README cycle diagram, and README prose with the advisory
      finding-analysis step.
    skipped_stages:
      - mcp-engine-change
    reason: >-
      The operator explicitly authorized the documentation/guidance update while
      keeping MCP engine behavior outside the current scope.
  - type: operator-disposition
    date: '2026-12-06'
    summary: >-
      The operator approved promotion of the narrowed agent/materialization
      scope with the documented out-of-scope MCP-engine residuals and accepted
      non-blocking test, diagnostic, harness-coverage, archival, and context
      residuals. This approval is not a correction of the excluded findings.
    accepted_residuals:
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-MED-002
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-LOW-001
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-LOW-002
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-INFO-001
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-INFO-002
    out_of_scope_findings:
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-HIGH-001
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-HIGH-002
      - HARPIA-CANONICAL-AGENT-GOVERNANCE-001-MED-001
  - type: context-review
    date: '2026-12-06'
    summary: >-
      The context-reviewer updated current_state.md, architecture.md,
      modules.md, and decisions.md with verified agent-materialization,
      canonical-agent inventory, advisory finding-analysis documentation, and
      accepted limitations. index.md required no change.
  - type: promotion
    date: '2026-12-06'
    summary: >-
      The narrowed agent/materialization task was promoted after fresh
      verification, independent reviews, selected gates, operator approval with
      accepted residuals, and architect validation of the context-only diff.
```

## Status and authorization

- Status: under-review.
- Type: standard.
- Authorization: The operator approved the correction plan and explicitly
  authorized the canonical development cycle on 2026-12-06.
- Origin task: none.
- Replacement task: none.
- Task-authoring skill: loaded before authoring this task.
- Previous promoted task: archived without rewriting its history.
- Gate selection: manual operator selection after the failed MCP call:
  `qa-engineer`, `security-reviewer`, and `mcp-specialist`. The failed MCP call
  is not evidence that any gate passed or was declined.

## Objective

Correct the canonical project-agent and governance workflow so that:

1. `architect` and `concept-tester` are user-facing primary agents wherever
   canonical project agents are materialized.
2. All registered optional governance gates are available for canonical
   selection while remaining subagents.
3. The architect invokes the read-only Harpia MCP
   `harpia_review_findings` operation after consolidating review findings and
   before operator disposition.

## Context and approved decisions

- The agent registry already classifies `architect` and `concept-tester` as
  `user-facing`.
- OpenCode primary materialization is represented by `mode: primary`.
- Planner/adopter onboarding may remain primary when selected as the onboarding
  agent.
- Reviewers, gates, implementers, and `context-reviewer` remain subagents.
- The optional gate registry currently contains `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `database-reviewer`, and
  `design-reviewer`.
- `select_gates` remains the authoritative optional-gate selector.
- `harpia_review_findings` remains advisory and must never correct, promote,
  alter severity, or replace operator disposition.
- The test project `../Harpia_gpu_router` is inspection evidence only and is not
  an implementation target.

## Scope and non-goals

### Included

- Centralized native-mode resolution for canonical agent materialization.
- Primary materialization of `architect` and `concept-tester` through project
  initialization, approved stack materialization, and Harpia developer setup.
- Project inventory updates for the two user-facing agents.
- Availability/materialization of all five registered optional gates as
  subagents.
- Canonical-cycle instructions requiring `harpia_review_findings` after
  consolidated findings and before operator disposition.
- Task/template fields and lifecycle evidence for gate answers and finding
  analysis results.
- Focused regression and contract tests.

### Excluded

- Changes to the Ollaya protocol, model thresholds, or decision semantics.
- Automatic correction, promotion, severity changes, or task disposition.
- Changes to application code, catalog behavior, installer behavior, or
  permission semantics.
- A new runtime orchestration service or event bus.
- Changes to the Harpia MCP `select_gates` or `harpia_review_findings` engine
  behavior unless a directly scoped regression requires it.
- Changes to `../Harpia_gpu_router` application or task files.

## Permitted files

- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/engine/use_cases/dev_setup.py`
- `libraries/agents/architect.md`
- `libraries/skills/task-authoring/SKILL.md`
- `.harpia/tasks/current.md`
- `.harpia/tasks/current.template.md`
- `.harpia/tasks/README.md`
- `templates/project/.harpia/tasks/current.template.md`
- `README.md`
- `tests/test_agent_registry.py`
- `tests/test_agent_materialization.py`
- `tests/test_agent_skill_bindings.py`
- `tests/test_init.py`
- `tests/test_dev_setup.py`
- `tests/test_gate_selection.py`
- `tests/test_mcp_gate_selection.py`
- `tests/test_architect_cycle_contract.py`
- Affected `.harpia/context/**` files only through the final
  `context-reviewer` handoff.

No other files are authorized without stopping and reporting a scope conflict.

## Acceptance criteria

- [ ] OpenCode materialization emits `mode: primary` for `architect` and
      `concept-tester` in initialization, approved stack materialization, and
      developer setup.
- [ ] No canonical materialization path emits either user-facing agent as
      `mode: subagent`.
- [ ] `architect` and `concept-tester` are present in the project agent
      inventory for every applicable canonical project setup path.
- [ ] Codex and Claude Code materializations preserve the user-facing role
      contract without claiming unsupported native mode fields.
- [ ] All five registered optional gates are available as native subagents in
      applicable canonical project setup paths.
- [ ] Gate availability is passed to `select_gates` as the complete currently
      available registered set; the architect does not manually reduce the
      candidate set to `security-reviewer`.
- [ ] Definite gate answers, unclear answers, pending results, and selector
      failures are recorded distinctly; pending never means all gates or no
      gates.
- [ ] The canonical cycle requires `harpia_review_findings` after the ordered
      deviation report and before operator disposition.
- [ ] Finding-analysis results and tool limitations are recorded without
      enabling automatic correction or promotion.
- [ ] The mandatory reviewer pair and final context-reviewer handoff remain
      required.
- [ ] Focused tests cover primary-mode rendering, concept-tester presence,
      complete gate availability, gate-selection evidence, and the finding-
      analysis workflow contract.
- [ ] The full test suite and all declared static checks pass.

## Error and confirmation behavior

- Existing replacement confirmation and preservation behavior remains intact.
- Existing harness degradation reporting remains intact.
- A failed or `human_review_required` finding-analysis call is recorded as
  unavailable/uncertain evidence, never as a successful review.
- `harpia_review_findings` remains advisory; the operator retains authority over
  severity, correction, residual-risk acceptance, and promotion.

## Verification

- `.venv/bin/python -m pytest tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_init.py tests/test_dev_setup.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_architect_cycle_contract.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/python -m ruff check src/harpia/agents/materialization.py src/harpia/engine/use_cases/initialize_project.py src/harpia/engine/use_cases/implement_stack.py src/harpia/engine/use_cases/dev_setup.py tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_agent_skill_bindings.py tests/test_init.py tests/test_dev_setup.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_architect_cycle_contract.py`
- `.venv/bin/python -m mypy`
- `git diff --check`

Verification must record exact commands, exit codes, warnings, and limitations.
The complete suite is a hard gate before review launch or promotion. No live
Ollaya call is part of automated verification.

## Optional gate selection

The canonical selector candidate pool for this task is:

- `qa-engineer`
- `security-reviewer`
- `mcp-specialist`
- `database-reviewer`
- `design-reviewer`

The architect called Harpia MCP `select_gates` with the complete currently
available registered set, but the call failed because this checkout is not
registered consistently with its project metadata. The operator then manually
selected `qa-engineer`, `security-reviewer`, and `mcp-specialist`. This is an
explicit bypass and is not evidence that the selector classified any gate.
The mandatory reviewer pair and final context review remain outside optional
gate selection.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates: `qa-engineer`, `security-reviewer`, and `mcp-specialist`,
  selected manually under the recorded operator bypass.
- Context reviewer: required after implementation, verification, and review.
- Model-family diversity is not claimed unless independently established.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this task before acting.

## Worktree plan

Not parallelized. Agent materialization, project inventory, gate availability,
and canonical-cycle instructions share contracts and verification.

## Risks and open decisions

- Native primary-mode support differs across OpenCode, Codex, and Claude Code;
  unsupported native fields must not be invented.
- Existing exact generated targets must retain current preservation and explicit
  replacement-confirmation behavior.
- The finding-analysis MCP operation may return pending or human-review results;
  those outcomes must remain visible to the operator.
- The test project has no Git repository, so its historical diff provenance
  cannot be independently verified.

## Completion evidence

- Implementer report: the materialization subset was completed with no commits,
  pushes, or agent invocations. Higher-priority implementer rules prohibited
  editing agent, skill, task, template, README, and context files. The report
  is not treated as proof without fresh architect verification.
- Fresh verification:
  - `.venv/bin/python -m pytest tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_init.py tests/test_dev_setup.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_architect_cycle_contract.py`
    — exit 0; 101 passed in 66.39s; no warnings reported.
  - `.venv/bin/python -m pytest`
    — exit 0; 626 passed in 113.21s; no warnings reported.
  - `.venv/bin/python -m ruff check src/harpia/agents/materialization.py src/harpia/engine/use_cases/initialize_project.py src/harpia/engine/use_cases/implement_stack.py src/harpia/engine/use_cases/dev_setup.py tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_agent_skill_bindings.py tests/test_init.py tests/test_dev_setup.py tests/test_gate_selection.py tests/test_mcp_gate_selection.py tests/test_architect_cycle_contract.py`
    — exit 0; `All checks passed!`.
  - `.venv/bin/python -m mypy`
    — exit 0; `Success: no issues found in 80 source files`.
  - `git diff --check`
    — exit 0; no output.
- Implemented evidence: canonical primary-agent and optional-gate materialization
  changes are present in the inspected source and tests. The five reviewers
  independently verified the implemented materialization subset and the fresh
  verification results.
- Manual governance evidence: `libraries/agents/architect.md`,
  `libraries/skills/task-authoring/SKILL.md`, `.harpia/tasks/current.template.md`,
  `templates/project/.harpia/tasks/current.template.md`, and `README.md` now
  describe the advisory finding-analysis step and its task evidence fields.
  No MCP engine behavior was changed.
- Final context handoff: `context-reviewer` updated
  `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md`; the
  architect reviewed the context-only diff and found it factual and scoped.
- Review limitations: no live Ollaya/MCP interoperability, native harness CLI
  run, or runtime permission enforcement was performed. Model-family diversity
  is not claimed.

## Deviation report and operator disposition

### Independent review reports

- `reviewer` confirmed one High and two Medium deviations; it verified the
  materialization subset and the fresh verification, but did not run live
  interoperability or context handoff.
- `reviewer-2` confirmed two High, two Medium, two Low, and two Informational
  observations; it independently reran all declared verification commands and
  found the full objective not promotable.
- `qa-engineer` confirmed two High, one Low, and that the task is not promotable
  while the governance scope is incomplete. It independently reran all declared
  verification commands.
- `security-reviewer` confirmed one blocking Medium security/process finding and
  no other applicable security findings. It independently reran all declared
  verification commands.
- `mcp-specialist` confirmed one blocking High and one Medium MCP/governance
  finding. It independently reran the focused MCP tests and the declared full
  verification. It classified the inherited generic `select_gates` output
  schema as out of scope.

### Confirmed deviations

#### High — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-HIGH-001:
#### Canonical cycle omits mandatory finding analysis

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, `security-reviewer`, and
  `mcp-specialist`.
- **File and line:** `libraries/agents/architect.md:153-163`;
  `README.md:426-447`; `.harpia/tasks/current.md:102-104, 299-303`.
- **Violated criterion:** Acceptance criterion 8 and the objective's third
  requirement: `harpia_review_findings` must run after the ordered deviation
  report and before operator disposition.
- **Evidence:** The canonical cycle moves from consolidated findings directly
  to operator disposition. Repository search finds no
  `harpia_review_findings` workflow instruction under `libraries/`.
- **Cause:** Governance files were not edited because higher-priority
  implementer instructions prohibited those paths.
- **Impact:** A canonical cycle can reach operator disposition without the
  required advisory analysis or explicit unavailable/uncertain result.
- **Potential solution:** Add the ordered MCP call, structured input/result
  handling, pending/error behavior, and advisory-only limitations to the
  architect contract and canonical-cycle documentation.
- **Disposition:** Confirmed, unresolved, promotion-blocking; pending operator
  decision. This is not corrected by the passing implementation tests.

#### High — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-HIGH-002:
#### No durable recording mechanism for finding-analysis outcomes

- **Source:** `reviewer-2`, corroborated by `reviewer`, `qa-engineer`, and
  `mcp-specialist` as a governance/template gap.
- **File and line:** `.harpia/tasks/current.template.md:76-112`;
  `templates/project/.harpia/tasks/current.template.md:60-105`;
  `libraries/skills/task-authoring/SKILL.md:121-131`;
  `.harpia/tasks/README.md:10-24`.
- **Violated criterion:** Acceptance criterion 9 and the included scope for
  task/template fields and lifecycle evidence.
- **Evidence:** The templates contain gate fields but no durable fields/events
  for finding-analysis status, per-finding results, diagnostics, pending,
  human-review-required, unavailable, or tool limitations.
- **Cause:** Task/template governance files were not edited.
- **Impact:** Even after an MCP call is added, a failure or uncertain result can
  be omitted or misrepresented in the task record.
- **Potential solution:** Add structured finding-analysis status, result,
  diagnostics, limitation, and automatic-action fields/events to both task
  templates and the task-authoring guidance.
- **Disposition:** Confirmed, unresolved, promotion-blocking; pending operator
  decision.

### Medium

#### Medium — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-MED-001:
#### Gate and selector evidence remains partial in the scaffolded template

- **Source:** `reviewer-2`.
- **File and line:** `templates/project/.harpia/tasks/current.template.md:76-99`;
  `.harpia/tasks/current.template.md:91-94`.
- **Violated criterion:** Acceptance criterion 7: definite, unclear, pending,
  and selector-failure outcomes must be recorded distinctly.
- **Evidence:** The distributable template still describes manual gate
  selection, and neither template has a distinct selector-failure field.
  The active task records the current failure ad hoc through lifecycle events.
- **Cause:** Template files were outside the implementer's effective edit scope.
- **Impact:** Newly scaffolded projects cannot consistently distinguish a tool
  failure from an operator-selected empty gate set.
- **Potential solution:** Align the distributable template with the current
  gate-selection contract and add explicit selector outcome fields.
- **Disposition:** Confirmed, unresolved; pending operator decision. No
  correction started.

#### Medium — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-MED-002:
#### Workflow contract test is tautological

- **Source:** `reviewer`, `reviewer-2`, and `qa-engineer`.
- **File and line:** `tests/test_architect_cycle_contract.py:11-44`.
- **Violated criterion:** Acceptance criterion 11 and the error/confirmation
  behavior for finding-analysis failure and uncertainty.
- **Evidence:** The test constructs `ReviewFindingsResult` with the expected
  values and asserts those same values. It does not inspect workflow ordering,
  invoke/mock `harpia_review_findings`, or test pending/failure recording.
- **Cause:** The workflow documentation and recording path were not implemented.
- **Impact:** The suite remains green even if the canonical MCP step is absent
  or advisory failure handling regresses.
- **Potential solution:** Add deterministic contract tests for ordering,
  invocation, unavailable/uncertain recording, and advisory-only behavior after
  the workflow contract is implemented.
- **Disposition:** Confirmed, unresolved; related to HIGH-001/HIGH-002 and
  pending operator decision.

### Low

#### Low — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-LOW-001:
#### Degradation diagnostic is stale after scope widening

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/engine/use_cases/initialize_project.py:493-495`.
- **Violated criterion:** No separate acceptance criterion; existing
  degradation-reporting behavior should remain accurate.
- **Evidence:** The confirmation now covers canonical-agent and gate
  degradations, but the error still says only “Onboarding agent policy
  degradation”.
- **Cause:** The confirmation block was widened without generalizing its
  diagnostic.
- **Impact:** An operator may misattribute a canonical-agent degradation to the
  onboarding agent.
- **Potential solution:** Generalize the message to refer to agent policy
  degradation.
- **Disposition:** Confirmed Low, unresolved, non-blocking; pending operator
  decision.

#### Low — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-LOW-002:
#### Codex and Claude mode-absence coverage is incomplete

- **Source:** `reviewer-2`.
- **File and line:** `tests/test_agent_materialization.py:349-361`;
  `tests/test_init.py:172-183`; `tests/test_dev_setup.py:74-89`.
- **Violated criterion:** Coverage aspect of acceptance criterion 4.
- **Evidence:** Source branches correctly omit unsupported `mode` fields, but
  focused assertions cover the mode absence only on the stack path, not init
  and developer setup for Codex and Claude Code.
- **Cause:** Tests were added primarily for OpenCode and the stack path.
- **Impact:** A future unsupported native mode field could regress in an
  uncovered setup path.
- **Potential solution:** Parameterize mode-absence assertions across supported
  harnesses and setup paths.
- **Disposition:** Confirmed Low, unresolved, non-blocking; pending operator
  decision.

### Informational

#### Informational — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-INFO-001:
#### Archived predecessor is outside the task whitelist

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/tasks/past/2026-12-06-HARPIA-MCP-STACK-CATALOG-001-CORR-001.md`;
  whitelist at `.harpia/tasks/current.md:150-174`.
- **Violated criterion:** Permitted-files clause, technically.
- **Evidence:** The archived predecessor is untracked and was not listed in
  the active whitelist, although its lifecycle event records the archival.
- **Cause:** Preserving the promoted predecessor occurred before active-task
  creation as part of task lifecycle handling.
- **Impact:** No functional impact or evidence of unsafe application change.
- **Potential solution:** Explicitly permit archived predecessor records in
  future task whitelists.
- **Disposition:** Informational workflow observation; pending operator
  acceptance, not a corrective implementation finding.

#### Informational — HARPIA-CANONICAL-AGENT-GOVERNANCE-001-INFO-002:
#### Context profile wording is stale

- **Source:** `reviewer-2`.
- **File and line:** `.harpia/context/current_state.md:155-156`;
  `src/harpia/agents/materialization.py:637-645`.
- **Violated criterion:** None; context updates are reserved for the final
  context handoff.
- **Evidence:** Context still describes an eight-agent contributor profile,
  while the implementation now defines eleven agents.
- **Cause:** Context maintenance was intentionally deferred to
  `context-reviewer`.
- **Impact:** The factual snapshot is stale until final handoff.
- **Potential solution:** Update the affected context documents during the
  required final handoff if the change is promoted.
- **Disposition:** Informational, pending final context handoff; not a current
  implementation correction.

### Rejected, duplicate, out-of-scope, and environment observations

- The repeated High/Medium findings about the absent
  `harpia_review_findings` step are consolidated into HIGH-001.
- The repeated template-recording observations are consolidated into HIGH-002
  and MED-001 according to whether they concern finding-analysis evidence or
  gate-selector evidence.
- The repeated workflow-test coverage observations are consolidated into
  MED-002.
- The inherited generic `select_gates` output schema was reported by
  `mcp-specialist` as out of scope for this task; no new finding is registered.
- No additional security finding was confirmed by `security-reviewer`.
- No live Ollaya/MCP interoperability, native harness CLI, runtime permission,
  or context-handoff result is treated as passed.

### Operator disposition

The operator narrowed the promotable scope to agent and materialization
behavior. The following observations are therefore outside the approved
promotable scope and are not correction targets in this task:

- `HIGH-001`: canonical `harpia_review_findings` workflow documentation;
- `HIGH-002`: finding-analysis task/template recording mechanism;
- `MED-001`: distributable task-template gate-result recording.

The following non-blocking observations remain accepted residuals for the
narrowed scope and must not be described as corrected:

- `MED-002`: tautological workflow-contract test;
- `LOW-001`: stale degradation diagnostic;
- `LOW-002`: incomplete Codex/Claude materialization coverage;
- `INFO-001`: archived predecessor outside the original whitelist;
- `INFO-002`: context profile wording pending final context maintenance.

This scope narrowing is an operator override, not evidence that the excluded
MCP or governance behavior was implemented. The narrowed task still requires
explicit operator approval before promotion. No correction or promotion was
started automatically.

The operator separately authorized direct governance-documentation alignment.
`libraries/agents/architect.md`, task-authoring guidance, project task
templates, and `README.md` now describe the advisory
`harpia_review_findings` step; MCP engine behavior remains outside the current
scope.
