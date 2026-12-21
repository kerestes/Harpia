---
signature_version: 2
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-21'
module: permissions, agents, worktree
objective: Correct the confirmed lifecycle-prerequisite deviations before the System
  One MCP contract work.
scope_summary: Fix the architect permission floor, root-granular harness inheritance,
  source-root ownership, safe destination metadata reads, valid-parent fallback behavior,
  and missing cross-harness regression coverage.
keywords:
- architect-permissions
- codex
- corrective
- external-directory
- harness
- nested-repository
- pre-012
- symlink
- worktree
origin_task: .harpia/tasks/past/2026-12-20-HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001.md
replacement_task: null
accepted_findings:
- fs-pre012-identity-nofollow-001
- qa-lifecycle-coverage-002
- reviewer2-001
- reviewer2-002
- rvw-001
- rvw-002
- rvw-003
- sec-pre012-worktree-metadata-symlink-001
result_summary: The corrective lifecycle-prerequisite task was implemented and reviewed.
  It corrected the architect external_directory ask floor under project deny, root-granular
  OpenCode/Codex/Claude harness inheritance, source-root directory ownership, safe
  destination metadata snapshots, explicit invalid harness rejection, and cross-harness/generic
  regression coverage. The operator explicitly rejected the source-marker symlink
  and read_regular_file_bytes '..' observations as excessive defensive development
  for currently reachable production flows; they remain disclosed residual observations,
  not fixes. Remaining Low/Informational observations include the invalid zero-harness
  plus policy generic fallback, permission comment wording, and preparation=copy disclosure
  when no harness bytes were copied.
verification_summary: 'Focused corrective perimeter: exit 0, 172 passed in 378.59s.
  Focused Ruff: exit 0. git diff --check: exit 0. Architect-owned complete suite:
  exit 0, 2041 passed, 2 existing FastMCP deprecation warnings, 1610.72s. Implementation
  triage was unavailable and not treated as evidence. Final context-reviewer handoff
  updated only .harpia/context/** and its diff check passed. Five participant reports
  were persisted across reviewer, reviewer-2, security-reviewer, and filesystem-reviewer;
  qa-regression-reviewer was cancelled during network loss and submitted no report.
  Advisory consolidation returned human_review_required/finding_malformed and wrote
  nothing.'
source_path: .harpia/tasks/past/2026-12-20-HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001.md
---

# Corrective task: Lifecycle prerequisite deviations

## Origin and disposition

This is the corrective task for
`.harpia/tasks/past/2026-12-20-HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001.md`.
It addresses only the accepted finding IDs in the signed header. The original
task was deprecated after final context review; its body and findings bundle
remain archived verbatim.

## Plan objectives

- OBJ-001: Preserve the architect's mandatory semantic
  `external_directory: ask` floor even when project policy requests outside
  write denial, without weakening systemic path guards.
- OBJ-002: Make native harness inheritance root-granular and truthful for
  OpenCode, Codex, and Claude Code.
- OBJ-003: Restrict automatic inheritance to a Git source root that owns the
  valid Harpia project marker and make unsupported or ambiguous harness states
  fail explicitly rather than silently becoming generic.
- OBJ-004: Make automatic destination identity replacement safe against
  symlinked, special, or blocking project markers.
- OBJ-005: Add repository regression coverage for all supported harnesses,
  partial native roots, and generic repositories containing native-looking
  directories.

## Included work

- In `permissions/resolver.py` and native materialization, promote the
  architect outside-write denial to the mandatory confirmation floor while
  retaining secret, installed-core, system, and protected-path guards.
- In `create_worktree.py`, require the automatically inherited source instance
  to be rooted at the Git source root. A nested Git repository does not inherit
  an ancestor Harpia project.
- Handle each configured native harness root independently. A root already
  present in the Git-created destination is preserved without inspection; an
  absent root is copied from the parent through the bounded writer.
- Report only actual created and preserved paths.
- For a valid Harpia source with zero, multiple, or unsupported persisted
  harnesses, fail the automatic inheritance request explicitly before Git
  side effects rather than silently creating a generic worktree or inventing a
  harness.
- Replace the automatic destination `.harpia/project.yml` only after a
  no-follow, nonblocking regular-file snapshot of any existing marker. Reuse
  the bounded filesystem safety boundary or extract a focused helper; reject
  symlinked parents, final symlinks, FIFOs, devices, and disappearing targets
  before reading expected bytes.
- Add focused tests for the permission floor, source-root ownership, all
  supported harnesses, partial Codex roots, generic native-looking sources,
  explicit invalid harness states, and unsafe destination metadata.

## Non-goals

- No System One contract or MCP availability redesign.
- No worktree-removal command.
- No source-harness concurrent TOCTOU hardening beyond the destination-marker
  safety correction; that residual remains outside this corrective scope.
- No repository-wide Ruff or mypy cleanup.
- No planner-specific narrowing of the profile-level permission floor.
- No branch field or new identity schema.
- No remote writes, commits, pushes, or history rewriting.

## Permitted files

- `src/harpia/permissions/resolver.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/create_worktree.py`
- `src/harpia/scaffolding/writer.py` only if a shared no-follow snapshot helper
  is required
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_worktree_preparation.py`
- `tests/test_mcp_worktree.py`
- `tests/test_cli_worktree.py`
- `.harpia/tasks/current.md` body appended at EOF only

## Acceptance criteria

- [ ] Architect plans and supported native disclosures never lower the
      semantic `external_directory` floor below `ask`, including with an
      explicit project outside-write deny; protected paths remain denied.
- [ ] Automatic inheritance requires the resolved Harpia marker to belong to
      the Git source root.
- [ ] OpenCode, Codex, and Claude Code inheritance handles each native root
      independently, preserves present roots without inspection, copies absent
      roots byte-for-byte, and reports truthful created/preserved paths.
- [ ] Multiple, unsupported, or otherwise ambiguous source harness declarations
      fail explicitly before Git side effects in the automatic path.
- [ ] Existing destination project metadata is inspected through a no-follow,
      nonblocking regular-file boundary before expected bytes are read.
- [ ] Generic repositories remain generic even when native-looking harness
      directories are present.
- [ ] Focused corrective tests pass, followed by the architect-owned complete
      suite and `git diff --check`.
- [ ] Repository-wide Ruff/mypy residuals remain explicitly disclosed and are
      not claimed as passed.

## Verification ownership

- Implementer focused command:

  ```text
  uv run pytest -q tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_worktree_preparation.py tests/test_mcp_worktree.py tests/test_cli_worktree.py
  ```

- Architect-owned complete-suite hard gate:

  ```text
  uv run pytest
  ```

- Additional checks:

  ```text
  uv run ruff check src/harpia/permissions/resolver.py src/harpia/agents/materialization.py src/harpia/engine/use_cases/create_worktree.py tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_worktree_preparation.py tests/test_mcp_worktree.py tests/test_cli_worktree.py
  git diff --check
  ```

The known repository-wide Ruff/mypy baseline remains outside this correction.
Any application or test change after a passing complete suite invalidates that
evidence and requires another architect-owned full-suite run.

## Implementer, reviewers, and context

- Implementer: `backend-developer`, subject to launch-time availability.
- Independent reviewers: `reviewer` and `reviewer-2`, with the prior session's
  resolved shared model assignment reusable in this corrective session.
- Corrective review gates: pending new `select_gates` result.
- Final context review: required before promotion.

## Corrective lifecycle

The accepted findings are exactly the signed `accepted_findings` list. The
following observations remain recorded residuals and are not correction
objectives: source-harness check-then-use TOCTOU, repository-wide Ruff/mypy
failures, and the profile-level planner observation.

## Risks

- The automatic invalid-harness failure changes the previous silent generic
  fallback into an explicit refusal.
- Root-granular Codex handling changes receipt details for partial materialized
  harnesses.
- No-follow destination snapshots may reject previously tolerated unsafe Git
  metadata, by design.

## Optional gate selection

The corrective task selector returned:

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

The operator authorized launching all three corrective gates:

- `security-reviewer`
- `filesystem-reviewer`
- `qa-regression-reviewer`

The implementer remains `backend-developer`, which is present in the project
inventory and materialized with the `implementation` profile. The earlier
instance-bound `list_agents` limitation remains recorded.

The previous same-session reviewer-model resolution is reused for this
corrective cycle: both `reviewer` and `reviewer-2` request and attest
`mimo/mimo-v2.6-pro` from the project, with shared semantics and no
cross-family diversity claim.

## Pre-review style correction amendment — 2026-12-21

The corrective complete suite passed with `2041 passed` and two existing
FastMCP deprecation warnings. The declared focused Ruff check then exited 1
with three style findings confined to the new
`tests/test_worktree_preparation.py` additions:

- import ordering;
- unnecessary UTF-8 argument to `str.encode`;
- one line exceeding the configured length.

`git diff --check` passed. Correct only these test-style findings; do not alter
application behavior, accepted corrective scope, or unrelated baseline
findings. The focused perimeter and architect-owned complete suite must be
rerun after this amendment because the prior complete-suite evidence is
invalidated by the test-file change.

## Corrective implementation evidence

The implementer reported changes limited to:

- `src/harpia/permissions/resolver.py`
- `src/harpia/engine/use_cases/create_worktree.py`
- `src/harpia/scaffolding/writer.py`
- `tests/test_agent_permissions.py`
- `tests/test_agent_materialization.py`
- `tests/test_worktree_preparation.py`

The focused corrective command was:

```text
uv run pytest -q tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_worktree_preparation.py tests/test_mcp_worktree.py tests/test_cli_worktree.py
```

It completed with exit code 0: `172 passed in 246.26s`. The implementation
report states that the initial RED run encountered the expected
pre-correction failures and was terminated after the unsafe FIFO path blocked;
the final focused run passed after the bounded reader implementation.

The architect called `implementation_triage` with the exact instance directory
and this factual report. Harpia returned
`Unable to assess implementation report for the supplied directory`; this is
recorded as unavailable triage, not successful triage. The architect will
manually compare the report and final diff before the complete-suite run.

The operator then explicitly paused the cycle immediately after the
implementer applied the three style edits, skipping all validation and review
steps after that edit. No passing evidence was claimed during the pause. The
operator has now authorized continuation; the focused perimeter, declared
checks, and complete suite must be refreshed before review.

After resumption, the exact focused pytest command completed with exit code 0:
`172 passed in 378.59s`. The focused Ruff command passed, and
`git diff --check` passed. The architect called `implementation_triage` again
with the exact instance directory and the style-only factual report; Harpia
again returned `Unable to assess implementation report for the supplied
directory`, recorded as unavailable triage rather than successful triage.

## Final corrective verification before review

After the operator pause and style-only correction, the focused perimeter
completed with exit code 0: `172 passed in 378.59s`. The focused Ruff check and
`git diff --check` also completed with exit code 0.

The architect-owned complete-suite command was rerun:

```text
uv run pytest
```

It completed with exit code 0: `2041 passed, 2 warnings` in 1610.72s. The
warnings are the existing FastMCP deprecations for `Tool.inputSchema` and
`Tool.outputSchema`. Application and test files are now frozen for review.

## Corrective review deviation report

The corrective review resumed the participants actually persisted:
`reviewer`, `reviewer-2`, `security-reviewer`, and `filesystem-reviewer`.
`qa-regression-reviewer` was cancelled during the network interruption and
did not submit a batch. Findings are ordered by severity.

### Medium

#### SOURCE-MARKER-SYMLINK-002 — Source marker can redirect outside the Git root

- **Sources:** `filesystem-reviewer`, `security-reviewer`, `reviewer`,
  `reviewer-2` (grouped: `FS-CORR-001-SOURCE-MARKER-SYMLINK-001`,
  `sec-corr001-source-marker-symlink-001`, `RVW-CORR001-001`,
  `reviewer2-corr-001`).
- **Location:** `create_worktree.py:646-666`;
  `config/project_origin.py:53-125`.
- **Evidence:** Isolated probes reproduced symlinked `.harpia`/`project.yml`
  source markers causing foreign identity derivation, harness copying, and
  coordination registration.
- **Impact:** Source-root ownership is not enforced for marker bytes.
- **Solution:** Resolve automatic source metadata with
  `no_follow_metadata=True` and fail closed on symlinked metadata; add
  source-marker regressions.
- **System One:** participant dispositions were mostly `consistent`; one
  participant marked `human_review_required` with `finding_budget_exceeded`.

#### READER-DOTDOT-ESCAPE-002 — Root reader accepts `..`

- **Sources:** `filesystem-reviewer` (`FS-CORR-001-READER-DOTDOT-001`) and
  `reviewer` (`RVW-CORR001-002`).
- **Location:** `scaffolding/writer.py:285-315`.
- **Evidence:** An isolated probe read an external file through a
  root/`..` path. The current production caller uses a fixed safe marker path.
- **Impact:** The exported root-contained helper can escape its declared root
  for future/caller-controlled inputs.
- **Solution:** Reject `..` components or normalize with a bounded component
  stack before descriptor traversal; add a focused regression.
- **System One:** `consistent`/`no_suspicion_detected`.

### Low

#### INVALID-HARNESS-FALLBACK-002 — Invalid zero-harness metadata can fallback silently

- **Source:** `reviewer-2` (`reviewer2-corr-002`).
- **Location:** `create_worktree.py:649-664`;
  `project_config.py:366-367`.
- **Evidence:** Zero harness with null policy fails explicitly, while zero
  harness with a policy is treated as invalid and falls back to generic
  creation.
- **Impact:** The outcome depends on an unrelated policy field.
- **Solution:** Distinguish invalid source metadata from no Harpia marker and
  fail explicitly at the source root.
- **System One:** `consistent`/`no_suspicion_detected`.

### Informational

- `PERMISSION-COMMENT-002` (`reviewer`): a comment says project denials remain
  denials although the architect floor promotes them to ask. Documentation
  only; no runtime effect.
- `PREPARATION-DISCLOSURE-002` (`reviewer`): automatic results retain
  `preparation: copy` when no harness bytes were copied. Paths are truthful;
  this remains a disclosure residual unless the operator changes the
  paths-only disposition.

The corrective advisory `harpia_review_findings` returned
`human_review_required` with `finding_malformed` for all five consolidated
positions. It wrote nothing and did not correct, reprioritize, or promote.

## Operator disposition after corrective review

The operator explicitly rejected the two findings
`SOURCE-MARKER-SYMLINK-002` and `READER-DOTDOT-ESCAPE-002` as excessive
defensive development for the currently reachable production flows. They are
not corrected, and this rejection must not be represented as evidence that the
underlying observations are impossible or fixed.

The operator approved promotion of this corrective task with those rejected
observations and the remaining Low/Informational review observations disclosed
as residual state. No further corrective implementation is authorized in this
cycle.
