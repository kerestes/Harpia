---
signature_version: 2
task_id: HARPIA-INSTALL-MANAGED-FINALIZATION-001
kind: standard
status: promoted
date: '2026-12-02'
module: install
objective: Separate managed-interpreter local configuration/launcher finalization
  from reserved MCP registration and rollback coordination.
scope_summary: Extract finalization and registration into focused installer modules;
  preserve continuation protocol, current ownership/conflict behavior, and rollback
  scope.
keywords:
- continuation
- finalization
- installer
- registration
- rollback
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Extracted managed local finalization and external registration into
  focused modules; operator approved promotion after successful independent reviews
  and context handoff.
verification_summary: 'Focused tests: 34 passed; full suite: 291 passed; Ruff, mypy
  (76 source files), and git diff --check passed. reviewer-2 reran all five; reviewer-1
  and selected mcp-specialist/security-reviewer reviews completed. Context handoff
  reviewed by architect. HARPIA-CYCLE7-HIGH-001 remains accepted and unresolved.'
source_path: .harpia/tasks/future/015-installer-managed-finalization.md
---

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: standard
- Authorization: The operator authorized the canonical development cycle on 2026-12-02 (“pode lancar o ciclo canonico de dev”) and reaffirmed implementation authorization on 2026-12-02 (“tente novamente, e pode seguir pra implemntaçao”).
- Origin task: none
- Replacement task: none

## Objective

Separate local configuration/launcher finalization from reserved MCP registration
and registration snapshot/restore coordination in the managed-interpreter
continuation, while preserving existing behavior and protocol.

## Context and approved decisions

- Dependency-dependent finalization runs with the managed interpreter.
- Continuation state is typed, non-secret, and its serialization and validation
  must remain unchanged.
- Global configuration, exact launchers, and the reserved `harpia` MCP entry
  retain current ownership and overwrite/conflict rules.
- Harness-specific formats and behavior remain owned by harness adapters.
- Known OpenCode rollback limitations remain accepted and must not be described
  as fixed by this extraction.
- Task 014, `014-installer-staging-lifecycle.md`, is present in the current
  repository history; this task is its planned dependent task.
- Relevant context: `.harpia/context/current_state.md`,
  `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and
  `.harpia/context/decisions.md`.

## Scope and non-goals

### Included

- Extract config validation/writing and managed launcher creation to
  `src/harpia/install/finalization.py`.
- Extract external launcher handling, supported-adapter registration, and
  registration snapshot/restore coordination to
  `src/harpia/install/registration.py`.
- Keep `continuation.py` as the managed-process entrypoint and protocol
  coordinator.
- Preserve required-artifact checks, completion JSON, warning propagation, and
  failure exit behavior.

### Excluded

- Changes to harness adapter schemas or supported harnesses.
- Changes to uninstall ordering or ownership.
- General transaction frameworks or broader rollback guarantees.
- Changes to Ollaya endpoint/model selection.
- Removal or archival of `install/manifest.py`.
- Fixing accepted OpenCode multi-layer rollback limitations.

## Permitted files

- `src/harpia/install/continuation.py`
- `src/harpia/install/continuation_state.py`
- `src/harpia/install/paths.py`
- New `src/harpia/install/finalization.py`
- New `src/harpia/install/registration.py`
- `src/harpia/adapters/harness/**` only for an essential narrow import/API
  adjustment; adapter behavior must not change.
- `tests/test_install_lifecycle_stage1_stage2.py`
- `tests/test_install_real.py`
- `tests/test_harness_adapters.py`
- `tests/test_mcp_runtime_corrections.py`

Do not modify unrelated existing worktree changes. At task creation,
`.harpia/tasks/future/README.md` already had an unrelated uncommitted edit; it is
outside this whitelist and must remain untouched.

## Acceptance criteria

- [x] Continuation delegates local config/launcher finalization and harness
      registration to distinct focused components.
- [x] Continuation state serialization and validation remain unchanged.
- [x] Existing and generated global configuration follow current validation and
      authorization behavior.
- [x] Conflicting user-local launchers remain preserved and reported.
- [x] Only the reserved `harpia` registration is modified.
- [x] Failed registration restores the same snapshot scope as before.
- [x] Completion status is emitted only after all required finalization succeeds.
- [x] Known residual rollback limitations are still reported as unresolved.

## Verification

```bash
uv run pytest tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py
uv run pytest
uv run ruff check .
uv run mypy
git diff --check
```

Record exact commands, exit codes, warnings, and limitations in completion
evidence. Do not claim unrun checks passed.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: `mcp-specialist`,
  `security-reviewer`.
- Gate selections declined by the operator: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.
- Model-family diversity must be checked and disclosed if unavailable.

## Worktree plan

Serial task 4 of 5; not parallelized. Depends on task 3 and precedes task 5.

## Risks and open decisions

- Snapshot/restore scope must match files actually changed.
- Registration must remain the final fallible external-integration boundary.
- Do not imply that the accepted multi-layer OpenCode rollback limitation is
  fixed by moving code.
- The operator selected both proposed optional gates; no gate-selection question
  remains.

## Completion evidence

Cycle authorized on 2026-12-02. Task header normalized through the Harpia
`sign_task` tool before task-file creation.

Implementation was delegated to `python-implementer`. Its report states that the
continuation now delegates to the focused finalization and registration modules,
with continuation state and output protocol preserved. The architect inspected
the current diff and the extracted modules.

Fresh architect verification on 2026-12-02:

- `uv run pytest tests/test_install_lifecycle_stage1_stage2.py tests/test_install_real.py tests/test_harness_adapters.py tests/test_mcp_runtime_corrections.py` — exit 0; 34 passed.
- `uv run pytest` — exit 0; 291 passed.
- `uv run ruff check .` — exit 0; all checks passed.
- `uv run mypy` — exit 0; no issues found in 76 source files.
- `git diff --check` — exit 0; no output.

The implementer reported an initial focused run with three failures because
tests still mocked adapter registration on `continuation`; it updated those
mocks to the extracted registration module. The final focused and full-suite
runs passed. This transient test adjustment is not an unresolved failure.

The pre-existing `.harpia/tasks/future/README.md` modification remains
untouched and outside task scope.

Final context handoff completed by `context-reviewer` on 2026-12-02 and reviewed
by the architect:

- `.harpia/context/modules.md` now maps `finalization.py`,
  `registration.py`, and `continuation.py`.
- `.harpia/context/architecture.md` and `.harpia/context/current_state.md`
  record the verified split in responsibilities and preserve
  `HARPIA-CYCLE7-HIGH-001` as unresolved.
- No context index, decisions, or focused domain document changes were warranted.
- The context reviewer could not independently inspect Git diff/status or rerun
  tests because shell access was denied during its handoff. The architect
  inspected the exact context diff and ran `git diff --check`; the recorded
  fresh tests and static checks remained the verification evidence.

Independent review and gates completed on 2026-12-02:

- `reviewer` (OpenAI, `openai/gpt-6-luna`) found no confirmed deviations. It
  reviewed the recorded verification evidence but did not rerun checks.
- `reviewer-2` (`mimo-v2.6-pro`, Mimo family) found no confirmed deviations and
  independently reran all five task verification commands successfully: focused
  tests (34 passed), full suite (291 passed), Ruff, mypy (76 source files), and
  `git diff --check`.
- Selected `mcp-specialist` gate reported no MCP protocol/registration behavior
  findings. It raised `MCP-SCOPE-001` concerning the unrelated README edit;
  architect disposition is recorded below.
- Selected `security-reviewer` gate identified only the known
  `HARPIA-CYCLE7-HIGH-001` OpenCode multi-layer rollback residual and explicitly
  classified it as accepted and unresolved, not introduced by this extraction.
  Its focused tests passed (34 passed); it did not claim other checks.

Reviewer-family diversity is confirmed between the two general reviewers
(OpenAI and Mimo). The implementer's model family is unknown, so diversity
between both reviewers and the implementer is not claimed. Gate model details
are only recorded to the extent reported.

Initial repository state: `HEAD` was `50bee84`; an unrelated pre-existing
uncommitted modification to `.harpia/tasks/future/README.md` was observed and
excluded from this task.

## Deviation report and operator disposition

### Confirmed deviations

None.

### Ordered findings and observations

#### High — HARPIA-CYCLE7-HIGH-001: OpenCode multi-layer rollback residual (accepted, unresolved)

- **Source:** `security-reviewer`
- **File and line:** `src/harpia/install/registration.py:94-105`;
  `src/harpia/adapters/harness/opencode.py:87-115`
- **Criterion:** Preserve the prior registration snapshot/restore scope and
  continue reporting known rollback limitations as unresolved.
- **Evidence:** The current snapshot is per adapter target, while OpenCode stale
  entry migration may modify multiple JSON/JSONC layers; a later failure can
  leave a layer referencing a replacement runtime.
- **Cause:** The known adapter mutation scope exceeds a single target in this
  accepted residual scenario.
- **Impact:** A failed registration can leave one OpenCode layer pointing at the
  replacement runtime during rollback.
- **Potential solution:** A separate authorized task could make adapters expose
  all files they may modify and snapshot/restore that set.
- **Disposition:** Accepted pre-existing residual; explicitly unresolved and not
  fixed or broadened by this extraction. Not a confirmed deviation from this
  task's extraction scope.

#### Low — MCP-SCOPE-001: Pre-existing future README edit observed in the worktree

- **Source:** `mcp-specialist`
- **File and line:** `.harpia/tasks/future/README.md:56-69`;
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MANAGED-FINALIZATION-001.md:100-102`
- **Criterion:** Keep unrelated changes outside this task's whitelist untouched.
- **Evidence:** The README contains an unrelated planning-only section. The
  architect's initial pre-implementation `git status` already showed this file
  modified at `HEAD 50bee84`, before implementation began; the task records
  that baseline and the file was not edited by the implementer.
- **Cause:** An unrelated pre-existing planning change was present in the
  working tree.
- **Impact:** It appears in the overall worktree diff, but is not part of this
  task's implementation changes.
- **Potential solution:** Keep it separate and preserve its existing content; do
  not revert or absorb it into this task.
- **Disposition:** Rejected as a task-introduced deviation based on recorded
  pre-implementation repository state; out-of-scope work remains untouched.

#### Informational — OBS-01: Shared launcher-write helper crosses the module boundary

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/install/finalization.py:20`;
  `src/harpia/install/registration.py:9,53`
- **Criterion:** Distinct finalization and registration components.
- **Evidence:** Registration imports and calls `write_launcher` from
  `finalization.py`; the helper is used for both managed and user-local
  launchers.
- **Cause:** The launcher-writing primitive is shared by the two phases.
- **Impact:** Minor coupling; no behavioral drift was found, and the acceptance
  criterion for distinct components is met.
- **Potential solution:** If a cleaner boundary is separately desired, consider
  relocating the shared primitive to an appropriate launcher/path module.
- **Disposition:** Non-finding; no change requested for this task.

#### Informational — OBS-02: Module map awaits final context handoff

- **Source:** `reviewer-2`
- **File and line:** `.harpia/context/modules.md:14`;
  `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MANAGED-FINALIZATION-001.md:86-98`
- **Criterion:** Update the module map when files move or a responsibility is
  added.
- **Evidence:** The module map does not yet list the new
  `install/finalization.py` and `install/registration.py` modules. Context files
  are outside the implementation whitelist and the context reviewer is the
  designated final context-maintenance step.
- **Cause:** Context maintenance follows implementation and review.
- **Impact:** The module map remains stale until context review.
- **Potential solution:** If the operator approves, have `context-reviewer`
  update the affected context before promotion.
- **Disposition:** Not an implementation deviation. The context handoff was
  completed and its diff was reviewed by the architect.

#### Informational — OBS-03: Final report should restate unresolved rollback residual

- **Source:** `reviewer-2`
- **File and line:** `.harpia/tasks/past/2026-12-02-HARPIA-INSTALL-MANAGED-FINALIZATION-001.md:156-184`
- **Criterion:** Keep known residual rollback limitations explicitly reported as
  unresolved.
- **Evidence:** The task and maintained context document
  `HARPIA-CYCLE7-HIGH-001` as unresolved; the final completion report should
  explicitly state that this extraction did not fix it.
- **Cause:** The task is still awaiting operator disposition and promotion.
- **Impact:** Without an explicit final statement, the promotion record could
  understate the residual.
- **Potential solution:** Preserve the explicit unresolved-risk statement in the
  final disposition/report.
- **Disposition:** Accepted reporting action; no implementation change.

#### Informational — OOS-02: Similar registration module names

- **Source:** `reviewer-2`
- **File and line:** `src/harpia/adapters/harness/registration.py`;
  `src/harpia/install/registration.py`
- **Criterion:** None violated; observation only.
- **Evidence:** Both modules use the term `registration` in distinct package
  namespaces and own different responsibilities.
- **Cause:** Naming reflects each package's domain.
- **Impact:** Possible momentary reader confusion, with no ambiguity at the
  fully qualified path level.
- **Potential solution:** No change required; clarify package ownership in
  documentation if future confusion is observed.
- **Disposition:** Out-of-scope non-finding.

### Operator disposition

The operator approved promotion on 2026-12-02 after review, including the
pre-existing accepted unresolved `HARPIA-CYCLE7-HIGH-001` residual. This
disposition does not claim that residual is resolved. The required context
handoff completed and its diff was reviewed by the architect; task promoted.
