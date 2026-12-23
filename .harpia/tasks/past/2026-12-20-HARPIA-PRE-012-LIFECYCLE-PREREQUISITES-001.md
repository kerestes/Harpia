---
signature_version: 2
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
kind: standard
status: deprecated
date: '2026-12-20'
module: permissions, agents, worktree
objective: Restore the architect permission and prepared-worktree harness prerequisites
  before the System One MCP contract work.
scope_summary: Ensure architect external-directory access materializes as confirmation-required
  and verify parent native harness restoration for prepared worktrees without changing
  the later System One operation contract.
keywords:
- architect-permissions
- external-directory
- harness
- lifecycle
- pre-012
- worktree
origin_task: null
replacement_task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
accepted_findings: []
result_summary: The lifecycle prerequisite implementation completed its focused and
  architect-owned complete-suite verification, but independent review confirmed four
  Medium deviations and additional Low/Informational observations. The operator requested
  a corrective cycle for the architect permission floor, root-granular harness inheritance,
  source-root ownership, safe destination-marker reads, valid-parent fallback behavior,
  and cross-harness regression coverage. The original task is deprecated without claiming
  those findings corrected.
verification_summary: 'Focused perimeter: exit 0, 158 passed after corrections. Architect-owned
  uv run pytest: exit 0, 2027 passed, 2 existing FastMCP deprecation warnings. git
  diff --check: exit 0. Ruff exited 1 with 42 pre-existing out-of-scope findings;
  mypy exited 1 with 20 remaining pre-existing out-of-scope findings. implementation_triage
  was unavailable on every attempt. Final context-reviewer handoff updated only .harpia/context/**
  and its diff check passed. Independent participants persisted five review bundles;
  advisory consolidation returned human_review_required/finding_malformed and did
  not alter findings.'
source_path: .harpia/tasks/future/pre-012-lifecycle-alignment/001-system-one-availability-contract.md
---

# Active task: Lifecycle prerequisites before the System One contract

## Scope clarification

This task is the prerequisite correction identified while refining future card
001. It does not implement or reformulate the System One availability contract.
Worktree removal remains assigned to future card
`.harpia/tasks/future/pre-012-lifecycle-alignment/008-worktree-removal-contract.md`.

## Plan objectives

- OBJ-001: Give the `architect` a mandatory semantic minimum of
  `external_directory: ask` across supported harnesses while retaining
  systemic protected-path denials.
- OBJ-002: Make Harpia worktree creation automatically inherit the parent
  project-local native harness when the source is a valid Harpia project and
  the Git-created destination did not already materialize that harness.
- OBJ-003: Derive and locally write the destination `.harpia/project.yml` from
  the valid Harpia parent and attempt best-effort coordination registration
  without adding branch persistence to project identity.

## Included work

- Update the effective permission/materialization boundary so the architect's
  semantic permission plan and native harness representation never reduce the
  mandatory external-directory floor below `ask`.
- Preserve systemic denials for secrets, installed Harpia resources, and
  protected paths. This task does not grant unrestricted filesystem access.
- Detect a valid source Harpia project through its nearest valid
  `.harpia/project.yml`.
- For a valid Harpia source, use its one persisted supported harness and derive
  a new destination project identity with the source as parent.
- Create the Git worktree and then ensure the destination has the parent
  project-local harness. If the destination harness is already materialized by
  Git, treat its presence as sufficient and do not inspect, replace, or copy
  it. If it is absent, copy the parent harness content, including user
  customizations, through the bounded write boundary.
- Register the derived destination instance best-effort after local preparation
  and report the existing coordination outcome without claiming cross-store
  atomicity.
- Keep non-Harpia sources generic: create the Git worktree without Harpia
  identity, harness inheritance, or coordination registration.

## Non-goals

- No System One availability contract, MCP tool-listing change, provider
  fallback redesign, or MCP cache-refresh behavior.
- No worktree-removal command or branch deletion.
- No copying of `.harpia` context, tasks, findings, history, credentials, or
  global configuration.
- No branch field in `.harpia/project.yml` or the coordination index.
- No verification or replacement of a destination harness that Git already
  materialized; presence is the approved guarantee for this task.
- No remote writes, commits, pushes, or history rewriting.

## Permitted files

- `src/harpia/permissions/resolver.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/create_worktree.py`
- Direct CLI/MCP worktree companions only if the implementation requires
  changing the approved automatic-inheritance contract.
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_worktree_preparation.py`
- `tests/test_mcp_worktree.py`
- `tests/test_cli_worktree.py`
- `.harpia/tasks/current.md` body appended at EOF only

## Acceptance criteria

- [ ] The effective architect plan always exposes the semantic
      `external_directory: ask` minimum for supported harnesses where the
      capability is represented, and never lowers it to `deny` solely because
      of role metadata.
- [ ] Systemic secret, installed-core, and protected-path denials remain
      enforced and tested.
- [ ] A valid Harpia parent automatically creates a derived destination
      `.harpia/project.yml` with the same family, a new instance, and the
      parent instance as `derived_from_instance_id`.
- [ ] The destination inherits the parent native harness only when the Git
      worktree did not already materialize it; an already-present harness is
      preserved without inspection or replacement.
- [ ] Parent harness customizations copied because the destination was missing
      remain byte-identical in the destination.
- [ ] A non-Harpia source remains a generic Git worktree without Harpia
      identity or harness inheritance.
- [ ] Coordination registration is attempted after local preparation and its
      `registered`, `pending`, or `unavailable` outcome is reported without
      rolling back the local worktree.
- [ ] No branch field or unrelated `.harpia` state is introduced.
- [ ] Focused perimeter tests pass, followed by the architect-owned complete
      suite and approved static checks.

## Verification ownership

- Implementer focused command:

  ```text
  uv run pytest -q tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_worktree_preparation.py tests/test_mcp_worktree.py tests/test_cli_worktree.py
  ```

- Architect-owned complete-suite hard gate:

  ```text
  uv run pytest
  ```

- Additional architect-owned checks:

  ```text
  uv run ruff check .
  uv run mypy
  git diff --check
  ```

The architect records the exact commands, exit codes, warnings, duration when
available, and limitations. Reviewers and gates do not rerun the repository
suite unless the architect explicitly authorizes a command and records why.

## Optional gate selection

Pending canonical gate selection. No optional gate is selected yet.

## Agents, reviewers, and context

- Implementer: pending availability and launch authorization after gate
  selection.
- Independent reviewers: `reviewer` and `reviewer-2`, subject to live model
  resolution and availability.
- Final context review: required in a normal completed cycle.

## Risks and limitations

- A destination harness already present from Git is accepted without content
  verification by explicit operator decision.
- A source without a valid `.harpia/project.yml` is intentionally generic,
  even if native harness directories happen to exist.
- Coordination registration is best-effort and is not atomic with Git or local
  file writes.
- Native harness enforcement may differ, but the semantic architect minimum
  remains `external_directory: ask`.

## Gate selection

The architect attempted the exact-instance `list_agents` availability check
before selection, but Harpia returned `Agent listing is temporarily
unavailable`; that failure is recorded as a limitation and is not treated as
availability evidence. The selected project inventory and materialized native
artifacts supplied the following currently declared gate IDs to
`select_gates`:

- `system-design-reviewer`
- `security-reviewer`
- `mcp-protocol-reviewer`
- `cli-reviewer`
- `filesystem-reviewer`
- `qa-regression-reviewer`

The selector returned:

```yaml
status: selected
answers:
  system-design-reviewer: no
  security-reviewer: yes
  mcp-protocol-reviewer: no
  cli-reviewer: no
  filesystem-reviewer: yes
  qa-regression-reviewer: yes
suggested_gates:
  - security-reviewer
  - filesystem-reviewer
  - qa-regression-reviewer
unclear_gates: []
operator_confirmation_required: false
```

Because more than two gates were suggested, launch is paused for the
operator's choice to launch all suggested gates or a subset. No subset is
ranked or recommended here.

The operator authorized launching all three suggested gates:

- `security-reviewer`
- `filesystem-reviewer`
- `qa-regression-reviewer`

The implementer is `backend-developer`. The canonical registry declares this
role with the `implementation` permission profile, the current project
inventory includes it, and its OpenCode materialization is present. The
  instance-bound `list_agents` check was unavailable, so that limitation remains
  recorded rather than hidden.

## Implementation and pre-review evidence

The implementer reported changes limited to:

- `src/harpia/permissions/resolver.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/create_worktree.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_worktree_preparation.py`

The implementer's focused perimeter command was:

```text
uv run pytest -q tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_worktree_preparation.py tests/test_mcp_worktree.py tests/test_cli_worktree.py
```

It completed with exit code 0: `152 passed in 258.53s`. The implementer
reported that initial RED tests failed before the implementation and the
focused suite passed after the changes. The implementer did not run the
complete suite, Ruff, mypy, or `git diff --check`.

The architect called `implementation_triage` with the exact instance directory
and this factual report before the complete suite. Harpia returned
`Unable to assess implementation report for the supplied directory`; this is
recorded as unavailable triage, not successful triage. The architect therefore
performed a manual comparison of the report against the task objectives and
inspected the six-file diff. No discrepancy was found in that manual check.

## Pre-review correction amendment — 2026-12-21

### Evidence requiring correction

The architect-owned complete-suite command was:

```text
uv run pytest
```

It completed with exit code 1 after 1406.98s: `2021 passed, 5 failed, 2
warnings`. The failures were:

- three new architect materialization tests raised `NameError` because
  `plan_stack_agent_materialization` was not imported in their test scope;
- `test_systemic_path_guard_classifies_and_protects_reserved_roots` and
  `test_symlink_escape_is_not_project_contained` observed external writes as
  allowed for a non-architect implementation plan.

The focused evidence recorded above is invalid for the changed code until this
amendment passes the focused perimeter and the complete suite passes again.

### Required correction

- Restore the existing default external-write permission semantics for
  non-architect profiles when no project policy is supplied, so external paths
  remain confirmation-required and the existing systemic/symlink guards
  continue to deny unsafe writes.
- Retain the architect-only mandatory semantic floor of
  `external_directory: ask`; do not broaden it to unrestricted writes.
- Add the missing test import without changing the test's intended assertions.

### Permitted files

- `src/harpia/permissions/resolver.py`
- `tests/test_agent_materialization.py`
- `tests/test_agent_permissions.py`
- `.harpia/tasks/current.md` body appended at EOF only

### Verification

The implementer must rerun the focused perimeter:

```text
uv run pytest -q tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_worktree_preparation.py tests/test_mcp_worktree.py tests/test_cli_worktree.py
```

After the correction, the architect must rerun the complete suite exactly:

```text
uv run pytest
```

The previous complete-suite result remains failed and invalid for the
corrected code until this rerun completes. No reviewers or gates have launched,
so this remains the pre-review append correction loop within the original task
perimeter.

### Correction evidence

The same implementer completed the amendment and changed only:

- `src/harpia/permissions/resolver.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`

The exact focused perimeter command was rerun and completed with exit code 0:
`158 passed in 226.46s`. The correction restored
`requires_confirmation` as the default external-write permission for
non-architect profiles without a project policy, preserved the architect-only
`external_directory: ask` floor and systemic/symlink guards, and added the
missing test import. A first post-correction focused attempt exposed an
incomplete new test fixture; the implementer bounded that fixture and reran
the exact focused command successfully.

The architect called `implementation_triage` again with the exact instance
directory and the corrected factual report. Harpia again returned
`Unable to assess implementation report for the supplied directory`; this is
recorded as unavailable triage, not successful triage. The architect will
manually compare the corrected report and diff before rerunning the complete
suite.

## Static-check correction amendment — 2026-12-21

### Evidence

After the corrected complete suite passed, the architect ran the declared
static checks:

- `uv run ruff check .` exited 1 with 42 findings in pre-existing files
  outside this task's changed behavior, including the already known
  implementation-triage/list-agents formatting and typing surface.
- `uv run mypy` exited 1 with 25 findings. New in-scope errors were reported
  in `create_worktree.py` for inferred empty-tuple types in the automatic
  inheritance branches. Other findings were pre-existing errors in
  implementation-triage, selective agent materialization/listing, and the
  known `HarnessSettings.name` integration surface.
- `git diff --check` exited 0.

### Required correction

- Add explicit union/path tuple annotations in `create_worktree.py` so the
  automatic native-harness, recreate, and copy branches type-check without
  changing their behavior.
- Do not repair unrelated pre-existing Ruff or mypy findings in this task.

The corrected application/test files invalidate the prior full-suite evidence;
the architect must rerun the focused perimeter and the complete suite after
this amendment. No reviewers or gates have launched.

### Static correction evidence

The same implementer corrected only
`src/harpia/engine/use_cases/create_worktree.py` by adding explicit
`ProjectFile | ProjectBinaryFile` and path-tuple annotations to the automatic
inheritance, recreate, and copy branches. Runtime behavior and
worktree/permission semantics were unchanged.

The exact focused perimeter command was rerun and completed with exit code 0:
`158 passed in 228.33s`. No tests were changed in this amendment.

The architect called `implementation_triage` again with the exact instance
directory and the corrected factual report. Harpia again returned
`Unable to assess implementation report for the supplied directory`; this is
recorded as unavailable triage, not successful triage. The architect will
manually inspect the final diff before the complete-suite rerun.

## Final verification evidence before review

After the static type correction, the architect-owned complete-suite command
was rerun:

```text
uv run pytest
```

It completed with exit code 0: `2027 passed, 2 warnings` in 1347.59s. The
warnings are the existing FastMCP deprecation warnings for `Tool.inputSchema`
and `Tool.outputSchema`.

The final static checks were:

- `git diff --check`: exit 0.
- `uv run ruff check .`: exit 1 with 42 pre-existing findings outside the
  task's changed behavior, primarily implementation-triage/list-agents
  formatting and related existing files.
- `uv run mypy`: exit 1 with 20 remaining pre-existing findings outside this
  task, including implementation-triage, selective materialization/listing,
  and the known `HarnessSettings.name` integration surface. The new
  `create_worktree.py` annotation errors introduced by the task are resolved.

No application or test files may be changed after this verification without
invalidating the suite evidence and requiring another architect-owned complete
suite run. The static-check limitations are recorded and do not claim Ruff or
mypy success.

## Consolidated deviation report

The independent reports were resumed from the exact instance. Participants
actually present were `reviewer`, `reviewer-2`, `security-reviewer`,
`filesystem-reviewer`, and `qa-regression-reviewer`. Findings below are
ordered by severity. Duplicate observations are grouped, with all source
participants retained.

### Medium findings

#### PERM-EXT-DIR-FLOOR-001 — Architect floor can become `deny`

- **Participants/source:** `reviewer` (`RVW-001`).
- **Location:** `src/harpia/permissions/resolver.py:921-930`;
  `src/harpia/agents/materialization.py:424-435`.
- **Criterion:** OBJ-001 and acceptance criterion 1 require a mandatory
  semantic `external_directory: ask` minimum.
- **Evidence:** With valid `filesystem_outside_write: deny`, the semantic plan,
  OpenCode rule, and instruction disclosure become `deny`.
- **Cause/impact:** The clamp raises `allow` but permits `deny`; the native
  renderer then preserves the denial, contradicting the unconditional floor.
- **Potential solution:** Raise project-policy `deny` to
  `requires_confirmation` for the architect, or explicitly decide that a
  project deny overrides the floor and amend the task contract.
- **System One:** `human_review_required`, diagnostic `finding_budget_exceeded`
  in the participant report; advisory consolidation returned
  `finding_malformed`.

#### WORKTREE-CODEX-PARTIAL-001 — Partial Codex harness inheritance

- **Participants/source:** `reviewer` (`RVW-003`) and `reviewer-2`
  (`reviewer2-002`); grouped duplicate.
- **Location:** `src/harpia/engine/use_cases/create_worktree.py:448-453,
  527-538`.
- **Criterion:** OBJ-002 and acceptance criterion 4 require inheriting absent
  parent harness content while preserving already materialized content.
- **Evidence:** With `.agents` present but `.codex` absent, no `.codex` is copied
  and the receipt lists both roots as preserved, including the nonexistent one.
- **Cause/impact:** Any-root presence suppresses all inheritance and the
  preserved-path report is inaccurate.
- **Potential solution:** Handle each native root independently and report
  only actual preserved/created paths.
- **System One:** `consistent`/`no_suspicion_detected` in participant reports;
  advisory consolidation returned `finding_malformed`.

#### WORKTREE-NESTED-SOURCE-001 — Nested non-Harpia source inherits ancestor

- **Participant/source:** `reviewer-2` (`reviewer2-001`).
- **Location:** `src/harpia/engine/use_cases/create_worktree.py:654-669`;
  `src/harpia/config/project_origin.py:73`.
- **Criterion:** A non-Harpia source must remain generic.
- **Evidence:** A nested plain Git repository without its own `.harpia` marker
  inherited an ancestor project's identity, harness, and coordination edge.
- **Cause/impact:** `resolve_local_instance` climbs to an ancestor and the
  worktree flow does not require the resolved root to equal the Git source
  root.
- **Potential solution:** Require `resolved_source.directory == source_root`,
  add a nested-repository regression test, or explicitly approve ancestor
  inheritance and revise the contract.
- **System One:** `consistent`/`no_suspicion_detected`; advisory returned
  `finding_malformed`.

#### WORKTREE-MARKER-NOFOLLOW-001 — Unsafe destination metadata pre-read

- **Participants/source:** `filesystem-reviewer`
  (`FS-PRE012-IDENTITY-NOFOLLOW-001`) and `security-reviewer`
  (`SEC-PRE012-WORKTREE-METADATA-SYMLINK-001`); grouped duplicate.
- **Location:** `src/harpia/engine/use_cases/create_worktree.py:512-520,
  581-599`; `src/harpia/scaffolding/writer.py:249-325`.
- **Criterion:** Derived identity must be written through the bounded,
  symlink-safe boundary.
- **Evidence:** Automatic inheritance calls `Path.read_bytes()` on an existing
  destination `.harpia/project.yml` before the writer's no-follow validation;
  isolated probes reproduced symlink redirection and FIFO blocking.
- **Cause/impact:** A symlink, FIFO, or device can be followed or block before
  the later writer rejection.
- **Potential solution:** Acquire expected bytes using a descriptor-relative,
  `O_NOFOLLOW|O_NONBLOCK` regular-file read and fstat validation.
- **System One:** `consistent`/`no_suspicion_detected`; advisory returned
  `finding_malformed`.

### Low findings

#### WORKTREE-MULTI-HARNESS-001 — Silent generic fallback for valid unsupported/multiple harnesses

- **Participant/source:** `reviewer` (`RVW-002`).
- **Location:** `src/harpia/engine/use_cases/create_worktree.py:654-669,
  717-718`.
- **Criterion:** OBJ-003 and acceptance criterion 3 describe derivation for a
  valid Harpia parent.
- **Evidence:** Multiple or unsupported harness configurations silently return
  a generic worktree without derived identity or registration.
- **Potential solution:** Derive identity for every valid Harpia parent while
  gating only harness copying, or explicitly define the one-supported-harness
  condition in the contract and tests.
- **System One:** `consistent`/`no_suspicion_detected`; advisory returned
  `finding_malformed`.

#### WORKTREE-SOURCE-TOCTOU-001 — Source harness check-then-use race

- **Participant/source:** `filesystem-reviewer`
  (`FS-PRE012-HARNESS-READ-TOCTOU-002`).
- **Location:** `src/harpia/engine/use_cases/create_worktree.py:456-494`.
- **Criterion:** Source harness copying must retain proportional containment and
  symlink safety.
- **Evidence:** The implementation checks symlink/lstat state and then
  reopens the path with `read_bytes`; no concurrent race stress test was run.
- **Potential solution:** Read each source file once through an
  `O_NOFOLLOW|O_NONBLOCK` descriptor and validate the opened regular file.
- **System One:** `consistent`/`no_suspicion_detected`; advisory returned
  `finding_malformed`.

#### STATIC-CHECKS-001 — Declared static checks are not green

- **Participant/source:** `qa-regression-reviewer`
  (`QA-LIFECYCLE-STATIC-GATE-001`).
- **Location:** `.harpia/tasks/current.md` final verification evidence.
- **Criterion:** Acceptance criterion 9 requires approved static checks.
- **Evidence:** Ruff exited 1 with 42 pre-existing findings; mypy exited 1
  with 20 remaining pre-existing findings. `pytest` and `git diff --check`
  passed.
- **Potential solution:** Obtain an explicit operator waiver narrowing the
  criterion or resolve the repository-wide findings in a separate scope.
- **System One:** `human_review_required`; advisory returned
  `finding_malformed`.

#### CROSS-HARNESS-COVERAGE-001 — Missing repository regression coverage

- **Participant/source:** `qa-regression-reviewer`
  (`QA-LIFECYCLE-COVERAGE-002`).
- **Location:** `tests/test_worktree_preparation.py:181-255`.
- **Criterion:** Supported harness inheritance and generic fallback require
  regression coverage.
- **Evidence:** Repository tests cover OpenCode and a plain generic source;
  supplemental probes, not suite evidence, covered Codex, Claude Code, and
  native-looking generic directories.
- **Potential solution:** Parameterize supported-harness tests and add a
  non-Harpia source with native-looking directories.
- **System One:** `consistent`/`no_suspicion_detected`; advisory returned
  `finding_malformed`.

### Informational finding

#### ARCHITECT-PROFILE-PLANNER-001 — Planner shares the architect floor

- **Participant/source:** `reviewer-2` (`reviewer2-003`).
- **Location:** `src/harpia/agents/materialization.py:1220-1441`;
  `libraries/agents/planner.md:6`.
- **Criterion:** The correction amendment described the floor as
  architect-only.
- **Evidence:** Planner uses the `architect` permission profile, so its native
  rendering also receives `external_directory: ask`; no planner-specific test
  locks this behavior.
- **Potential solution:** Record whether the floor is profile-level or
  architect-agent-specific and add a planner assertion if profile-level is
  intended.
- **System One:** `consistent`/`no_suspicion_detected`; advisory returned
  `finding_malformed`.

The canonical advisory `harpia_review_findings` call was made without a
`participant_id` after consolidation. It returned `human_review_required` and
`finding_malformed` for all nine consolidated positions. It wrote nothing and
does not validate, change severity, correct code, or authorize promotion.

## Architect analysis and operator correction disposition

The operator requested a corrective cycle after the consolidated review.
The following are confirmed deviations and are included in the corrective
scope:

- `RVW-001` / `PERM-EXT-DIR-FLOOR-001`: the architect floor must remain
  `external_directory: ask` even under a project outside-write deny, while
  protected-path guards remain effective.
- `RVW-003` / `reviewer2-002` / `WORKTREE-CODEX-PARTIAL-001`: Codex harness
  inheritance must be root-granular and receipt paths must be truthful.
- `reviewer2-001` / `WORKTREE-NESTED-SOURCE-001`: a nested Git source must not
  inherit an ancestor Harpia project unless the source-root ownership contract
  explicitly says so; the correction will enforce the source-root contract.
- `FS-PRE012-IDENTITY-NOFOLLOW-001` /
  `SEC-PRE012-WORKTREE-METADATA-SYMLINK-001` /
  `WORKTREE-MARKER-NOFOLLOW-001`: destination project-marker expected-byte
  reads must use the no-follow, nonblocking safety boundary before any read.
- `RVW-002` / `WORKTREE-MULTI-HARNESS-001`: valid Harpia identity derivation
  must not silently fall back to a generic worktree for multiple or unsupported
  harness declarations; the corrective task will define and test the explicit
  outcome while preserving the no-invented-harness rule.
- `QA-LIFECYCLE-COVERAGE-002` / `CROSS-HARNESS-COVERAGE-001`: add focused
  repository coverage for Codex, Claude Code, partial native roots, and
  non-Harpia sources containing native-looking directories.

The following are confirmed observations but are excluded from this corrective
cycle as disproportionate or pre-existing residuals:

- `FS-PRE012-HARNESS-READ-TOCTOU-002` / `WORKTREE-SOURCE-TOCTOU-001`: the
  source check-then-use race is real, but concurrent source mutation and
  descriptor-relative race elimination are outside this local lifecycle
  correction's approved perimeter.
- `QA-LIFECYCLE-STATIC-GATE-001` / `STATIC-CHECKS-001`: repository-wide Ruff
  and mypy failures predate this task and remain a disclosed baseline
  limitation; this correction will not absorb unrelated static cleanup.

`reviewer2-003` / `ARCHITECT-PROFILE-PLANNER-001` is classified as an
informational scope observation, not a confirmed defect: the semantic floor is
profile-level, and planner shares the architect permission profile by the
existing registry design. No correction is authorized for that observation.

The advisory consolidation returned `finding_malformed` for every submitted
position and is unavailable as evidence. The corrective cycle must rely on the
participant reports, direct inspection, and fresh verification.

## Reviewer model resolution

Immediately before review launch, Harpia resolved the exact instance with
harness `OpenCode` and shared semantics:

- `reviewer`: requested `mimo/mimo-v2.6-pro`, source `project`, materialized
  status `matched`.
- `reviewer-2`: requested `mimo/mimo-v2.6-pro`, source `project`, materialized
  status `matched`.

The harness attested both materialized model values as
`mimo/mimo-v2.6-pro`. Both reviewers therefore use the same model family; no
cross-family diversity claim is made.
