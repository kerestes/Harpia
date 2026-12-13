---
signature_version: 2
task_id: HARPIA-CLASSIFIED-SKILL-LIBRARY-AND-COMPOSITION
kind: continuation
status: deprecated
date: '2026-12-01'
module: legacy-archive
objective: Create the first canonical Harpia skill library and the typed, deterministic
  composition boundary that distinguishes identity, definition, and contextual skills.
  Identity skills must be selected from the agent role, definition skills must be
  selected from an approved technology/component plan, and contextual skills must
  be selected from the active task or an equivalent typed invocation scope. Skills
  must remain advisory resources and must not broaden effective permissions.
scope_summary: Classified skill library and deterministic agent composition
keywords:
- active
- advisory
- agent
- an
- and
- approved
- be
- boundary
- broaden
- canonical
- classified
- component
- composition
- contextual
- create
origin_task: .harpia/tasks/future/006-stack-agent-and-skill-libraries.md
replacement_task: .harpia/tasks/current.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: Classified skill library and deterministic agent composition

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator explicitly authorized the canonical development cycle on 2026-12-01 after approving the classified skill model, phased implementation plan, and in-cycle correction policy.
- Origin task: `.harpia/tasks/future/006-stack-agent-and-skill-libraries.md`
- Replacement task: none

## Objective

Create the first canonical Harpia skill library and the typed, deterministic
composition boundary that distinguishes identity, definition, and contextual
skills. Identity skills must be selected from the agent role, definition skills
must be selected from an approved technology/component plan, and contextual
skills must be selected from the active task or an equivalent typed invocation
scope. Skills must remain advisory resources and must not broaden effective
permissions.

The implementation proceeds through sequential phases in this task. The
architect performs a checkpoint after each phase. A Medium or higher finding
that is structural, contractual, security-relevant, correctness-relevant, or
regressive must be corrected before the next phase. Low and Informational
findings, and explicitly deferred non-structural non-urgent Medium findings,
remain recorded for the final deviation report.

## Context and approved decisions

- Canonical resources remain harness-neutral and are written in English.
- Agent identity, effective permissions, selected technology definitions, and
  task-context procedures are separate concerns.
- Skills cannot grant permissions or override the effective permission plan.
- OpenCode, Codex, and Claude Code are the currently supported harness
  boundaries; native rendering may differ while portable skill content remains
  equivalent.
- The current agent registry is strict and currently rejects non-empty skill
  references. The skill registry and composition boundary must replace that
  temporary limitation without weakening strict validation.
- The catalog currently contains candidate technology references, not a
  complete approved stack combination. No resolver may select a technology from
  free-form text or silently turn candidates into an approved stack.
- `no-primary-database` and `no-auxiliary-store` are selection sentinels, not
  skill resources.
- The current permission resolver remains the authority for executable access.
- The current `catalog-curator` role is not registered and must not be
  reintroduced by this task.
- The operator authorized one canonical multi-phase cycle with in-cycle
  correction appends for in-scope findings. This bypasses a separate
  corrective-task lifecycle only when the original objective, contracts, and
  whitelist remain unchanged. Scope or contract changes still require a
  separate corrective task.

## Scope and phases

### Phase 1 — Canonical skill resources

- Create the initial English identity, core framework, shared backend,
  frontend, data, review, gate, and contextual skill resources.
- Keep each resource portable and directory-based with strict metadata.
- Do not add harness-specific prose variants.

### Phase 2 — Skill registry and loader

- Add a strict, versioned skill registry and resource loader.
- Validate skill identifiers, source paths, metadata, classifications,
  activations, references, dependencies, and conflicts.
- Support repository and installed resource roots.
- Load only explicitly selected resources.

### Phase 3 — Identity composition

- Attach identity skills to registered agent roles.
- Resolve role identity and role-level definition skills deterministically.
- Preserve agent metadata and permission validation.

### Phase 4 — Approved stack definitions

- Add a typed boundary for an explicitly approved technology/component plan.
- Resolve language, runtime, framework, rendering, database, and auxiliary
  definition skills only from that plan.
- Validate catalog references without inventing complete stack combinations.

### Phase 5 — Contextual task skills

- Add an explicit typed mechanism for task-selected contextual skills.
- Validate role compatibility, dependencies, conflicts, and missing resources.
- Do not infer skill IDs from untrusted free-form descriptions.

### Phase 6 — Hierarchical skill resolution

- Produce a deterministic resolved skill plan ordered as identity, role/domain
  definitions, approved stack definitions, contextual skills, and verification
  resources.
- Deduplicate resources and fail closed on conflicts or unresolved required
  dependencies.
- Ensure skill resolution cannot broaden the effective permission plan.

### Phase 7 — Agent updates and native materialization

- Update canonical agents to consume the resolved skill plan and stop on
  missing or contradictory required resources.
- Materialize equivalent portable skill content for OpenCode, Codex, and Claude
  Code using their supported native locations and formats.
- Preserve existing no-overwrite behavior and explicit harness degradation
  reporting.

### Phase 8 — Packaging and complete verification

- Package every approved resource.
- Add focused and integration tests for registry loading, composition,
  catalog references, permissions, installed resources, and native
  materialization.
- Run the complete declared verification suite.

## Included

- Canonical resources under `libraries/skills/**`.
- A strict skill registry and typed skill resource models.
- Skill loading from repository and installed resource roots.
- Agent-to-identity skill references.
- Typed approved-stack and task-context skill inputs.
- Deterministic identity, definition, and contextual composition.
- Catalog-to-skill reference validation.
- Permission non-expansion checks.
- Native skill materialization for the currently supported harnesses.
- English resource documentation and focused tests.

## Excluded

- `implement_stack`.
- Automatic complete stack selection.
- Version selection or version-specific technology claims without an approved
  catalog contract.
- Skill selection from free-form model output or prompt similarity.
- Dynamic plugin loading or arbitrary command manifests.
- Reintroducing `catalog-curator`, data reviewer, or Big Data reviewer roles.
- Application source, migrations, frontend components, or production feature
  implementation.
- Granting permissions through Markdown or skill metadata.
- Rewriting the canonical `project-discovery` behavior.
- Editing unrelated context, installer, MCP business, or project-registry
  behavior.

## Permitted files

- `libraries/skills/**`
- `libraries/agents/registry.yml`
- `libraries/agents/*.md` only for approved skill-consumption updates
- `src/harpia/skills/**`
- `src/harpia/agents/**`
- `src/harpia/catalog/**` only for approved skill-reference validation
- `src/harpia/config/resources.py` only when required for resource lookup
- `src/harpia/planner/**` only for approved native skill materialization reuse
- `src/harpia/permissions/**` only for permission-boundary integration tests or
  a separately required typed boundary
- `src/harpia/adapters/harness/**` only for the approved native skill
  materialization contract
- `pyproject.toml` only for canonical resource packaging
- `tests/**` for skill, agent, catalog, permission, materialization, and
  packaging tests
- affected `.harpia/context/**`
- this task's completion evidence and deviation sections

## Acceptance criteria

- [ ] Canonical skills are written in English with strict valid metadata.
- [ ] Every skill has a stable lowercase kebab-case ID and safe source path.
- [ ] Identity, definition, and contextual classifications are represented in
      typed core models.
- [ ] Identity skills resolve from the selected agent role.
- [ ] Definition skills resolve only from an explicitly approved component or
      technology plan.
- [ ] Contextual skills resolve only from an explicit typed task or invocation
      selection.
- [ ] Free-form descriptions and model output cannot select arbitrary skills.
- [ ] Missing, duplicate, malformed, unsafe, conflicting, or ambiguous
      resources fail closed.
- [ ] Skill dependencies are resolved deterministically.
- [ ] Skill resolution never broadens the effective permission plan.
- [ ] Reviewer and gate identity skills remain read-only under the permission
      resolver.
- [ ] `context-reviewer` remains limited to `.harpia/context/**`.
- [ ] Catalog references resolve only to known canonical skill resources.
- [ ] Selection sentinels do not become technology skills.
- [ ] Portable skill content is equivalent across supported harness locations.
- [ ] Existing resource preservation and no-overwrite behavior remain intact.
- [ ] Repository and installed-resource loading are tested.
- [ ] Canonical resources are included in the built package.
- [ ] Existing planner and `project-discovery` contracts remain unchanged.
- [ ] No application implementation or project files are changed.

## Verification

- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- `uv build --wheel`

Each phase checkpoint must record the exact commands run, exit codes, warnings,
limitations, and any findings. Phase-specific focused commands may be added by
the implementer only when they remain within this task and are recorded before
use.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated
- Optional gates selected by the operator: `qa-engineer`,
  `security-reviewer`, `mcp-specialist`, `database-reviewer`,
  `design-reviewer`
- Optional gate unavailable and not selected: `catalog-curator`
- Context reviewer: required after implementation, tests, and independent
  review, before promotion
- Model-family diversity: disclose the limitation if distinct model families
  cannot be verified

## Worktree plan

Not parallelized. Skill content, registry models, catalog references, agent
composition, permission integration, and native materialization share contracts
and remain one bounded changeset. Each phase uses a fresh
`python-implementer` invocation to limit context growth. Phase 3 was already
dispatched before this process refinement; fresh implementer sessions begin
with Phase 4.

## Risks and open decisions

- The current catalog does not yet define complete approved stack combinations;
  stack resolution must therefore consume an explicit typed selection and must
  not invent one.
- Broad initial resource coverage may create duplicated or contradictory
  guidance; the implementer must keep shared procedures atomic and report
  conflicts rather than merging them silently.
- Native harness permission support differs; unsupported enforcement must be
  reported as degradation.
- Existing agent instructions contain identity behavior; skill extraction must
  avoid creating two conflicting authorities.
- Technology-specific version skills remain deferred until version contracts
  are approved.

## Completion evidence

Not started. This section must be appended with exact phase checkpoints,
verification results, corrections, warnings, environmental limitations, and
remaining blockers. History must not be rewritten.

## Deviation report and operator disposition

Not started. Findings must be ordered Critical, High, Medium, Low, and
Informational. Each finding must include identifier, source, file and line,
violated criterion, evidence, cause, impact, potential solution, and
disposition.

Medium findings that are non-structural and non-urgent may be marked
`deferred-within-cycle` only with their residual risk recorded. Medium findings
that involve structure, contracts, security, correctness, or regression, and
all High or Critical findings, block the next phase until an in-scope correction
append is verified.

## Phase 1 checkpoint and correction append

### Architect checkpoint

- Status: blocked before Phase 2
- Implementer report: Phase 1 stopped before Phase 2 and reported 12 newly
  created canonical portable resources, with `project-discovery` unchanged.
- Architect inspection: the created resources are valid English, portable
  framework procedures, and their frontmatter is structurally consistent.
- Architect verification:
  - `uv run pytest` — exit code 0; 195 passed in 10.03s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 60 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
- Limitation: the current package-data configuration still packages only
  `project-discovery`; package inclusion is intentionally deferred to Phase 8.
  `git diff --check` does not inspect untracked files, so resource validation
  remains the relevant evidence for the newly created files.

### Confirmed finding

#### HARPIA-PHASE1-MEDIUM-001

- Source: architect checkpoint and implementer completion report
- File and line: `.harpia/tasks/current.md:56-61`, and the Phase 1 resource
  inventory under `libraries/skills/**`
- Violated criterion: Phase 1 requires initial identity, core framework,
  shared backend, frontend, data, review, gate, and contextual skill resources.
- Evidence: the implementation created `catalog-authoring`,
  `cli-cross-platform`, `context-maintenance`, `cross-family-review`,
  `fastmcp-development`, `harness-adapters`,
  `parallel-worktree-orchestration`, `project-governance`,
  `safe-scaffolding`, `task-authoring`, `test-driven-development`, and
  `verification`. It did not create the required identity, shared
  backend/frontend/data, review/gate identity, or contextual resource groups.
- Cause: the implementer treated the existing distributable README inventory as
  the complete Phase 1 scope instead of implementing the approved classified
  skill inventory.
- Impact: proceeding to the registry and composition phases would establish
  contracts over an incomplete resource library and could hide missing role
  behavior behind a technically valid loader.
- Potential solution: add the missing portable English resources below, keep
  technology-specific definition resources for the later stack phase, and add
  focused structural validation for category coverage.
- Disposition: correction required before Phase 2; no phase advancement.

### In-scope correction append for HARPIA-PHASE1-MEDIUM-001

The implementer must add the missing portable English resources below. This
append does not change the task objective, contracts, or file whitelist.

#### Identity resources

- `architecture-governance`
- `concept-testing`
- `backend-development`
- `frontend-development`
- `database-specialist`
- `design-specialist`
- `review-contract`
- `qa-gate`
- `security-gate`
- `mcp-gate`
- `database-gate`
- `design-gate`
- `context-review`

#### Shared backend definition resources

- `backend-architecture`
- `backend-api-contracts`
- `backend-validation-and-errors`
- `backend-testing`

#### Shared frontend definition resources

- `frontend-architecture`
- `frontend-api-integration`
- `frontend-accessibility`
- `frontend-testing`
- `frontend-ssr-csr-hybrid`

#### Shared data definition resources

- `data-modeling`
- `relational-data-modeling`
- `document-data-modeling`
- `schema-migrations`
- `transactions-and-concurrency`
- `persistence-testing`

#### Review and gate procedure resources

- `qa-engineering`
- `security-review`
- `mcp-review`
- `database-review`
- `design-review`
- `context-review`

#### Contextual resources

- `api-contract-change`
- `schema-migration-change`
- `playwright-browser-testing`
- `visual-regression-testing`
- `performance-investigation`
- `queue-processing`
- `security-sensitive-change`

Each resource must have a matching directory and `SKILL.md`, valid portable
frontmatter, English instructions, and no permission-granting claims. The
correction must not add technology-specific skills such as `java`,
`spring-boot`, or `postgresql`; those remain Phase 4 resources.

### Correction acceptance criteria

- [ ] Every listed correction resource exists at its canonical path.
- [ ] Every listed resource has valid `name` and `description` metadata.
- [ ] Resource IDs match their lowercase kebab-case directory names.
- [ ] Identity, shared definition, review/gate, and contextual categories are
      distinguishable by their content and naming.
- [ ] Resources remain harness-neutral and do not claim executable permissions.
- [ ] `project-discovery` remains unchanged.
- [ ] No Phase 2 or later implementation is included.
- [ ] Focused resource validation passes after the correction.

### Correction verification

- `uv run pytest tests/test_planner_materialization.py tests/test_project_config.py`
- `git diff --check`

The architect must rerun the full declared verification suite after the
correction before deciding whether Phase 2 may begin.

### Correction checkpoint

- Status: resolved; Phase 1 is complete and Phase 2 may begin.
- Implementer result: all 40 unique correction resources were created, with
  the pre-existing 13 resources preserved and `project-discovery` unchanged.
- Structural resource validation:
  - `uv run python - <<'PY' ...` metadata validator — exit code 0; 53 skill
    resources validated with unique matching IDs, descriptions, frontmatter,
    and non-empty bodies.
- Correction verification:
  - `uv run pytest tests/test_planner_materialization.py tests/test_project_config.py`
    — exit code 0; 22 passed.
  - `git diff --check` — exit code 0.
- Full architect verification after correction:
  - `uv run pytest` — exit code 0; 195 passed in 38.68s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 60 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
- Diagnostic limitation: a bare `python -` metadata-validation command returned
  exit code 127 because `python` is not available on PATH. The same validation
  passed through the repository-supported `uv run python -` command.
- Phase 1 acceptance: all correction criteria passed. No Phase 2 or later
  implementation was detected.

#### HARPIA-PHASE1-MEDIUM-001 disposition

- Status: resolved.
- Evidence: the 40 requested correction resources now exist and the complete
  53-resource metadata validation passed.
- Residual risk: technology-specific definition resources and runtime
  composition remain intentionally unimplemented in later phases.
- Operator disposition required: no; this in-scope correction was verified
  before phase advancement.

## Phase 2 checkpoint

### Architect verification

- Status: passed; Phase 3 may begin.
- Implementer result: added `libraries/skills/registry.yml`, typed skill
  models and loader under `src/harpia/skills/`, and focused loader tests.
- TDD evidence reported by the implementer:
  - RED: `uv run pytest tests/test_skill_loader.py` — failed as expected
    because `harpia.skills` did not exist.
  - GREEN: focused skill-loader suite — exit code 0; 9 passed.
- Architect verification:
  - `uv run pytest` — exit code 0; 204 passed in 10.79s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 63 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
- Inspected contracts: schema-version-1 registry, strict metadata, safe
  root-contained paths, explicit selection, duplicate/reference validation,
  dependency/conflict validation, symlink escape protection, and installed
  resource lookup are implemented and covered by focused tests.
- Limitation: package-data configuration still excludes the new skill library
  and registry; packaging remains Phase 8 scope.
- Limitation: dependency resolution and agent composition are intentionally
  deferred to Phases 3 and 6.
- Phase 2 acceptance: passed with no structural, security, correctness, or
  regression findings.

## Phase 3 checkpoint and correction append

### Architect checkpoint

- Status: blocked before Phase 4.
- Implementer result: explicit skill bindings were added for all 14 registered
  roles, agent metadata and registry consistency was validated, and permission
  plans remained unchanged.
- Architect verification:
  - `uv run pytest` — exit code 0; 212 passed in 15.73s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 63 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.

### Confirmed finding

#### HARPIA-PHASE3-MEDIUM-001

- Source: architect checkpoint and role-binding inspection
- File and line: `libraries/agents/registry.yml:50-63` and
  `libraries/skills/registry.yml:177-185`, `258-265`
- Violated criterion: definition skills must be selected from an approved
  component or technology plan, while role bindings may contain only identity
  or genuine role-level definition skills.
- Evidence: `database-specialist` is bound to both
  `relational-data-modeling` and `document-data-modeling`, and both registry
  entries are marked with `role` activation. These are mutually alternative
  storage-family definitions and must be selected by the approved stack, not
  loaded automatically for the generic database role.
- Cause: the role mapping treated all data definition resources as generic
  database role defaults.
- Impact: a database agent can receive contradictory or irrelevant storage
  family guidance before a technology plan exists, undermining the identity
  versus approved-stack distinction and potentially causing incorrect
  persistence decisions.
- Potential solution: make the two storage-family resources
  `approved-plan` only, remove them from the `database-specialist` role
  binding, and add focused tests proving family definitions are not loaded by
  the generic role.
- Disposition: correction required before Phase 4; no phase advancement.

### In-scope correction append for HARPIA-PHASE3-MEDIUM-001

- Remove `relational-data-modeling` and `document-data-modeling` from the
  `database-specialist` bindings in the agent registry and frontmatter.
- Remove `role` activation from those two skill registry entries while
  preserving `approved-plan` activation.
- Preserve generic database identity and role-level definitions, including
  `database-specialist`, `data-modeling`, `schema-migrations`,
  `transactions-and-concurrency`, and `persistence-testing`.
- Add focused tests proving the generic database role does not load mutually
  exclusive storage-family skills and that those resources require an approved
  plan activation.
- Do not implement Phase 4 stack selection or any later composition behavior.

### Correction acceptance criteria

- [ ] `database-specialist` no longer binds either storage-family definition.
- [ ] `relational-data-modeling` and `document-data-modeling` are
      `approved-plan` resources and not `role` resources.
- [ ] Agent and registry metadata remain consistent.
- [ ] Existing permission plans and reviewer/gate read-only behavior remain
      unchanged.
- [ ] Focused regression tests cover the corrected boundary.

### Correction verification

- `uv run pytest tests/test_agent_skill_bindings.py tests/test_agent_registry.py`
- `git diff --check`

The architect must rerun the full declared verification suite after the
correction before deciding whether Phase 4 may begin.

### Phase 3 correction checkpoint

- Status: resolved; Phase 3 is complete and Phase 4 may begin.
- Correction result: the generic `database-specialist` role no longer binds
  either storage-family definition, and both storage-family resources are
  `approved-plan` only.
- Correction verification:
  - `uv run pytest tests/test_agent_skill_bindings.py tests/test_agent_registry.py`
    — exit code 0; 18 passed.
  - `git diff --check` — exit code 0.
- Full architect verification after correction:
  - `uv run pytest` — exit code 0; 213 passed in 14.29s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 63 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.

#### HARPIA-PHASE3-MEDIUM-001 disposition

- Status: resolved.
- Evidence: focused regression coverage confirms the generic database role
  excludes both mutually exclusive storage families, and the registry marks
  both resources as `approved-plan` only.
- Residual risk: approved-stack selection and contextual resolution remain
  intentionally unimplemented in Phases 4 and 5.
- Operator disposition required: no; the in-scope correction was verified
  before phase advancement.

## Phase 4 checkpoint

### Architect verification

- Status: passed; Phase 5 may begin.
- Implementer result: added the strict `ApprovedStackPlan` model and resolver,
  32 technology definition resources for the current catalog references, and
  focused tests for explicit selection, local relationships, sentinels,
  resource validation, and rejection of free-form inputs.
- Architect verification:
  - `uv run pytest` — exit code 0; 219 passed in 42.49s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 64 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
- Catalog/resource validation reported by the implementer: 32 catalog skill
  references validated against 85 registry entries.
- Inspected behavior: explicit canonical IDs are required; aliases, free-form
  descriptions, candidate lists, and model output cannot select resources;
  unresolved optional fields remain unresolved; sentinels do not load skills;
  selected resources must be definition skills with `approved-plan`
  activation; no complete stack or persistence behavior was added.
- Limitation: package-data configuration still excludes the expanded skill
  library and registry; packaging remains Phase 8 scope.
- Phase 4 acceptance: passed with no structural, security, correctness, or
  regression findings.

## Phase 5 checkpoint

### Architect verification

- Status: passed; Phase 6 may begin.
- Implementer result: added strict `ContextualSkillSelection`,
  `compatible_roles` metadata, and a fail-closed contextual resolver for
  explicit task-selected canonical IDs.
- Architect verification:
  - `uv run pytest` — exit code 0; 226 passed in 16.91s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 65 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
- Inspected behavior: only contextual task-activated resources are accepted;
  identity and definition resources are rejected; duplicate IDs, unknown
  resources, missing bodies, incompatible roles, unresolved dependencies,
  conflicts, aliases, free-form descriptions, candidate lists, and extra
  fields fail closed. Empty `compatible_roles` is an explicit universal
  compatibility state.
- Limitation: the current contextual registry entries intentionally use
  universal compatibility until role-specific contextual policy is approved.
- Limitation: contextual resolution is not yet composed with identity or
  approved-stack definitions; that is Phase 6 scope.
- Phase 5 acceptance: passed with no structural, security, correctness, or
  regression findings.

## Phase 6 checkpoint

### Architect verification

- Status: passed; Phase 7 may begin.
- Implementer result: added typed `ResolvedSkillPlan` and hierarchical
  composition integrated into `ResolvedAgentPlan`.
- Architect verification:
  - `uv run pytest` — exit code 0; 233 passed in 19.92s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 66 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
- Inspected behavior: deterministic role → approved-stack → contextual order,
  order-preserving deduplication, cross-group dependency/conflict validation,
  role-only resolution, typed-input rejection, and unchanged permission plans
  are implemented and covered by focused tests.
- Limitation: native skill materialization and package-data inclusion remain
  deferred to Phases 7 and 8.
- Phase 6 acceptance: passed with no structural, security, correctness, or
  regression findings.

## Phase 7 checkpoint

### Architect verification

- Status: passed; Phase 8 may begin.
- Implementer result: added deterministic native materialization for resolved
  skills, agent-plan materialization wrappers, byte-equivalent portable content
  copying, selected-only planning, no-overwrite preservation, symlink
  preservation, bounded writes, and explicit unsupported-harness errors.
- Architect verification:
  - `uv run pytest` — exit code 0; 247 passed in 21.68s.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 67 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
- Inspected harness destinations:
  - OpenCode: `.opencode/skills/<id>/SKILL.md`
  - Codex: `.agents/skills/<id>/SKILL.md`
  - Claude Code: `.claude/skills/<id>/SKILL.md`
- Inspected behavior: portable skill content is copied without rewriting,
  existing files and symlinks are preserved, unrelated files are not changed,
  resolved plans are validated before writes, and permission plans remain
  separate from materialization.
- Limitation: package-data configuration still excludes the expanded skill
  resources and registry; this remains Phase 8 scope.
- Phase 7 acceptance: passed with no structural, security, correctness, or
  regression findings.

## Phase 8 checkpoint

### Architect verification

- Status: implementation phases complete; final independent review required.
- Implementer result: package-data declarations now include the skill registry,
  README, and all 85 canonical skill sources. The skill index and wheel
  packaging/install-root test were added.
- Architect verification:
  - `uv run pytest` — exit code 0; 248 passed.
  - `uv run pytest tests/test_skill_packaging.py` — exit code 0; 1 passed.
  - `uv run ruff check .` — exit code 0; all checks passed.
  - `uv run mypy` — exit code 0; no issues found in 67 source files.
  - `git diff --check` — exit code 0.
  - `uv build --wheel` — exit code 0; wheel built successfully.
  - Wheel inspection — 85 registered skills, 85 packaged `SKILL.md` sources,
    registry present, README present, and no registered source missing.
- Limitation: no independent reviewer or optional gate report exists yet.
- Implementation-phase acceptance: passed; the task now enters independent
  review and deviation consolidation.

### Independent review execution limitation

- `reviewer`, `reviewer-2`, `qa-engineer`, `security-reviewer`, and
  `mcp-specialist` were available and launched independently.
- The selected `database-reviewer` and `design-reviewer` gates are present in
  the project registry but are not available as delegated tool agents in this
  execution environment. No substitute gate was silently claimed or launched.
- This is an environment/process limitation, not evidence that either gate
  passed. It must remain disclosed in the final report and disposition.

### Operator gate-selection override

- The operator explicitly selected `catalog-curator` after the final review
  phase had begun.
- This overrides the earlier task note that `catalog-curator` was unavailable
  and not selected, for this review stage only.
- The gate must perform an independent read-only review of catalog-to-skill
  references, registry metadata, declarative resource coverage, and packaging.
- No implementation, catalog mutation, or review-report sharing is authorized
  by this selection.

## Deprecation and corrective replacement

- Status: deprecated after operator authorization of a corrective cycle.
- Replacement task: `.harpia/tasks/current.md`
- Accepted findings transferred to the corrective task:
  - `HARPIA-REVIEW-MEDIUM-001`
  - `HARPIA-SEC-MEDIUM-001`
  - `HARPIA-CATALOG-MEDIUM-001`
  - `HARPIA-R2-MEDIUM-002`
- Deferred Low and Informational observations remain preserved in the
  independent reports and are not reclassified as resolved.
- The original implementation evidence, review limitations, and phase history
  remain unchanged above.
