---
signature_version: 2
task_id: HARPIA-INITIAL-PROJECT-BOOTSTRAP-AND-PROJECT-POLICY
kind: continuation
status: deprecated
date: '2026-11-29'
module: legacy-archive
objective: Implement the first `harpia init` flow for an initial project. The command
  must ask for the repository name first, capture the normalized invocation address,
  collect the approved project execution and permission policy, create local project
  metadata and context, and register the project and policy with the installed Harpia
  core for later MCP-origin resolution.
scope_summary: initial project bootstrap and project policy
keywords:
- address
- an
- and
- approved
- ask
- bootstrap
- capture
- collect
- command
- context
- core
- create
- execution
- first
- flow
origin_task: .harpia/tasks/future/002-A-initial-project-bootstrap-and-project-policy.md
replacement_task: .harpia/tasks/past/2026-11-29-HARPIA-INITIAL-PROJECT-BOOTSTRAP-AND-PROJECT-POLICY-CORRECTION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: initial project bootstrap and project policy

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-11-29)
- Origin task: `.harpia/tasks/future/002-A-initial-project-bootstrap-and-project-policy.md`
- Replacement task: `.harpia/tasks/current.md` (corrective cycle)

## Objective

Implement the first `harpia init` flow for an initial project. The command must
ask for the repository name first, capture the normalized invocation address,
collect the approved project execution and permission policy, create local
project metadata and context, and register the project and policy with the
installed Harpia core for later MCP-origin resolution.

Planner generation belongs to the later `002-B` and `002-C` tasks.

## Context and approved decisions

- The repository is an early pre-release Python framework with a working
  installer, uninstaller, global configuration loader, project configuration
  model, and project templates.
- `harpia init` must use the invocation directory as its target.
- The first `harpia init` question is the repository name, followed by the
  normalized address where initialization was invoked.
- Initial projects may contain only the approved Git starter content:
  `.git`, README files, LICENSE files, `.gitignore`, `AGENTS.md`,
  `CLAUDE.md`, and supported harness directories.
- Unexpected project content must stop initialization before writes.
- Existing `AGENTS.md`, `CLAUDE.md`, and harness directories are preserved.
- Generated agents and skills must not be placed under `.harpia/agents/` or
  `.harpia/skills/`. They will later be written only to native harness
  directories.
- No compatibility copies or legacy fallback directories are maintained.
- Global configuration remains `schema_version: 1`; no schema-version bump or
  migration system is introduced before release.
- Global configuration remains installation-wide for decider and selected
  harness settings. Project policy is not global configuration.
- Project policy is stored in local project metadata and registered with the
  installed Harpia core.
- The initial policy vocabulary is semantic, not command-by-command.
- The initial preset is `free-with-git-restrictions`.
- Git inspection is allowed; remote writes and destructive Git operations are
  denied; other Git mutation behavior follows the approved policy categories.
- Docker inspection is allowed; builds and runs require approval; privileged,
  host-mounted, and destructive operations are denied.
- Unknown or unclassifiable operations fail closed.
- Direct agent access to Harpia's managed installation directory is denied by
  default. Harness-managed startup of the registered `harpia-mcp` process must
  remain possible.
- Subagent spawning is not restricted by this policy model.
- Harpia MCP and third-party MCP access are not restricted by this policy model.
- A planner-specific narrower policy is deferred to `002-B`.
- The selected harness is read from the installed global configuration.
- Installation-wide default agent/model configuration is inspected but never
  modified by `harpia init`.
- Before project-level agent/model choices, the user is informed that two
  configured agents can improve project performance.
- Project-level agent/model declarations contain an exact harness agent name
  and a model identifier; the agent name must match the selected harness.
- If one agent is configured, initialization offers adding a second.
- If two agents are configured, initialization offers keeping them or replacing
  them with an explicit two-agent declaration.
- Any selected agent/model configuration is copied as a project-scoped snapshot
  into local metadata and the Harpia core registry.
- Initialization choices never modify installation-wide decisions.
- Stack selection, stack implementation, and planner generation are excluded.

## Scope and non-goals

### Included

- CLI-to-engine translation for `harpia init`.
- Initial-project detection and safe refusal.
- Staged semantic policy questions.
- Strict typed project-policy representation in local project metadata.
- Core registration of project name, normalized address, selected harness, and
  policy.
- Project-scoped capture and registration of one or two agent/model
  declarations.
- Initial `.harpia/project.yml` and project context skeleton generation.
- Existing-project detection.
- Safe reruns and conflict reporting.
- Deterministic tests with injected interaction and filesystem boundaries.

### Excluded

- Planner generation.
- Harness-specific agent or skill files.
- `.harpia/agents/` and `.harpia/skills/` output.
- Compatibility copies or legacy fallback behavior.
- Stack selection or implementation.
- MCP `decide_stack` or `implement_stack` implementation.
- Automatic `git init`.
- Changes to installation-wide global configuration.
- Docker execution.
- Dynamic plugin loading.
- Subagent or MCP allowlists.

## Permitted files

- `src/harpia/adapters/cli/**`
- `src/harpia/engine/**`
- `src/harpia/config/**`
- `templates/project/**`
- `templates/global/**` only when required by the approved schema
- init, configuration, and project-template tests
- `pyproject.toml` only when required by the approved entrypoint or resources
- affected `.harpia/context/**`

Do not modify `libraries/agents/**`, `libraries/skills/**`, harness agent
renderers, stack catalogs, or MCP business tools.

## Acceptance criteria

- [ ] `harpia init` uses the invocation directory as the project target.
- [ ] The repository name is requested before the remaining initialization
      questions.
- [ ] The normalized invocation address is recorded in local metadata and the
      Harpia core registry.
- [ ] Initial-project detection accepts only the approved starter contents.
- [ ] Existing Harpia projects are detected before any write.
- [ ] Existing user files and harness directories are preserved.
- [ ] Unexpected project contents stop initialization without partial project
      writes.
- [ ] Policy questions are collected by semantic capability groups, not
      individual shell commands.
- [ ] The policy is strictly validated and machine-readable.
- [ ] The project identity, selected harness, and policy are registered with
      the installed Harpia core.
- [ ] Installation-wide agent/model configuration is inspected but never
      modified by `harpia init`.
- [ ] Project-level agent/model choices are captured as a project-scoped
      snapshot.
- [ ] Selected harness agent names are validated exactly.
- [ ] The managed installation directory has the approved default-deny
      boundary for direct agent access.
- [ ] Subagent spawning and MCP access are not restricted by this policy model.
- [ ] `.harpia/project.yml` is generated and validated by the canonical project
      model.
- [ ] Repeated initialization is deterministic and reports conflicts safely.
- [ ] The CLI presents results while the engine owns initialization behavior.

## Verification

- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated
- Optional gates selected by the operator: `qa-engineer`
- Gate selections declined by the operator: `security-reviewer`,
  `mcp-specialist`, `catalog-curator`
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion

## Worktree plan

Not parallelized. Implementation must stop at this task's whitelist and must
not begin `002-B` or `002-C` work.

## Risks and open decisions

- The core registry storage location and update semantics must be implemented
  without changing the installation-wide global configuration contract.
- The exact starter-file matching rules must remain deterministic.
- The managed installation path must be resolved through the canonical Harpia
  path helper rather than a user-provided arbitrary path.
- Existing invalid global configuration must be preserved and reported.
- A global policy change must not silently rewrite future generated agents.
- Partial completion across global configuration and project files must be
  reported explicitly.

## Completion evidence

Architect verification before review:

- `uv run pytest` — exit code 0; 94 passed in 9.44 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 43 source files.
- `git diff --check` — exit code 0.

The implementer also reported a scoped Ruff formatting check as passing and
full-repository formatting issues in unrelated pre-existing files. The
architect did not treat that formatting report as a declared verification
command or as proof of task completion.

Fresh verification is green, but acceptance completion remains pending
independent review. No Git commit or push was performed.

## Deviation report and operator disposition

The architect received isolated initial reports from `reviewer`,
`reviewer-2`, and the selected `qa-engineer`. Duplicate policy findings were
consolidated. No Critical or High findings were reported.

### Medium

#### HARPIA-INIT-MEDIUM-001 — Policy interaction is not staged

- **Source:** `reviewer-2` R2-INIT-001 and `qa-engineer` QA-INIT-002;
  `reviewer` INIT-POLICY-001 independently identified the same behavior as a
  pending interpretation.
- **File and line:** `src/harpia/adapters/cli/app.py:32-50`;
  `src/harpia/engine/requests.py:12-23`;
  `src/harpia/engine/use_cases/initialize_project.py:223-232`.
- **Violated criterion:** Policy questions must be collected by semantic
  capability groups rather than individual shell commands.
- **Evidence:** The CLI displays Git, Docker, unknown-operation, and managed
  installation messages but asks only for one `Policy preset` value. The
  interaction protocol has no staged filesystem, shell, Git, Docker, network,
  or secret-access questions. The use case constructs only the fixed
  `free-with-git-restrictions` policy.
- **Cause:** The implementation treats the preset as the complete policy
  interaction instead of collecting or confirming the approved semantic
  capability groups.
- **Impact:** The user cannot customize or explicitly confirm the individual
  policy groups captured by the approved task.
- **Potential solution:** Add typed staged interaction methods for the approved
  capability groups, or obtain an explicit operator decision that Phase 1 is
  preset-only and revise the acceptance criterion accordingly.
- **Disposition:** **Confirmed deviation; acceptance-blocking.**

#### HARPIA-INIT-MEDIUM-002 — Registry destination can be redirected

- **Source:** `qa-engineer` QA-INIT-001.
- **File and line:** `src/harpia/engine/requests.py:33`;
  `src/harpia/engine/use_cases/initialize_project.py:245-252`.
- **Violated criterion:** Core registration must target the installed Harpia
  core and the managed path must use the canonical helper rather than an
  arbitrary caller-provided path.
- **Evidence:** A targeted QA scenario supplied an empty temporary directory as
  `managed_root`; initialization created
  `hostile-managed/runtime/projects.yml` and reported success.
- **Cause:** The public request accepts `managed_root` and the use case trusts it
  after resolution without validating that it is the canonical managed
  installation.
- **Impact:** A caller can redirect project registry writes outside the
  installed Harpia core.
- **Potential solution:** Remove the production override and use an injected
  registry/filesystem seam only for tests, or validate every production path
  against the canonical managed installation boundary.
- **Disposition:** **Confirmed deviation; acceptance-blocking.**

#### HARPIA-INIT-MEDIUM-003 — Registry failure can leave a partial project and traceback

- **Source:** `reviewer` INIT-ERROR-001.
- **File and line:** `src/harpia/config/project_registry.py:63-69`;
  caller `src/harpia/engine/use_cases/initialize_project.py:275-281`.
- **Violated criterion:** Partial completion and registration failures must be
  reported explicitly and initialization must fail safely.
- **Evidence:** If `managed/runtime` is a regular file, registry persistence
  raises an uncaught `FileExistsError` after `.harpia/project.yml` and context
  files have already been written. The CLI catches only `InitializationError`.
- **Cause:** Registry write `OSError` values are not normalized to
  `ProjectRegistryError`, and the project-write/registry boundary has no
  rollback or structured partial-result handling.
- **Impact:** The user can receive a traceback and a partially initialized
  project.
- **Potential solution:** Normalize registry filesystem failures, report
  partial completion explicitly, and either stage/rollback generated project
  files or make the resulting recovery state deterministic and actionable.
- **Disposition:** **Confirmed deviation; acceptance-blocking.**

### Low

#### HARPIA-INIT-LOW-001 — Future-task README is outside the active whitelist

- **Source:** `reviewer` INIT-SCOPE-001 and `reviewer-2` R2-SCOPE-001; duplicate
  observation consolidated.
- **File and line:** `.harpia/tasks/future/README.md:6-17`.
- **Violated criterion:** The implementation changes must remain within the
  active task's permitted-file whitelist.
- **Evidence:** The future-task README is modified in the working tree, while
  the active task permits only the listed implementation, test, template,
  packaging, and affected-context paths.
- **Cause:** The governance-only future-task registration change remains in the
  same working tree as the implementation.
- **Impact:** The changeset mixes a prior governance artifact with the active
  implementation scope.
- **Potential solution:** Revert or separately preserve the governance-only
  change, or record an explicit operator scope decision for retaining it.
- **Disposition:** **Out-of-scope observation; not an implementation defect.**
  The change originated under the operator-authorized future-task planning
  override, but it remains outside this active task's whitelist.

### Informational

#### HARPIA-INIT-INFORMATIONAL-001 — Project context is stale

- **Source:** The `reviewer` limitations report and `reviewer-2`
  R2-CONTEXT-001.
- **File and line:** `.harpia/context/current_state.md:74-83`;
  `.harpia/context/architecture.md:18-19`;
  `.harpia/context/modules.md:15`.
- **Violated criterion:** Maintained context must describe the verified current
  implementation before promotion.
- **Evidence:** Context still says project initialization, request dispatch, and
  engine use cases are not implemented, although the current changes add them.
- **Cause:** The required final context-reviewer handoff has not occurred.
- **Impact:** Future agents may receive incorrect architectural guidance.
- **Potential solution:** Run the required `context-reviewer` handoff after
  operator disposition, then validate its context-only diff.
- **Disposition:** **Pending final context-reviewer handoff; not counted as a
  confirmed implementation failure.**

## Review limitations

- The implementer and reviewer model families were not established. No
  cross-family diversity claim is made.
- `reviewer-2` and `qa-engineer` performed targeted validation; the architect's
  full verification evidence remained the fresh full-suite evidence.
- No reviewer modified files, committed, or pushed.

## Operator disposition

On 2026-11-29, the operator requested a corrective cycle. The three Medium
findings were accepted into the correction scope:

- `HARPIA-INIT-MEDIUM-001` — staged semantic policy interaction.
- `HARPIA-INIT-MEDIUM-002` — canonical managed-root enforcement.
- `HARPIA-INIT-MEDIUM-003` — safe registry failure and partial initialization
  handling.

`HARPIA-INIT-LOW-001`, the future-task README scope observation, is explicitly
excluded from correction and must remain unchanged. The Informational context
observation remains deferred to the final `context-reviewer`; it is not part of
the implementation correction.

This task is deprecated without rewriting its implementation, verification, or
review history. The replacement task is the active corrective task at
`.harpia/tasks/current.md`.
