---
signature_version: 2
task_id: HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-05'
module: permissions, config, cli, engine, tests
objective: Correct the approved harpia init filesystem outside-repository policy and
  remove the misleading broad shell permission choice.
scope_summary: Add effective external read/write policy with repository allow defaults,
  make normal shell execution unprompted, and preserve approved fixed policy values.
keywords:
- corrective
- filesystem
- init
- outside-repository
- policy
- shell
origin_task: HARPIA-PERMISSION-AUTHORITY-REVIEW-001
replacement_task: .harpia/tasks/past/2026-12-05-HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-002.md
accepted_findings:
- harpia-init-policy-high-001
- harpia-init-policy-high-002
- harpia-init-policy-medium-001
- harpia-permission-authority-review-001-corr-001-high-001
result_summary: null
verification_summary: null
source_path: .harpia/tasks/current.md
---

# Task: Correct init filesystem and shell policy registration

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    date: '2026-12-05'
    origin_task: .harpia/tasks/past/2026-12-05-HARPIA-PERMISSION-AUTHORITY-REVIEW-001.md
    accepted_findings:
      - HARPIA-INIT-POLICY-HIGH-001
      - HARPIA-INIT-POLICY-HIGH-002
      - HARPIA-INIT-POLICY-MEDIUM-001
    excluded_findings:
      - HARPIA-INIT-POLICY-HIGH-003
      - HARPIA-INIT-POLICY-HIGH-004
      - HARPIA-INIT-POLICY-INFO-001
    summary: >-
      Replace the coarse filesystem policy with a bounded external read/write
      policy and remove the misleading broad shell policy prompt.
  - type: operator-authorization
    date: '2026-12-05'
    summary: >-
      The operator authorized this correction-only cycle, accepted the
      compatibility finding as residual because no legacy configurations exist,
      and requested that the cycle be launched.
  - type: implementation-continuation-requested
    date: '2026-12-05'
    summary: >-
      Architect pre-review inspection found that denying outside filesystem
      access also removed repository-relative filesystem capabilities in the
      effective plan. The same implementer session must correct this bounded
      intersection bug before review launch.
    scope: >-
      Preserve repository-relative allow independently from outside read/write
      policy values and add regression coverage.
  - type: corrective-cycle-authorized
    date: '2026-12-05'
    summary: >-
      The operator authorized a new correction-only task to integrate the
      harpia-init outside filesystem policy with the parallel agent-permission
      implementation, resolve their merge, and correct the outside effective
      intersection finding.
    replacement_task: .harpia/tasks/current.md
    accepted_findings:
      - HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001-HIGH-001
```

## Status and authorization

- Status: deprecated; replaced by a new integration correction task.
- Type: corrective.
- Authorization: The operator authorized the correction-only cycle on
  2026-12-05.
- Origin task: `.harpia/tasks/past/2026-12-05-HARPIA-PERMISSION-AUTHORITY-REVIEW-001.md`.
- Replacement task: none.
- Accepted findings: filesystem policy representation, broad shell semantics,
  and shell preset-default inconsistency.
- Excluded findings: Docker advanced-inspection representation, legacy
  compatibility/migration, and focused coverage expansion.
- Optional gates carried forward: `qa-engineer`, `mcp-specialist`.
- Replacement task: `.harpia/tasks/current.md`.
- The new correction must also resolve the unmerged conflict between the
  parallel agent-permission implementation and this task's filesystem policy.

## Objective

Make the smallest effective correction that lets `harpia init` store the
approved distinction between repository and outside-repository filesystem
authority, while ensuring normal project shell execution and tests are not
controlled by the environment-mutation choice.

The correction is best effort. It does not attempt to provide complete native
harness enforcement or protect every possible script behavior.

## Context and approved decisions

- The origin task and its complete findings are preserved in the origin
  archive and are not rewritten.
- Inside-repository filesystem access remains fixed `allow` and is not
  presented as an init question.
- Outside-repository read access is configurable as `allow`, `approve`, or
  `deny`, with `approve` as the default accepted by empty input.
- Outside-repository write access is configurable as `allow`, `approve`, or
  `deny`, with `approve` as the default accepted by empty input.
- The stored policy must distinguish outside read from outside write.
- Normal project command execution, including tests, is not a user-facing
  shell permission. The corrective implementation stores normal shell
  execution as fixed `allow` and removes the environment-mutation prompt.
- Git inspection remains fixed `allow` without a prompt.
- Basic Docker inspection remains fixed `allow` without a prompt.
- Non-privileged Docker operations remain stored as `approve`; privileged
  Docker operations remain fixed `deny`.
- `secrets` and direct agent installation access remain fixed `deny` without
  prompts.
- `subagent_spawning` remains fixed `deny`; `unknown_operations` remains fixed
  `approve`, without adding an unknown-operation guard.
- No migration or backward compatibility is required for previous policy
  values in this solo-development stage.

## Scope and non-goals

### Included

- Add explicit project-policy values for outside filesystem read and write.
- Add the two outside-filesystem policy prompts to `harpia init`.
- Use `approve` as both outside defaults and accept empty input as default.
- Apply the outside read/write values in the semantic permission plan for
  absolute outside paths, while preserving repository-relative behavior.
- Remove the broad shell environment-mutation prompt and keep normal shell
  execution fixed `allow`.
- Align the project-policy preset with the fixed shell behavior.
- Update focused tests for prompts, defaults, persistence, effective outside
  read/write checks, and fixed values.

### Excluded

- A hard-block path catalog or a complete secrets/path-security redesign.
- Script/interpreter classification or complete shell enforcement.
- Docker advanced-inspection representation or Docker runtime enforcement.
- Unknown-operation classification or guards.
- Role-baseline removal, agent materialization, MCP, harness, installer, or
  protocol changes.
- Backward compatibility, migration, or preservation of legacy configurations.
- Commit, push, promotion, or application-source generation.

## Permitted files

- `src/harpia/config/project_config.py`
- `src/harpia/adapters/cli/app.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/permissions/resolver.py`
- `tests/test_cli.py`
- `tests/test_init.py`
- `tests/test_project_config.py`
- `tests/test_agent_permissions.py`
- `.harpia/tasks/current.md`

No other application, agent, skill, context, harness, installer, MCP, or
registry implementation file is authorized for this correction.

## Acceptance criteria

- [ ] `harpia init` does not ask for repository filesystem access.
- [ ] `harpia init` asks separately for outside read and outside write access.
- [ ] Both outside prompts accept `allow`, `approve`, and `deny`.
- [ ] Empty input accepts `approve` for both outside prompts.
- [ ] Stored project and registry policy retain distinct outside read/write
  values.
- [ ] Relative repository paths retain fixed `allow` behavior.
- [ ] Denying outside read/write access does not remove repository-relative
  read/write capability.
- [ ] Absolute outside read/write checks use their corresponding stored
  permission and require confirmation when `approve` is selected.
- [ ] Normal shell execution and tests are not controlled by an init shell
  prompt, and the stored shell value is fixed `allow`.
- [ ] The shell preset no longer contradicts init behavior.
- [ ] Previously approved fixed values remain unprompted and unchanged.
- [ ] No Docker advanced-inspection field, unknown-operation guard, migration,
  or broader runtime redesign is introduced.
- [ ] Focused and complete declared verification commands pass.

## Verification

- `.venv/bin/python -m pytest tests/test_init.py tests/test_cli.py tests/test_project_config.py tests/test_agent_permissions.py`
- `.venv/bin/python -m pytest`
- `.venv/bin/python -m ruff check src/harpia/config/project_config.py src/harpia/adapters/cli/app.py src/harpia/engine/requests.py src/harpia/engine/use_cases/initialize_project.py src/harpia/permissions/resolver.py tests/test_cli.py tests/test_init.py tests/test_project_config.py tests/test_agent_permissions.py`
- `.venv/bin/python -m mypy`
- `git diff --check`

Record exact commands, exit codes, warnings, and limitations. Review launch is
blocked until the architect independently inspects the implementation and all
declared test commands pass.

## Optional gate selection

- Operator-selected gates: `qa-engineer`, `mcp-specialist`.
- The mandatory reviewer pair remains required.
- Gate and reviewer reports must remain independently produced.

## Agents, reviewers, and context

- Implementer: `python-implementer`.
- Independent reviewers: `reviewer` and `reviewer-2`, using
  `openai/gpt-5.6-luna` as explicitly directed by the operator.
- Optional gates: `qa-engineer`, `mcp-specialist`, using
  `openai/gpt-5.6-luna`.
- Context reviewer: required after implementation, tests, and review.
- Model-family diversity is not claimed because the operator selected one
  model for all delegated agents.

## Worktree plan

Not parallelized. Policy model, resolver, CLI, engine interaction, and tests
share the same correction contract.

## Risks and open decisions

- Outside paths are identified as absolute paths; symlink and script behavior
  remains best effort and is not a complete security boundary.
- The correction intentionally does not preserve legacy policy values.
- No unresolved design decision remains for this correction scope.

## Completion evidence

The implementer completed the initial correction and all declared verification
commands passed. Architect pre-review inspection found one effective-plan
intersection bug: with both outside policies set to `deny`, repository-relative
read and write checks returned false despite the approved repository `allow`.
The same implementer session corrected the intersection and added regression
coverage.

Architect independently reran the declared verification after the
continuation:

- focused pytest — exit 0; 87 passed;
- full pytest — exit 0; 543 passed;
- focused Ruff — exit 0; all checks passed;
- mypy — exit 0; no issues in 77 source files;
- `git diff --check` — exit 0; no output.

An additional direct resolver check confirmed repository-relative read/write
remains allowed when both outside policies are `deny`, while absolute outside
read/write remains denied. No warnings, commits, or pushes were produced.
Review launch is now authorized by fresh verification evidence.

## Consolidated corrective review report

The independent reviewer pair and selected gates completed their corrective
scope reviews. All successful delegated reviews used `openai/gpt-5.6-luna` as
directed by the operator; model-family diversity is not claimed.

### Critical

None.

### High

#### HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001-HIGH-001 — Outside checks bypass effective intersections

- **Sources:** `reviewer`, `reviewer-2`, and `qa-engineer`; consolidated
  duplicate reports.
- **File and line:** `src/harpia/permissions/resolver.py:107-160` and
  `:617-650`.
- **Violated criterion:** Absolute outside read/write checks must use stored
  policy while preserving effective role, task/component scope, and harness
  capability intersections.
- **Evidence:** `can_read()` and `can_write()` select
  `outside_*_permission` directly for absolute paths instead of first
  requiring executable effective `filesystem.read`/`filesystem.write`.
  Independent probes showed `permission_for(...) == "deny"` while absolute
  outside read/write returned `True` for a role or harness that had denied
  filesystem access.
- **Cause:** Outside permissions were added as independent plan fields rather
  than being derived through the existing effective permission intersection.
- **Impact:** A read-only, scope-restricted, or harness-denied plan can access
  arbitrary absolute outside paths when the project policy is `allow` or
  when `approve` is confirmed.
- **Potential solution:** Require the effective filesystem operation permission
  and applicable role/scope/harness restrictions before applying the outside
  read/write policy. Add regression tests for read-only roles, narrowed scopes,
  and unsupported harness capabilities.
- **Disposition:** Confirmed and blocking. No correction was started
  automatically.

### Medium

None.

### Low

None.

### Informational

#### HARPIA-PERMISSION-AUTHORITY-REVIEW-001-CORR-001-INFO-001 — Registry equality coverage gap

- **Source:** `qa-engineer`.
- **File and line:** `tests/test_init.py:484-513`.
- **Violated criterion:** None directly; this is a coverage gap against the
  persistence acceptance criterion.
- **Evidence:** Tests do not initialize distinct outside read/write values and
  compare both project metadata and registry snapshots for those fields.
- **Cause:** Existing persistence assertions cover a Git field but not the new
  outside filesystem fields.
- **Impact:** A project/registry divergence for the new fields could escape
  focused tests.
- **Potential solution:** Add a test selecting distinct outside values and
  assert equality in both persisted locations.
- **Disposition:** Informational coverage gap; non-blocking unless the
  operator includes it in a correction scope.

## Corrective review results without findings

- `mcp-specialist`: no MCP boundary findings.
- The MCP gate confirmed no changes to MCP adapters, harness registration,
  installer, protocol, or installed core.

## Corrective verification evidence

The architect independently ran:

- focused pytest — exit 0; 87 passed;
- full pytest — exit 0; 543 passed;
- focused Ruff — exit 0; all checks passed;
- mypy — exit 0; no issues in 77 source files;
- `git diff --check` — exit 0; no output;
- direct resolver probe — passed for repository allow with outside deny.

No live native-harness enforcement was run. No commit or push was performed.

## Corrective operator disposition

Promotion is blocked by the High finding above. The operator must approve a
correction scope or explicitly approve the residual finding before any
promotion decision. The informational coverage gap remains optional.

## Deviation report and operator disposition

The origin findings are preserved in the archived origin task. This correction
contains only the three accepted findings and their bounded solution scope.

The operator authorized a replacement integration correction for the blocking
outside-intersection finding. The compatibility finding and deferred Docker
and coverage observations remain excluded. This task is deprecated without
rewriting its historical reports.
