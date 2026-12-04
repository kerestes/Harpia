---
signature_version: 2
task_id: HARPIA-STACK-AGENT-SKILLS-001-CORR-002
kind: corrective
status: promoted
date: '2026-12-04'
module: engine, agents, skills, config, mcp
objective: Deliver the end-to-end implement_stack workflow and correct the remaining
  accepted review findings.
scope_summary: Complete engine/MCP, agent/skill materialization, inventory/init; reject
  unsupported server-rendering sentinel and test hybrid frontend-only.
keywords:
- agents
- corrective
- implement-stack
- mcp
- reviewers
- skills
origin_task: .harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-stack-agent-skills-001-corr-low-001
- harpia-stack-agent-skills-001-high-001
- harpia-stack-agent-skills-001-med-003
result_summary: Implemented approved-stack validation and the end-to-end implement_stack
  engine/MCP workflow, three-harness agent/skill materialization, inventory/init
  integration, and tests. Operator promoted with listed Low/Informational
  residuals accepted; no residual is described as corrected.
verification_summary: 'Final architect checks: focused 127 passed; MCP 3 passed; full
  suite 453 passed; Ruff passed; mypy 81 source files passed; wheel build passed;
  staged/unstaged diff checks passed; no unmerged index entries or conflict markers.
  QA and MCP gates reported no findings; reviewer reports and context handoff are
  recorded in the task.'
source_path: .harpia/tasks/current.md
---

# Task: Complete implement_stack corrective findings

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-STACK-AGENT-SKILLS-001
    origin_task: .harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-001.md
    accepted_findings:
      - HARPIA-STACK-AGENT-SKILLS-001-HIGH-001
      - HARPIA-STACK-AGENT-SKILLS-001-MED-003
      - HARPIA-STACK-AGENT-SKILLS-001-CORR-LOW-001
  - type: operator-bypass
    authorized_at: "2026-12-04"
    authorized_by: operator
    scope: "Promotion review checkpoint only; the operator directed promotion after being told reviewer-2 and QA reports were still pending."
    skipped_stages:
      - reviewer-2
      - qa-engineer
    reason: "The operator explicitly said 'pode promover' after the architect disclosed that both reports were outstanding. Neither skipped report is represented as passed."
```

## Status and authorization

- Status: implementation complete; operator authorized promotion subject to final context handoff and accepted residual disposition
- Type: corrective
- Authorization: The operator explicitly authorized a second corrective cycle on 2026-12-04 and directed the architect to keep the named implementer working on this same task until all accepted scope is complete; if a report is incomplete, instruct that implementer to finish before launching review.
- Origin task: `.harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-001.md`
- Replacement task: none
- Accepted findings: `HARPIA-STACK-AGENT-SKILLS-001-HIGH-001`,
  `HARPIA-STACK-AGENT-SKILLS-001-MED-003`, and
  `HARPIA-STACK-AGENT-SKILLS-001-CORR-LOW-001`.
- Optional gates: the operator explicitly selected `qa-engineer` and
  `mcp-specialist` for this cycle. Record any selector result separately; do not
  claim automated selection unless it succeeds.

## Objective

Complete the approved `implement_stack` capability: validate backend-only,
frontend-only, and combined stacks; select and render applicable agents with
required skills for OpenCode, Codex, and Claude Code; persist the project agent
inventory; and expose the use case through MCP. Reject
`server-rendered` selections without a framework catalog entry that explicitly
declares supported server rendering, including the `no-framework` sentinel.
Add direct focused coverage for valid hybrid frontend-only plans.

## Context and approved decisions

- The original task and both prior corrective-cycle reports are archived:
  `.harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001.md` and
  `.harpia/tasks/past/2026-12-04-HARPIA-STACK-AGENT-SKILLS-001-CORR-001.md`.
- The prior corrective diff contains only the approved stack model/resolver
  changes and focused tests. Keep and complete that slice; do not claim the
  prior corrective task was promoted.
- The operator explicitly decided that a server-rendered frontend selection is
  invalid without a selected backend framework whose catalog entry explicitly
  declares `server_rendering.supported: true`. `no-framework`, absent support
  metadata, and explicit `supported: false` must all fail closed.
- A catalog-valid frontend-only hybrid selection remains valid and needs direct
  regression coverage.
- All earlier approved behavior remains: all three harnesses; backend-only,
  frontend-only, or combined plans; no application folder/source generation;
  deterministic catalog-backed agent selection; a separate project.yml agent
  inventory; always ensure `security-reviewer` and `context-reviewer`;
  `design-reviewer` only for frontend; `database-reviewer` for primary or
  auxiliary storage; general reviewer pair always available with relevant stack
  skills.
- `libraries/agents/registry.yml` and `libraries/skills/registry.yml` remain
  canonical resource registries. Native agent/skill files are outputs, not the
  project inventory source of truth.
- Claude Code supports native skill preload metadata; OpenCode and Codex need
  required-skill instructions in agent content and the skill resource present.
  Do not claim identical automatic preload behavior.
- Preserve existing native agent files; ensure missing skills and inventory
  entries even if an agent file already exists. Never silently replace targets.
- The operator selected `qa-engineer` and `mcp-specialist`; no automated gate
  classification is implied by that choice.
- **Operator-directed continuation:** the same named implementer must complete
  this task before review. If an implementation report leaves accepted
  criteria unmet, the architect will direct that implementer to continue this
  task; no new corrective task is created for that continuation.

## Scope and non-goals

### Included

- Complete the typed approved-stack model/resolver for catalog-valid backend,
  frontend, and combined selections. Preserve explicit canonical IDs and
  fail-closed catalog relationship checks.
- Require explicit catalog server-rendering support for `server-rendered`;
  reject `no-framework`, absent declaration, or unsupported declaration.
- Add a direct test for valid hybrid frontend-only resolution.
- Add typed `ImplementStackRequest`, result, errors, engine use case, and
  explicit dispatcher route.
- Add the thin MCP `implement_stack` contract, translator, tool, structured
  result presentation, and focused input/output/error tests.
- Add deterministic component-to-agent mappings and resolve canonical role and
  stack skills for each selected agent/reviewer.
- Materialize native agents and skills for OpenCode, Codex, and Claude Code,
  listing canonical required skills in the harness-appropriate agent definition.
- Ensure `reviewer`, `reviewer-2`, `security-reviewer`, and
  `context-reviewer`; preserve existing valid agent artifacts and ensure all
  required skill resources.
- Select backend/frontend/database implementation roles only for applicable
  components; select `design-reviewer` only with frontend and
  `database-reviewer` with primary or auxiliary storage.
- Add a strict project agent inventory field to `.harpia/project.yml`, separate
  from existing harness/model declarations; record initial agents during
  initialization.
- Ensure idempotency and use the bounded writer for root-contained writes,
  preservation, and accurate failure reporting.

### Excluded

- Application source folders/files, stack starter templates, dependency
  manifests, project command execution, or code generation.
- Adding catalog technologies or inventing compatibility/version guarantees.
- Replacing user-owned harness files or importing their edits into canonical
  Harpia resources.
- Changes to permission semantics, automated stack recommendation, or CLI
  integration.
- Any findings not listed in this task's signed `accepted_findings`.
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
- Focused test files under `tests/`, including
  `tests/test_mcp_implement_stack.py` and tests for every acceptance behavior.
  Record any additional exact test path before creating it.

No other files may be changed without an explicit operator-approved scope amendment.

## Acceptance criteria

- [ ] Valid backend-only, frontend-only, and combined stack shapes resolve;
  empty plans and invalid catalog relationships fail closed.
- [ ] `server-rendered` resolves only when the selected framework explicitly
  declares support. `no-framework`, absent support declaration, and unsupported
  declaration are rejected.
- [ ] Client-rendered and hybrid frontend-only selections have direct tests.
- [ ] The engine exposes a typed `implement_stack` request/use case and explicit
  dispatch route; MCP provides the thin tool and validates/presents structured
  inputs/results/errors.
- [ ] Agent selection is deterministic and catalog/registry-backed; there is no
  inference from descriptions, aliases, model output, or missing selections.
- [ ] Every generated agent lists its canonical required skill IDs; required
  resources appear at the correct native location in all three harnesses.
- [ ] General reviewers remain available and get relevant stack skills.
  Security/context reviewers and canonical skills are always ensured; existing
  valid agent files are preserved.
- [ ] Design reviewer is selected only with frontend; database reviewer only
  with primary/auxiliary storage. Developer roles are selected only for their
  applicable domains.
- [ ] Project YAML has a validated agent/skill inventory separate from model
  declarations, and `init` records initial materialized agents.
- [ ] Repeating the operation is idempotent; project-root containment,
  preservation, and write-failure behavior are tested.
- [ ] No application folders/files, templates, dependency manifests, or project
  commands are created/run.
- [ ] All declared verifications run; record exact outcomes and limitations.

## Verification

- `uv run pytest tests/test_approved_stack_planning.py tests/test_hierarchical_skill_planning.py tests/test_agent_skill_bindings.py tests/test_agent_registry.py tests/test_agent_materialization.py tests/test_skill_materialization.py tests/test_project_config.py tests/test_init.py`
- `uv run pytest tests/test_mcp_implement_stack.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `uv build --wheel --out-dir /tmp/opencode/harpia-implement-stack-corr-002-build`
- `git diff --check`

Record exact commands, exit codes, warnings, and environment limitations.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated.
- Optional gates: `qa-engineer` and `mcp-specialist`, explicitly selected by the
  operator. Harpia MCP `select_gates` failed with “Unable to select gates for
  the supplied project”; this is an explicit operator selection, not an
  automated selector/Ollaya result.
- Context reviewer: required after implementation, tests, and review, before
  promotion.
- Report model-family identities where available; do not claim diversity without
  evidence.

## Worktree plan

Not parallelized. Stack, agent/skill composition, project inventory, and
three-harness rendering share contracts and files.

## Risks and open decisions

- Harnesses differ in skill activation; distinguish native preload from prompt
  instructions.
- Project YAML is strict; preserve existing fields and validate inventory
  entries against canonical registries.
- Existing user-edited agent targets must remain preserved and reported.
- No unresolved operator design decision remains for the accepted scope.

## Completion evidence

### Operator-authorized conflict resolution and post-resolution verification

- During the final review, upstream commits `c55582b` (contextual skill
  search/loading) and `abd3cd6` (project adoption/context bootstrap) appeared on
  the branch while task changes were being applied, producing unresolved
  conflict markers in five overlapping files.
- The operator explicitly asked the architect to resolve these important Git
  conflicts. The architect resolved `src/harpia/adapters/mcp/server.py`,
  `src/harpia/adapters/mcp/translator.py`,
  `src/harpia/agents/materialization.py`,
  `src/harpia/engine/dispatcher.py`, and
  `tests/test_agent_materialization.py`, preserving both upstream contextual
  skill/adoption behavior and implement_stack behavior. A stale test assertion
  that contradicted the current adopter definition was removed. The architect
  used `git add` on these five resolved paths to clear their unmerged index
  entries. Other task changes were already staged; no commit or push was made.
- No declared verification was skipped. On the final conflict-free tree:
  - Focused declared suite — exit 0; 127 passed.
  - `uv run pytest tests/test_mcp_implement_stack.py` — exit 0; 3 passed.
  - `uv run pytest` — exit 0; 453 passed.
  - `uv run ruff check .` — exit 0; all checks passed.
  - `uv run mypy` — exit 0; no issues in 81 source files.
  - `uv build --wheel --out-dir /tmp/opencode/harpia-implement-stack-corr-002-build`
    — exit 0.
  - `git diff --cached --check` and `git diff --check` — exit 0.
  - `git ls-files -u` returned no entries; no conflict markers remain in
    `src/harpia` or `tests`.
- The prior review reports that observed the conflict state are not treated as
  evidence for the final conflict-free tree. Fresh independent review and gate
  evidence is required before promotion.
- The untracked local `opencode.jsonc` and archived task files were not edited
  except for the explicitly authorized task archival records.

### Implementer report and architect verification

- The implementer completed the approved engine use case, MCP adapter,
  stack-agent selection, three-harness agent/skill materialization, inventory
  merge, init inventory, and accepted validation/test corrections.
- Architect independently ran:
  - The declared focused suite — exit 0; 114 passed.
  - `uv run pytest tests/test_mcp_implement_stack.py` — exit 0; 3 passed.
  - `uv run pytest` — exit 0; 416 passed.
  - `uv run ruff check .` — exit 0.
  - `uv run mypy` — exit 0; 80 source files.
  - `uv build --wheel --out-dir /tmp/opencode/harpia-implement-stack-corr-002-build`
    — exit 0.
  - `git diff --check` — exit 0.
- Architect inspected the final engine, MCP, config, initialization,
  materialization, and test changes. The inventory update now merges stack
  agents into existing inventory entries and preserves unrelated init-created
  `planner`/`adopter` entries; tests cover both modes.
- No application source directories, templates, dependency manifests, or
  project commands were created or run.
- No commit or push was performed.

### Review and gate evidence

- Reports from the intermediate conflict-state review are preserved as
  historical evidence and are not treated as findings against the final
  conflict-free tree. The operator's architect conflict-resolution override and
  post-resolution verification are recorded above.
- Final `reviewer` report: one Low scope deviation, `src/harpia/agents/__init__.py`
  exports `plan_stack_agent_materialization` outside the task whitelist. The
  operator had already accepted this residual by saying “pode promover” after
  it was disclosed. The reviewer independently reran focused/MCP/full tests,
  Ruff, mypy (81 files), wheel, and diff checks successfully.
- Final `reviewer-2` report: accepted High-001, MED-003, and CORR-LOW-001 appear
  resolved. It reports additional Low/Informational observations in the final
  deviation list below; its final report is static and did not rerun the full
  verification suite.
- Final `qa-engineer` report: no applicable QA finding. It independently ran
  the focused suite (127 passed), MCP suite (3 passed), and diff checks. The
  architect independently ran the full suite, Ruff, mypy, and wheel build.
- Final `mcp-specialist` report: no MCP-specific finding; it inspected the
  request/tool/translation/dispatch/presentation/error boundary and reran the
  MCP-specific tests (3 passed).
- The operator explicitly selected `qa-engineer` and `mcp-specialist`.
  Harpia MCP `select_gates` failed with “Unable to select gates for the supplied
  project”; this was a direct operator gate choice, not automated/Ollaya
  classification.
- `reviewer-2` reports model family `mimo`; `reviewer` and implementer model
  families are unknown. Full cross-family diversity is not claimed.
- Final `context-reviewer` handoff updated only
  `.harpia/context/current_state.md`, `architecture.md`, `modules.md`, and
  `decisions.md`; no index update or new/removed context file was warranted.
  The architect inspected the context-only diff and found it consistent with
  final code, task decisions, and residual dispositions.
- Context reviewer fresh checks: full pytest 453 passed, Ruff passed, mypy
  passed (81 source files), wheel build passed, and `git diff --check` passed.

## Consolidated deviation report and operator disposition

Findings are ordered by severity. The final worktree is conflict-free and
verified. The operator approved promotion with the documented non-blocking
residuals accepted; no finding is described as corrected unless evidence is
listed.

### Critical — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-001 — Temporary unresolved Git conflict state

- **Source:** `reviewer-2` report during the upstream/stash conflict window.
- **File and line:** Five conflicted files:
  `src/harpia/adapters/mcp/server.py`,
  `src/harpia/adapters/mcp/translator.py`,
  `src/harpia/agents/materialization.py`,
  `src/harpia/engine/dispatcher.py`, and
  `tests/test_agent_materialization.py`.
- **Violated criterion:** Verification/review must apply to a coherent current
  tree; the conflict state made Python sources unimportable.
- **Evidence:** The report observed `UU` paths and literal conflict markers
  after upstream commits `c55582b` and `abd3cd6` appeared. Tests then could not
  collect. The operator explicitly authorized architect conflict resolution.
- **Cause:** Concurrent upstream changes and the stack implementation touched
  the same files.
- **Impact:** The intermediate worktree was not reviewable, and prior
  verification could not be attributed to it.
- **Potential solution:** Preserve both changes, resolve the index, and rerun
  verification on the final tree.
- **Disposition:** Resolved by the architect under explicit operator direction.
  Five files were merged to retain both upstream and implement_stack behavior;
  no commit/push was made. Final tests, Ruff, mypy, wheel, and conflict checks
  passed.

### High — HARPIA-STACK-AGENT-SKILLS-001-HIGH-001 — `implement_stack` initially absent

- **Source:** Earlier implementer, reviewer pair, QA, and MCP gate reports.
- **File and line:** Origin/corrective criteria in archived tasks and the
  formerly absent `src/harpia/engine/use_cases/implement_stack.py` and
  `tests/test_mcp_implement_stack.py`.
- **Violated criterion:** The original corrective task required the typed
  engine/MCP workflow, agent/skill materialization, inventory/init integration,
  and tests.
- **Evidence:** Earlier checkpoints contained only model/resolver changes. The
  final tree now contains the engine use case, dispatcher route, MCP tool,
  three-harness materialization, inventory/init code, and focused tests.
- **Cause:** The implementer initially stopped after a stack-model slice and
  later continued under the operator's instruction.
- **Impact:** The primary capability was absent at the earlier checkpoints.
- **Potential solution:** Complete the approved scope and rerun verification.
- **Disposition:** Resolved in the final conflict-free tree; verified by
  453 tests, including 3 dedicated MCP tests.

### Medium — HARPIA-STACK-AGENT-SKILLS-001-MED-003 — `no-framework` server-rendering bypass

- **Source:** Earlier reviewer reports; operator-approved correction.
- **File and line:** `src/harpia/skills/planning.py:155-168`;
  `catalog/stacks/technologies.yml:51-61`.
- **Violated criterion:** A server-rendered selection must use a backend
  framework with explicit catalog support.
- **Evidence:** An earlier resolver accepted Python + `no-framework` +
  `server-rendered`. The final resolver requires `server_rendering.supported`
  to be explicitly true; tests cover absent support, false support, and the
  sentinel.
- **Cause:** The prior implementation treated the `no-framework` sentinel as
  sufficient framework presence.
- **Impact:** Invalid server-rendering plans could pass validation.
- **Potential solution:** Fail closed unless support is explicitly declared and
  add regression tests.
- **Disposition:** Resolved and verified.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV-001 — Public agent export outside task whitelist

- **Source:** Final `reviewer` report; also noted by final `reviewer-2`.
- **File and line:** `src/harpia/agents/__init__.py:14-21, 25-38`.
- **Violated criterion:** The task whitelist did not include `agents/__init__.py`.
- **Evidence:** The file publicly exports `plan_stack_agent_materialization`.
- **Cause:** The implementer exposed the new helper via the package API.
- **Impact:** Limited whitelist deviation; no behavioral failure was identified.
- **Potential solution:** Remove the export or record an approved scope amendment.
- **Disposition:** Accepted residual by the operator's “pode promover” direction
  after this finding had been disclosed. It was not corrected.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-001 — Database roles omitted for data-model-only plans

- **Source:** Final `reviewer-2` report.
- **File and line:** `src/harpia/engine/use_cases/implement_stack.py:54-59`;
  `src/harpia/skills/planning.py:191-204`.
- **Violated criterion:** No definitive violation; the task says database roles
  load for a selected primary/auxiliary store, but it does not explicitly settle
  whether selecting only a primary data model counts.
- **Evidence:** A plan with `primary_database_model="relational_sql"` but no
  concrete store resolves data-model skills, while `select_stack_agents` only
  checks `primary_database` and `auxiliary_store`.
- **Cause:** Agent selection keys storage roles to concrete stores only.
- **Impact:** Such a partial plan has modeling guidance but no
  `database-specialist`/`database-reviewer`.
- **Potential solution:** Decide whether data-model-only plans should load
  database-domain agents; add a direct test for the chosen behavior.
- **Disposition:** Pending operator decision; this is a newly surfaced
  low-severity behavior choice, not corrected.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-002 — Unused agent-source helper

- **Source:** Final `reviewer-2` report.
- **File and line:** `src/harpia/agents/materialization.py:305-308`.
- **Violated criterion:** None directly; maintainability observation.
- **Evidence:** `_agent_source_body` is defined but not referenced.
- **Cause:** It remained after conflict resolution/integration.
- **Impact:** Dead code adds minor maintenance noise.
- **Potential solution:** Remove it if still unused.
- **Disposition:** Non-blocking; not corrected.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-003 — Replaced project config path absent from result payload

- **Source:** Final `reviewer-2` report.
- **File and line:** `src/harpia/engine/use_cases/implement_stack.py:117-131`;
  `src/harpia/scaffolding/writer.py:53-71`;
  MCP payload in `src/harpia/adapters/mcp/translator.py:139-151`.
- **Violated criterion:** Accurate reporting of files applied by the operation.
- **Evidence:** `.harpia/project.yml` is replaced when inventory changes, but
  the result exposes only newly created and preserved paths; the MCP payload
  omits replaced paths.
- **Cause:** Result assembly uses `transaction.created_files` and a separate
  preserved set without a public replaced-files collection.
- **Impact:** Callers cannot see that the owned project config was updated.
- **Potential solution:** Expose replaced paths in the result/payload or
  document the config update as an implicit owned metadata write.
- **Disposition:** Non-blocking residual; operator disposition requested.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-004 — MCP domain-error branch not directly tested

- **Source:** Earlier `reviewer-2` report; confirmed by inspection of final MCP
  test coverage.
- **File and line:** `src/harpia/adapters/mcp/server.py:163-170`;
  `tests/test_mcp_implement_stack.py:50-71`.
- **Violated criterion:** Focused MCP error-boundary coverage.
- **Evidence:** Tests cover invalid arguments and unexpected `RuntimeError`,
  but not a `ValueError` raised by the use case or a non-empty created/preserved
  path payload.
- **Cause:** The focused MCP tests exercise only a subset of result/error
  branches.
- **Impact:** A regression in sanitized domain errors or populated result
  serialization could go unnoticed.
- **Potential solution:** Add a test dispatching a `ValueError` and a success
  case with non-empty paths.
- **Disposition:** Non-blocking coverage gap; not corrected.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-005 — Preserved-agent assurance test incomplete

- **Source:** Earlier `reviewer-2` report.
- **File and line:** `tests/test_agent_materialization.py:228-255`.
- **Violated criterion:** Ensure skills and inventory entries even when an
  existing native agent file is preserved.
- **Evidence:** The test asserts file preservation and idempotency but does not
  assert inventory and skill resources for that preserved agent. The code path
  does resolve and materialize them.
- **Cause:** The test focuses on preservation without asserting the associated
  inventory/skill postconditions.
- **Impact:** A future regression could skip those postconditions unnoticed.
- **Potential solution:** Extend the test to assert the agent's inventory entry
  and required skill files.
- **Disposition:** Non-blocking test gap; not corrected.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-006 — Unknown-skill inventory validator lacks direct test

- **Source:** Earlier `reviewer-2` report.
- **File and line:** `src/harpia/config/project_config.py:216-220`;
  `tests/test_project_config.py:305-315`.
- **Violated criterion:** Direct coverage for strict project inventory
  validation.
- **Evidence:** The test covers unknown agent IDs but not a known agent paired
  with an unknown skill ID; the loader has a separate unknown-skill rejection.
- **Cause:** One validation branch lacks its own regression test.
- **Impact:** The fail-closed skill check could regress unnoticed.
- **Potential solution:** Add a known-agent/unknown-skill `load_project_config`
  test.
- **Disposition:** Non-blocking coverage gap; not corrected.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-007 — Native agent descriptions are not YAML-escaped

- **Source:** Earlier `reviewer-2` report.
- **File and line:** `src/harpia/agents/materialization.py:318-345`.
- **Violated criterion:** Correctness/parseability of generated OpenCode and
  Claude Code agent metadata.
- **Evidence:** `_stack_agent_file` inserts canonical descriptions into YAML
  frontmatter without YAML serialization; current descriptions parse, but
  punctuation/control characters could change the parsed value or break YAML.
- **Cause:** The new renderer did not reuse the existing YAML scalar helper.
- **Impact:** Latent malformed native agent metadata if canonical descriptions
  change.
- **Potential solution:** Serialize descriptions using a YAML scalar helper and
  test special characters.
- **Disposition:** Non-blocking hardening; not corrected.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-LOW-001 — Hybrid frontend-only coverage

- **Source:** Earlier `reviewer-2` report.
- **File and line:** `tests/test_approved_stack_planning.py:235-243`.
- **Violated criterion:** The accepted hybrid frontend-only selection must have
  direct regression coverage.
- **Evidence:** The test resolves hybrid + React and confirms no backend.
- **Cause:** Not applicable.
- **Impact:** None remaining.
- **Potential solution:** None.
- **Disposition:** Resolved in the final tree.

### Low — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-INFO-008 — `agent_id` regex weaker than skill ID regex

- **Source:** Final `reviewer-2` report.
- **File and line:** `src/harpia/config/project_config.py:135-152`.
- **Violated criterion:** No confirmed criterion violation; validation
  consistency observation.
- **Evidence:** `agent_id` accepts malformed hyphen placement, while skill IDs
  use `_IDENTIFIER`; load-time canonical registry membership still rejects
  unknown agent IDs (with the explicit planner exception).
- **Cause:** The fields use different validators.
- **Impact:** Minimal; the later registry check remains fail-closed.
- **Potential solution:** Reuse `_IDENTIFIER` for agent IDs.
- **Disposition:** Informational; not corrected.

### Informational — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-INFO-009 — Planner inventory special case

- **Source:** Final `reviewer-2` report.
- **File and line:** `src/harpia/config/project_config.py:207-220`;
  `src/harpia/engine/use_cases/initialize_project.py:361-386`.
- **Violated criterion:** None confirmed.
- **Evidence:** `planner` is not in the general agent registry, so project
  inventory validation has a special-case ID and init hard-codes
  `project-discovery`.
- **Cause:** Planner is owned by a separate planner module/resource.
- **Impact:** Future canonical non-registry agents would need another explicit
  exception; current check remains fail-closed.
- **Potential solution:** Consider a canonical planner inventory contract in
  separate approved work.
- **Disposition:** Informational; not corrected.

### Informational — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-INFO-010 — Inventory validation uses current resource registries

- **Source:** Final `reviewer-2` report.
- **File and line:** `src/harpia/config/project_config.py:207-221`;
  `src/harpia/engine/use_cases/implement_stack.py:117-124`.
- **Violated criterion:** None confirmed.
- **Evidence:** Inventory IDs are checked against the installed/current
  registries rather than versions recorded in `libraries`; inventory is
  updated using `model_copy(update=...)` without a second full model validation.
  New entries originate from loaded canonical plans and existing config is
  validated on read.
- **Cause:** Inventory resolution uses current canonical resources.
- **Impact:** Projects pinned to older library versions may see validation
  behavior tied to current resources; no exploit path was identified.
- **Potential solution:** Define version-pinned inventory validation if the
  project/library version contract requires it.
- **Disposition:** Informational; no change authorized.

### Informational — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-INFO-011 — MCP write errors are presented as temporary unavailability

- **Source:** Final `reviewer-2` report.
- **File and line:** `src/harpia/adapters/mcp/server.py:163-170`.
- **Violated criterion:** None confirmed; consistent with existing adapter
  sanitization patterns.
- **Evidence:** A `ProjectWriteError` is caught by the generic exception branch
  and returned as “Stack implementation is temporarily unavailable.”
- **Cause:** The adapter uses a single generic non-`ValueError` boundary.
- **Impact:** MCP clients cannot distinguish a deterministic write rejection
  from transient unavailability.
- **Potential solution:** Add a distinct sanitized write/containment error
  category if operator approves.
- **Disposition:** Informational; no change authorized.

### Informational — HARPIA-STACK-AGENT-SKILLS-001-CORR-INFO-012 — Local untracked harness config

- **Source:** Final `reviewer-2` report and architect `git status`.
- **File and line:** Untracked repository-root `opencode.jsonc`.
- **Violated criterion:** None; file is outside the task whitelist and not part
  of the task diff.
- **Evidence:** It remains untracked and was not modified during the cycle.
- **Cause:** Local harness configuration.
- **Impact:** Risk of accidental inclusion in a later commit.
- **Potential solution:** Keep it excluded from this task; handle separately
  only if explicitly requested.
- **Disposition:** Out of scope; left untouched.

### Informational — HARPIA-STACK-AGENT-SKILLS-001-CORR-002-REV2-003 — Conflict-staging statement required clarification

- **Source:** Final-state `reviewer-2` report.
- **File and line:** `.harpia/tasks/current.md:260-261`.
- **Violated criterion:** Accurate task-history evidence.
- **Evidence:** The earlier phrasing could imply that only five task files were
  staged, while the index also contained the rest of the task changes.
- **Cause:** The conflict-resolution summary did not distinguish staging the
  five unmerged files from the other already-staged task changes.
- **Impact:** Readers could misunderstand the index state during conflict
  resolution.
- **Potential solution:** Record that `git add` resolved the five unmerged
  paths while other task changes were already staged.
- **Disposition:** Resolved in this task record; the clarification is now
  present.

### Final operator approval and residual disposition

On 2026-12-04 the operator explicitly approved promotion after requesting the
complete reviewer report. The approval accepts the remaining non-blocking
Low/Informational observations as residuals, not as corrected findings. For a
plan with a data model but no concrete primary database or auxiliary store,
database agents remain unselected; this matches the operator's stated rule that
database reviewers are not useful when no database/store is selected. Preserve
the accepted Low whitelist deviation and the remaining test/diagnostic/metadata
observations as residuals in this task.

The earlier promotion-bypass event records that reviewer-2 and QA were pending
at an intermediate checkpoint. Their final post-conflict reports were later
received and are included above; final dispositions rely on those reports, not
on the earlier bypass. The conflict-free tree has fresh passing architect
verification. The final `context-reviewer` handoff and architect review of its
context-only diff are complete. The operator approved promotion with the listed
non-blocking residuals accepted; no commit or push was made.
