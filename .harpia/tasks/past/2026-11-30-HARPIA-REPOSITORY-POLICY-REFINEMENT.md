---
signature_version: 2
task_id: HARPIA-REPOSITORY-POLICY-REFINEMENT
kind: standard
status: deprecated
date: '2026-11-30'
module: legacy-archive
objective: Refine the repository-specific policy collected by `harpia init`, preserve
  it in the initialized project's metadata and core registry snapshot, and make the
  dynamic permission resolver respect the policy without introducing a global policy.
scope_summary: repository policy refinement and init confirmation
keywords:
- a
- and
- by
- collected
- confirmation
- core
- dynamic
- global
- harpia
- in
- init
- initialized
- introducing
- it
- make
origin_task: null
replacement_task: .harpia/tasks/current.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: repository policy refinement and init confirmation

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: `you can proceed with the canonical cycle` (semantic
  equivalent, 2026-11-30)
- Origin task: none
- Replacement task: none

## Objective

Refine the repository-specific policy collected by `harpia init`, preserve it
in the initialized project's metadata and core registry snapshot, and make the
dynamic permission resolver respect the policy without introducing a global
policy.

This task is an MVP policy correction. It ends after the ordered review
deviation report; context handoff and promotion are deferred by operator
override.

## Context and approved decisions

- The unfinished general-agent task was archived as
  `.harpia/tasks/past/2026-11-30-general-agent-foundation-incomplete.md` with
  status `incomplete`. It is not part of this task.
- Project policy is selected independently for each repository. A work
  repository may choose restrictive settings while a personal repository may
  choose broader settings.
- No global or personal policy is introduced in this task.
- `harpia init` receives policy through its typed interaction/request boundary
  and persists it only as project metadata and the installation-local registry
  snapshot.
- The internal semantic policy value `approve` means `requires_confirmation`.
  It is not assumed to be a native permission keyword in every harness.
- Official native mappings inspected for this plan:
  - OpenCode uses `allow`, `deny`, and `ask`; `ask` waits for a client decision:
    `https://docs.opencode.ai/docs/permissions`
  - Codex separates sandbox boundaries from approval policy; the interactive
    approval policy is `on-request`:
    `https://developers.openai.com/codex/sandboxing`
  - Claude Code uses `allow`, `ask`, and `deny` permission rules and separate
    permission modes:
    `https://code.claude.com/docs/en/permissions`
- The project schema remains version 1, but this is a development-only rewrite.
  No backward compatibility or migration for already initialized projects is
  required.
- Git policy groups are refined to:
  - `inspection`;
  - `local_mutations`;
  - `remote_writes`;
  - `destructive`;
  - `worktree`.
- The refined worktree policy is repository-specific in this MVP.
- The approved effective permission model is:

  ```text
  agent role baseline
  intersect project policy
  intersect task scope
  intersect component scope
  intersect harness capabilities
  ```

- No new agent, skill, `implement_stack`, global configuration, or native
  harness materialization behavior is included.

## Scope and non-goals

### Included

- Replace the broad Git mutation field with the approved semantic Git groups.
- Add repository-specific worktree policy to the typed project policy.
- Keep filesystem, shell, Docker, network, and secrets groups.
- Collect the refined policy through `harpia init`'s typed interaction.
- Display a complete policy summary and require explicit confirmation before
  project writes.
- Preserve the selected policy in `.harpia/project.yml` and the core registry
  snapshot.
- Map `allow`, `approve`, and `deny` into the dynamic permission plan, with
  `approve` represented as confirmation-required rather than unconditional
  permission.
- Preserve fail-closed behavior for unknown operations and unsupported
  restrictions.
- Add focused and regression tests for per-repository policy behavior.

### Excluded

- Global or personal policy storage.
- Policy inheritance between repositories.
- Backward compatibility or migration for old project metadata.
- Native permission syntax implementation for every harness beyond the
  semantic mapping needed by the resolver.
- Per-command Git manifests.
- Complete worktree execution or worktree lifecycle automation.
- Agent content, agent registry, skills, or skill loading.
- `implement_stack`, project materialization, or stack selection.
- Changes to installer global configuration.

## Approved policy contract

The schema-version-1 project policy uses:

```text
GitPolicy:
  inspection: allow
  local_mutations: allow | approve | deny
  remote_writes: allow | approve | deny
  destructive: allow | approve | deny
  worktree: allow | approve | deny
```

The existing semantic groups remain:

```text
filesystem
shell
docker
network
secrets
```

The resolver must preserve the distinction:

```text
allow  -> executable within the effective scope
approve -> executable only after an explicit confirmation boundary
deny   -> not executable
```

The native adapter mapping is a later boundary:

```text
OpenCode: ask
Codex: on-request approval policy
Claude Code: ask rule or equivalent permission mode
```

No native keyword is written into the project policy itself.

## Permitted files

- `src/harpia/config/project_config.py`
- `src/harpia/adapters/cli/app.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/permissions/models.py`
- `src/harpia/permissions/resolver.py`
- `tests/test_init.py`
- `tests/test_project_config.py`
- `tests/test_agent_permissions.py`
- new focused policy tests under `tests/`
- affected `.harpia/context/**`

No global configuration, agent library, skill library, installer, MCP tool, or
application business module may be changed.

## Acceptance criteria

- [ ] `harpia init` collects a typed repository-specific policy before writes.
- [ ] The refined Git groups are represented without a broad `mutations` field.
- [ ] Worktree policy is stored with the repository policy and is not global.
- [ ] The CLI presents the complete selected policy before writing.
- [ ] Initialization requires explicit confirmation of the policy summary.
- [ ] Rejecting the summary performs no project or registry writes.
- [ ] The selected policy is persisted in `.harpia/project.yml`.
- [ ] The same selected policy is persisted in the core registry snapshot.
- [ ] Two repositories can be initialized with different policies without
      sharing or overwriting policy state.
- [ ] `allow`, `approve`, and `deny` remain distinct in the effective permission
      plan.
- [ ] `approve` does not become unconditional permission.
- [ ] Unknown operations remain denied.
- [ ] The permission resolver applies the repository policy as a narrowing
      boundary for the selected agent.
- [ ] No global policy or migration behavior is added.
- [ ] Existing initialization rollback and conflict behavior remains intact.
- [ ] Focused and full regression tests pass.

## Verification

- `uv run pytest tests/test_init.py tests/test_project_config.py tests/test_agent_permissions.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`

The architect must record exact commands, exit codes, warnings, and
environmental limitations.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer`, `reviewer-2`; initial reports remain
  isolated
- Optional gates selected by the operator: `qa-engineer`,
  `security-reviewer`
- Gate selections declined by the operator: none
- Context reviewer: deferred until after the ordered deviation report by
  operator override

## Worktree plan

Not parallelized. Project policy models, CLI interaction, initialization
transaction, and permission resolution share the same contract.

## Risks and open decisions

- The schema is intentionally rewritten for development and does not preserve
  old initialized project files.
- `approve` must remain a semantic confirmation state until a future runtime
  boundary consumes it.
- Native harnesses differ in how confirmation is represented; this task must
  not claim full native enforcement.
- Worktree policy is represented now but lifecycle execution remains future
  work.

## Completion evidence

Implementation completed within the policy-task whitelist. The implementer
refined repository-local Git/worktree policy input, added policy confirmation
before writes, preserved policy snapshots, and extended semantic permission
states and focused tests. No global policy, agent, skill, MCP, installer, or
stack behavior was added.

Fresh architect verification:

- `uv run pytest tests/test_init.py tests/test_project_config.py tests/test_agent_permissions.py` — exit code 0; 40 passed in 0.90 seconds.
- `uv run pytest` — exit code 0; 167 passed in 11.16 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 59 source files.
- `git diff --check` — exit code 0; no output.

No warnings were emitted by the declared verification commands. No live Ollaya
call, real harness operation, browser execution, or project installation was
performed.

## Deviation report and operator disposition

Independent reviewers and selected gates are now authorized and pending. The
final context-reviewer handoff and promotion remain deferred by operator
override until after the ordered deviation report and a new explicit decision.

## Consolidated deviation report

Independent reviewers and both selected gates completed isolated initial reviews
on 2026-11-30. No reviewer or gate modified files, committed, or pushed.
Cross-family review diversity was not established; reviewer-2 identified its
family as OpenAI GPT-5.6/Luna, while the other model families are unavailable.

### Critical

None reported.

### High

#### POLICY-HIGH-001 — Harness MCP startup bypasses the agent baseline

- **Source:** `reviewer`, `reviewer-2`, `qa-engineer`, and
  `security-reviewer`, consolidated.
- **File and line:** `src/harpia/permissions/resolver.py:281-294`;
  capability map at `src/harpia/permissions/resolver.py:20-39`;
  project fields at `src/harpia/config/project_config.py:53-55`.
- **Violated criterion:** The effective permission plan must intersect the
  agent baseline, repository policy, task/component scope, and harness
  constraints. Later layers may not broaden role authority.
- **Evidence:** A `read_only_review` plan with the default repository policy has
  only `filesystem.read`, but
  `permission_for("harness_mcp_startup") == "allow"` and
  `can_execute("harness_mcp_startup")` is true.
- **Cause:** `harness_mcp_startup` and
  `direct_agent_installation_access` are assigned after capability
  intersection and are not represented in the role capability map.
- **Impact:** A read-only reviewer or gate could receive executable
  harness-startup authority if a future runtime consumer trusts this plan.
- **Potential solution:** Represent startup as an explicit capability with
  role-baseline membership, or deny it unless an approved role capability and
  task/harness boundary permit it. Add a read-only regression test.
- **Disposition:** Confirmed blocking deviation; pending operator decision.

### Medium

#### POLICY-MEDIUM-001 — Architect coordination is removed by repository policy

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/permissions/resolver.py:206-241,319-321`;
  architect baseline at `src/harpia/permissions/resolver.py:149-155`.
- **Violated criterion:** Repository policy must narrow the role without
  unintentionally removing the architect's approved coordination capability.
- **Evidence:** An architect plan with a `ProjectPolicy` contains only
  `filesystem.read`; the baseline `coordinate` capability is removed because
  project-policy translation does not preserve or model coordination.
- **Cause:** The repository capability set includes project operations but no
  handling for the role-level `coordinate` capability.
- **Impact:** Initialized repositories can disable the architect's coordination
  responsibility even when coordination is not a repository operation governed
  by the selected policy.
- **Potential solution:** Preserve role capabilities outside repository policy
  groups, or add an explicit coordination policy dimension.
- **Disposition:** Confirmed design deviation; pending operator decision.

#### SCOPE-MEDIUM-001 — Unrelated prior-task artifacts remain in the worktree

- **Source:** `reviewer`, `reviewer-2`, and `qa-engineer`, consolidated.
- **File and line:** `pyproject.toml:41`; untracked
  `src/harpia/agents/**`, `libraries/agents/**`, related agent tests, and
  `.harpia/tasks/**` governance/archive artifacts.
- **Violated criterion:** The active policy task whitelist excludes agent
  resources, agent tests, packaging changes, and unrelated task artifacts.
- **Evidence:** `git status --short` shows the prior incomplete agent-foundation
  changes alongside the policy task changes.
- **Cause:** The operator intentionally continued in the same working tree after
  archiving the unfinished agent task.
- **Impact:** The complete working tree cannot be promoted as a clean
  policy-only changeset without separating or explicitly classifying the prior
  artifacts.
- **Potential solution:** Separate the prior agent-foundation changes into
  their incomplete task scope/worktree, or explicitly accept the mixed
  governance/application state before any promotion.
- **Disposition:** Confirmed out-of-scope changeset deviation; pending operator
  disposition. It is not a policy-runtime defect.

### Low

#### POLICY-LOW-001 — CLI summary coverage is indirect

- **Source:** `reviewer-2`.
- **File and line:** `src/harpia/adapters/cli/app.py:99-126`;
  `tests/test_init.py` policy interaction coverage.
- **Violated criterion:** The CLI must present the complete selected policy and
  require confirmation before writing.
- **Evidence:** The implementation prints all policy fields, but tests use the
  interaction boundary rather than a Typer `CliRunner` invocation that verifies
  rendered summary contents and prompt ordering.
- **Cause:** Coverage tests the engine boundary but not the terminal presenter
  directly.
- **Impact:** A future presenter change could omit a field while engine tests
  remain green.
- **Potential solution:** Add a focused Typer CLI test for summary output and
  rejection before writes.
- **Disposition:** Confirmed non-blocking coverage gap; pending operator
  disposition.

#### POLICY-LOW-002 — Resolver accepts unbound repository policy objects

- **Source:** `security-reviewer`.
- **File and line:** `src/harpia/agents/planning.py:24-43`;
  `src/harpia/permissions/resolver.py:303-321`.
- **Violated criterion:** Repository-specific policies should not be applied to
  a different repository by an incorrect future caller.
- **Evidence:** `resolve_agent_plan` accepts a generic `project_policy` object
  and does not verify its normalized repository address against local metadata
  or the installation registry.
- **Cause:** Policy provenance is delegated to the caller, and the current task
  has no runtime project-origin binding.
- **Impact:** A future caller could apply repository B's policy to repository A.
- **Potential solution:** Introduce a typed project-policy snapshot bound to a
  trusted project origin when a runtime consumer exists.
- **Disposition:** Latent design limitation; outside the current MVP execution
  scope and pending future project-agent/runtime design.

### Informational

#### AGENT-POLICY-INFO-001 — Prior agent permission risks are outside this task

- **Source:** `security-reviewer`.
- **File and line:** `src/harpia/permissions/models.py:39-50`;
  `src/harpia/permissions/resolver.py:93-114,341-345`.
- **Violated criterion:** None in this task; agent content and agent permission
  foundation were explicitly excluded.
- **Evidence:** Lexical path checks do not resolve symlink escapes, and a
  caller-provided concept-tester artifact scope could include a production
  path.
- **Cause:** The implementation belongs to the archived incomplete
  agent-foundation work and remains in the current worktree.
- **Impact:** A future agent runtime must not treat the current plan alone as
  complete filesystem enforcement.
- **Potential solution:** Revisit in the corrected agent-foundation task with a
  trusted experiment root and execution-boundary no-follow checks.
- **Disposition:** Out-of-scope inherited observation; not counted against this
  repository-policy implementation.

#### POLICY-INFO-001 — Existing registry persistence residuals

- **Source:** `security-reviewer`.
- **File and line:** `src/harpia/config/project_registry.py:51-77`.
- **Violated criterion:** None newly introduced; existing accepted registry
  temporary-file and concurrency residuals are documented in project context.
- **Evidence:** Policy snapshot persistence retains the known temporary-file
  symlink/ownership and concurrent read-modify-write limitations.
- **Cause:** Existing registry implementation and accepted MVP scope.
- **Impact:** Concurrent or adversarial registry writes can affect snapshots.
- **Potential solution:** Address with a separately authorized registry-hardening
  task.
- **Disposition:** Accepted existing residual; not part of this task's scope.

### Verification and limitations

- Focused tests: 40 passed.
- Full suite: 167 passed.
- Ruff, mypy, and `git diff --check`: passed.
- QA verified deterministic CLI rejection with no project or registry writes and
  deterministic acceptance with equal project/registry policy snapshots.
- No live Ollaya call, real harness operation, browser execution, or project
  installation was performed.

The task is not promoted. The operator must decide the disposition of
`POLICY-HIGH-001`, `POLICY-MEDIUM-001`, and `SCOPE-MEDIUM-001` before any
correction, context handoff, or promotion.

## Operator corrective-cycle disposition

On 2026-11-30, the operator requested a corrective cycle for the accepted
policy findings. The operator classified `SCOPE-MEDIUM-001` as an operator
caused working-tree mistake and accepted it outside the correction scope. The
out-of-scope `POLICY-LOW-002` limitation and the existing registry residuals
remain deferred.

Accepted correction findings:

- `POLICY-HIGH-001`
- `POLICY-MEDIUM-001`
- `POLICY-LOW-001`

Replacement task: `.harpia/tasks/current.md` with `type: corrective`.
This task is deprecated without rewriting its implementation, verification, or
review history. No context handoff or promotion was performed for this task.

## Operator final-review boundary

The operator authorized the canonical cycle through the ordered deviation
report. After implementation, architect verification, independent reviewers,
and selected gates, stop after consolidating the findings. Do not run the final
context-reviewer handoff or promote the task until the operator gives a new
explicit decision.
