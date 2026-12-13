---
signature_version: 2
task_id: HARPIA-CANONICAL-PLANNER-MATERIALIZATION
kind: continuation
status: deprecated
date: '2026-11-29'
module: legacy-archive
objective: Create the canonical, harness-neutral Harpia planner and materialize it
  during `harpia init` for the selected harness, together with the required `project-discovery`
  skill.
scope_summary: canonical planner materialization
keywords:
- and
- canonical
- create
- discovery
- during
- for
- harness
- harpia
- init
- it
- materialization
- materialize
- neutral
- planner
- project
origin_task: .harpia/tasks/future/002-B-dynamic-agent-materialization.md
replacement_task: .harpia/tasks/past/2026-11-29-HARPIA-CORRECT-CANONICAL-PLANNER-MATERIALIZATION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: canonical planner materialization

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-29)
- Origin task: `.harpia/tasks/future/002-B-dynamic-agent-materialization.md`
- Related task: `.harpia/tasks/future/002-C-canonical-planner-and-init-integration.md`
- Replacement task: `.harpia/tasks/current.md` (corrective cycle)

The prior governance-only future-task planning override created and revised the
future planning files. It did not authorize application implementation. This
active task is now authorized through the exact canonical-cycle phrase above.

## Objective

Create the canonical, harness-neutral Harpia planner and materialize it during
`harpia init` for the selected harness, together with the required
`project-discovery` skill.

The planner is a conversational project-discovery agent. It captures a
structured project brief, references the future MCP operations
`decide_stack`, `check_stack_compatibility`, and `implement_stack`, requires
explicit user confirmation before implementation, and recommends invoking the
architect after project creation.

The planner does not choose unsupported stacks, implement stack decisions, or
write project files directly.

## Context and approved decisions

- Harpia is a Python application with separate CLI and MCP adapters over shared
  engine use cases.
- `harpia init` already creates project metadata, project policy, project
  registration, context files, and a project-scoped model snapshot.
- Installation registers the global MCP runtime; project initialization is the
  point where the selected project planner is materialized.
- The planner is an interactive harness agent and must not declare or silently
  replace the harness's currently selected model.
- This task materializes only the planner and its required discovery skill.
  Implementer, reviewer, QA, security, architect, and database-specialist
  agents are outside this task.
- The planner uses a hybrid content split:
  - non-negotiable role, safety, confirmation, tool-use, and handoff rules in
    the agent body;
  - discovery procedure and `ProjectBrief` guidance in the required
    `project-discovery` skill.
- Every future MCP call made by the planner must include a `directory` field.
  Universal directory validation belongs to Task `002-C`; this task must
  encode the planner-side request requirement without implementing the MCP
  operations.
- Ownership manifests, per-file digests, and managed-artifact modification
  tracking are out of scope for this initial clean-project materialization.
- If a selected harness cannot enforce a requested planner restriction, the
  result must report explicit degradation and require operator confirmation.
- The planner always recommends invoking the architect after implementation
  without checking whether that agent is currently available.
- Maintained repository content is written in English.

## Scope

### Included

- Canonical planner source under `libraries/agents/`.
- Required `project-discovery` skill under `libraries/skills/`.
- Minimal typed metadata validation for the planner and skill.
- A structured project-brief contract and planner conversation protocol.
- Planner instructions for:
  - a small number of high-value discovery questions;
  - project-brief summarization;
  - future `decide_stack`, `check_stack_compatibility`, and
    `implement_stack` calls;
  - explicit user confirmation before implementation;
  - the required `directory` field on every MCP call;
  - context refresh and architect handoff.
- Harness-neutral resource lookup from repository and installed resources.
- Selected-harness planner rendering:
  - OpenCode: `.opencode/agents/planner.md`;
  - Codex: `.codex/agents/planner.toml`;
  - Claude Code: `.claude/agents/planner.md`.
- Native `project-discovery` skill rendering:
  - OpenCode: `.opencode/skills/project-discovery/SKILL.md`;
  - Codex: `.agents/skills/project-discovery/SKILL.md`;
  - Claude Code: `.claude/skills/project-discovery/SKILL.md`.
- Harness-specific policy projection for the planner.
- Direct-agent denial for Harpia's managed installation directory.
- Protected `.harpia/` and native harness configuration boundaries according to
  the approved renderer contract.
- Explicit degradation and operator confirmation when a requested restriction
  cannot be enforced.
- Safe preview, root-contained path validation, preservation of unrelated files,
  and no-overwrite behavior for pre-existing planner targets.
- Deterministic planner and skill materialization.
- Integration of planner materialization into successful `harpia init`.

### Excluded

- MCP tool implementation.
- Universal MCP directory validation implementation.
- Catalog loading, stack manifests, stack compatibility, or stack ranking.
- Ollaya decider implementation.
- Stack-selected agent or skill generation.
- Implementer, reviewer, QA, security, architect, or database-specialist
  agent generation.
- Ownership manifests and per-file digests.
- Automatic materialization for non-selected harnesses.
- Global harness configuration changes.
- Direct planner filesystem writes.
- Database creation or application execution.
- Dynamic plugin loading.

## Approved contracts

### Canonical metadata

The canonical Markdown resources use minimal validated metadata:

- `id`
- `description`
- `role`
- `skills`
- `policy_profile`

The planner must use the stable identifier `planner`. The discovery skill must
use the stable identifier `project-discovery`.

### Model behavior

The generated interactive planner must omit an explicit model declaration.
The harness-selected current model remains authoritative. No generated planner
file may silently replace it.

### Materialization behavior

- Only the selected harness receives native files.
- Existing unrelated files are preserved.
- A pre-existing planner or skill target is preserved and reported.
- No ownership or digest record is created.
- Rendering the same source and project policy twice produces the same bytes.

### Policy behavior

The planner's effective policy is the intersection of:

```text
project_policy
intersect planner_policy
intersect harness_enforcement
```

The planner policy may narrow the project policy but never broaden it.
Unsupported native restrictions produce explicit degradation and require
operator confirmation before materialization.

## Permitted files

- `libraries/agents/**`
- `libraries/skills/**` only for `project-discovery` and required metadata
- `src/harpia/adapters/harness/**`
- `src/harpia/config/**` only for approved resource and planner contracts
- `src/harpia/engine/**` only for planner materialization and `harpia init`
  integration
- `src/harpia/scaffolding/**`
- planner, renderer, resource, and initialization tests
- fixture resources required by the renderers
- `pyproject.toml` only when required for packaged resources
- affected `.harpia/context/**`

Do not modify MCP business tools, catalog production manifests, or unrelated
installer behavior.

## Acceptance criteria

- [ ] The planner source is written in English and remains harness-neutral.
- [ ] The planner captures a structured project brief before requesting stack
      decisions.
- [ ] The planner asks only approved high-value discovery questions.
- [ ] The planner does not ask for technology choices that belong to the
      catalog.
- [ ] The planner references only `decide_stack`,
      `check_stack_compatibility`, and `implement_stack`.
- [ ] Every planner MCP call includes a `directory` field.
- [ ] The planner requires explicit user confirmation before an implementation
      call.
- [ ] The planner never directly writes project files.
- [ ] The planner does not claim that Winnow supplied a natural-language
      justification.
- [ ] Planner and skill identifiers are validated before rendering.
- [ ] The planner does not declare or silently replace the harness's current
      interactive model.
- [ ] Direct planner access to the managed installation directory is denied.
- [ ] Protected `.harpia/` and native harness configuration paths are not
      silently made writable.
- [ ] Unsupported native restrictions produce explicit degradation and require
      operator confirmation.
- [ ] Only the selected harness receives native planner and skill files.
- [ ] OpenCode output uses the approved Markdown agent and `SKILL.md` formats.
- [ ] Codex output uses the approved TOML agent and `SKILL.md` formats.
- [ ] Claude Code output uses the approved Markdown agent and `SKILL.md`
      formats.
- [ ] Existing unrelated files are preserved.
- [ ] Pre-existing planner and skill targets are preserved and reported.
- [ ] No ownership or digest record is created.
- [ ] Preview performs no project writes.
- [ ] Repeated materialization is deterministic and idempotent.
- [ ] Successful `harpia init` materializes the planner and discovery skill for
      the selected harness within the safe write and rollback boundary.
- [ ] Repository and installed-resource lookup are tested.
- [ ] Renderer fixtures validate OpenCode, Codex, and Claude Code output shapes.

## Verification

- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

The architect must record exact commands, exit codes, warnings, and
environmental limitations after implementation.

## Agents, review, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator:
  - `qa-engineer`
  - `mcp-specialist`
  - `catalog-curator`
- Optional gate declined by the operator: `security-reviewer`.
- Reviewer and gate model-family availability must be disclosed; diversity
  must not be claimed when unknown or unavailable.
- Context reviewer: required after implementation, tests, and code review,
  before task promotion.

## Worktree plan

Not parallelized. The task has overlapping renderer, scaffolding, resource, and
initialization contracts and must be implemented as one changeset.

## Risks and open decisions

- Native harness compatibility must be verified against the documented
  contracts and available local versions.
- The exact protected-path permission behavior may differ by harness.
- The generated planner naming collision behavior must remain no-overwrite and
  report the preserved target.
- The architect handoff is an instruction in this task; architect materializing
  is outside this task.

## Completion evidence

Implementation completed within the whitelist. The implementer reported the
planner resources, materialization module, initialization integration, package
data, and planner tests, with no review or context handoff claimed.

Architect fresh verification:

- `uv run pytest` — exit code 0; 108 passed in 10.39 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 45 source files.
- `git diff --check` — exit code 0.
- `uv build --wheel --out-dir /tmp/opencode/harpia-cycle-build` — exit code 0.

No warnings were emitted by the declared verification commands. The wheel
included the planner resource and `project-discovery` skill. The repository
has no real harness interoperability evidence beyond fixtures and documented
contracts.

Independent review and selected gate reports were received. `mcp-specialist`
and `catalog-curator` reported no blocking scope or protocol findings.
`reviewer`, `reviewer-2`, and `qa-engineer` reported the deviations below.
No context handoff was performed.

## Deviation report and operator disposition

Promotion is blocked pending operator disposition. No corrective changes have
been made.

### High

#### HARPIA-PLANNER-HIGH-001 — Harness policy enforcement is absent

- **Source:** `reviewer` PLANNER-001, `reviewer-2`
  HARPIA-REVIEW2-HIGH-002, and `qa-engineer` QA finding 1.
- **File and line:** `src/harpia/planner/materialization.py:82-87, 148`;
  `src/harpia/engine/use_cases/initialize_project.py:219-222`.
- **Violated criterion:** Unsupported native restrictions must produce explicit
  degradation and require operator confirmation; the effective policy must
  intersect project policy, planner policy, and harness enforcement.
- **Evidence:** `project_planner_policy()` copies project capability values
  without modeling harness enforcement. `PlannerMaterialization.degradations`
  is always an empty tuple. Initialization writes the planner without a
  degradation check or confirmation path. Protected paths and managed
  installation denial are therefore rendered as instructions only.
- **Cause:** Policy projection was implemented as prompt text rather than as a
  harness-capability comparison with an explicit degradation boundary.
- **Impact:** The generated planner may claim restrictions that the selected
  harness cannot enforce, without operator acknowledgement.
- **Potential solution:** Add an explicit per-harness enforcement capability
  model, calculate unsupported restrictions, propagate degradations, and
  require confirmation before materialization when the approved policy cannot
  be enforced.
- **Disposition:** Confirmed deviation; acceptance-blocking.

#### HARPIA-PLANNER-HIGH-002 — Native skill metadata is not translated

- **Source:** `reviewer-2` HARPIA-REVIEW2-HIGH-001.
- **File and line:** `src/harpia/planner/materialization.py:103-106`.
- **Violated criterion:** Each supported harness must receive a skill in its
  approved native format.
- **Evidence:** Generated `SKILL.md` frontmatter uses `id:
  project-discovery`. Existing canonical skills and documented native skill
  contracts use `name` and `description`; the renderer copies canonical fields
  without translating them to native metadata.
- **Cause:** Canonical metadata and native skill metadata were treated as the
  same schema.
- **Impact:** Harnesses may fail to discover or load the generated
  `project-discovery` skill.
- **Potential solution:** Keep `id` in canonical metadata but render native
  frontmatter with `name: project-discovery` and only fields supported by the
  selected harness.
- **Disposition:** Confirmed deviation; acceptance-blocking.

### Medium

#### HARPIA-PLANNER-MEDIUM-001 — Preserved targets are not reported

- **Source:** `reviewer` PLANNER-002, `reviewer-2`
  HARPIA-REVIEW2-MEDIUM-001, and `qa-engineer` QA finding 2.
- **File and line:** `src/harpia/engine/use_cases/initialize_project.py:217-234,
  324-339`; `src/harpia/adapters/cli/app.py:151-154`.
- **Violated criterion:** Pre-existing planner and skill targets must be
  preserved and reported.
- **Evidence:** `plan_planner_materialization()` records `preserved`, but
  `_write_new_project_files()` discards the plan object. The result and CLI
  output expose created files and registration only, so a user is not told
  that planner or skill targets were preserved.
- **Cause:** Materialization planning metadata was not propagated through the
  initialization result and presenter.
- **Impact:** The user cannot distinguish successful materialization from
  preservation of pre-existing content.
- **Potential solution:** Carry preserved targets through
  `InitializeProjectResult` and report them through the CLI interaction/output.
- **Disposition:** Confirmed deviation; acceptance-blocking.

#### HARPIA-PLANNER-MEDIUM-002 — Renderer and integration evidence is incomplete

- **Source:** `reviewer` PLANNER-003 and `qa-engineer` QA finding 3. QA
  classified the same gap as Low; the architect consolidates it as Medium
  because the active task explicitly requires these fixture and integration
  tests.
- **File and line:** `tests/test_planner_materialization.py:7-34`;
  `tests/test_init.py:102-128`.
- **Violated criterion:** Renderer fixtures must validate OpenCode, Codex, and
  Claude Code output shapes, and repository/installed-resource lookup and
  initialization materialization must be tested.
- **Evidence:** The new tests cover deterministic planning and one
  preservation case, but do not parse and validate every generated agent and
  skill format, exercise installed-resource lookup, assert planner files from
  `harpia init`, or cover planner-file rollback across all harnesses.
- **Cause:** Coverage was added around the planner planning helper rather than
  the complete native-rendering and initialization contract.
- **Impact:** Malformed native output, broken installed-resource lookup, or
  integration/rollback regressions could pass the suite.
- **Potential solution:** Add parser/shape assertions for all generated
  artifacts, installed-resource fixture tests, parametrized initialization
  tests for all harnesses, preservation reporting tests, and rollback tests.
- **Disposition:** Confirmed deviation; acceptance-blocking.

### Informational

#### HARPIA-PLANNER-INFORMATIONAL-001 — Review-family diversity unavailable

- **Source:** `reviewer-2` report and architect process evidence.
- **File and line:** Not applicable; review process limitation.
- **Violated criterion:** None; this is a disclosed review limitation.
- **Evidence:** The implementer and independent reviewers were run with the
  same available OpenAI GPT-5.6 Luna family; distinct model families were not
  available.
- **Cause:** Environment/model availability.
- **Impact:** Independent review occurred, but cross-family diversity cannot be
  claimed.
- **Potential solution:** Use distinct model families in a future cycle when
  available.
- **Disposition:** Environment limitation; no code correction requested.

MCP and catalog gates reported no deviations: no MCP business tools or
catalog/stack changes were introduced by this task. These observations are
accepted as non-findings.

## Corrective-cycle disposition

This task is deprecated without rewriting its implementation or review history.
The replacement task is `.harpia/tasks/current.md`, a corrective task limited
to the four confirmed acceptance-blocking findings above:

- `HARPIA-PLANNER-HIGH-001`
- `HARPIA-PLANNER-HIGH-002`
- `HARPIA-PLANNER-MEDIUM-001`
- `HARPIA-PLANNER-MEDIUM-002`

No other findings or new behavior are included in the corrective scope.
