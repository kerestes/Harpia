---
signature_version: 2
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B
kind: standard
status: deprecated
date: '2026-12-19'
module: install, cli, release
objective: Extend harpia update to consume the latest stable GitHub Release while
  preserving the local checkout update path as explicit --dev mode.
scope_summary: Add tag-bound stable release acquisition, checksum verification, safe
  extraction, exact local Harpia project-base validation for --dev, and shared candidate
  promotion, verification, rollback, and cleanup.
keywords:
- checkout
- checksum
- dev-mode
- release
- rollback
- stable-release
- update
- worktree
origin_task: null
replacement_task: HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001
accepted_findings: []
result_summary: Operator requested a corrective cycle for all seven consolidated findings;
  stable update remains broken and no finding was corrected.
verification_summary: Architect suite uv run pytest exited 0 with 1822 passed, 71
  skipped, 2 warnings in 469 seconds; ruff, mypy and git diff --check passed. Independent
  reviews identified seven unresolved deviations; advisory review required human review.
source_path: .harpia/tasks/future/install-init-redesign/006B-stable-update-mode.md
---

# Task: Stable update mode

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: active
- Type: standard
- Authorization: The operator authorized launching the canonical development cycle on 2026-12-19 after approving the stable-default update mode, explicit `--dev` checkout mode, fail-closed release handling, and kernel-backed project-base validation.
- Origin task: none
- Replacement task: none

## Objective

Extend `harpia update` so the default mode updates from the latest eligible
stable GitHub Release, while `harpia update --dev` updates from the exact local
Harpia checkout in the current working directory. Both modes must share the
candidate verification, promotion, backup, rollback, and cleanup lifecycle.

## Context and approved decisions

- This task refines `.harpia/tasks/future/install-init-redesign/006B-stable-update-mode.md`.
- The release contract from card 006 uses stable `vMAJOR.MINOR.PATCH` tags, a
  matching `harpia-framework-vX.Y.Z.tar.gz` artifact, and a `SHA256SUMS` asset.
- Stable mode resolves the latest release by the release service's tag-bound
  response. It does not compare the installed local version with the release
  version and does not hardcode any version.
- The tag, artifact name, checksum metadata, and artifact download must refer to
  the same release identity.
- Invalid, draft, prerelease, malformed, incomplete, or checksum-inconsistent
  latest-release metadata fails closed without fallback to another tag and
  without managed-installation mutation.
- `--dev` uses exactly `Path.cwd()`. It does not search ancestors, use an
  installed-package fallback, or perform release-network lookup.
- Development mode requires the current directory to be the exact root returned
  by `git rev-parse --show-toplevel`, a `pyproject.toml` whose project name is
  `harpia-framework`, and a valid Harpia local project base resolved by the
  kernel through `resolve_local_instance`; the resolved instance directory must
  equal the current directory. This kernel validation is the formal Harpia
  project identity and works for normal repositories and worktrees.
- The central coordination index is not required for development-source
  validation. Source/resource markers remain operational build prerequisites.
- Development mode may use the current working-tree state, including local
  modifications; a clean Git tree is not required.
- The managed installation update remains CLI-only and limited to the managed
  `.venv`. No MCP update tool, update lock, durable journal, or general
  transaction framework is added.

## Scope and non-goals

### Included

- Stable release metadata resolution and strict same-release asset binding.
- Bounded temporary download and extraction with checksum verification before
  candidate creation.
- Safe archive-member validation and canonical source validation without
  requiring `.git` in the extracted stable artifact.
- Exact local checkout, Git-root, package-name, and kernel project-base
  validation for `harpia update --dev`.
- Explicit CLI `--dev` mode and stable default help/output behavior.
- One shared candidate, dependency/import verification, promotion, backup,
  rollback, recovery, and cleanup lifecycle for both source modes.
- Hermetic focused tests using fake release/network boundaries only.

### Excluded

- Changes to `install.sh`, remote bootstrap behavior, release publication, or
  the release artifact/checksum format.
- PyPI publishing or package-index installation.
- Non-Linux support.
- MCP update tools.
- Update locks, durable journals, or a general transaction framework.
- Automatic `harpia dev setup`.
- User-facing documentation beyond command help.
- Arbitrary branches, pull requests, unverified tags, or release fallback
  searches.

## Permitted files

- `src/harpia/install/updater.py`
- `src/harpia/adapters/cli/commands/install_lifecycle.py`
- `tests/test_install_update.py`
- `tests/test_cli.py`
- `tests/test_install_update_stable.py`
- Other focused test files under `tests/` only if required by the approved
  behavior.

Any additional application, packaging, workflow, documentation, or context file
requires prior operator approval.

## Acceptance criteria

- [ ] Bare `harpia update` resolves and uses one latest eligible stable release
  identified by its returned tag, without consulting the current working
  directory or installed version.
- [ ] Stable mode binds the tag, source artifact, and `SHA256SUMS` metadata to
  the same release identity and rejects malformed, draft, prerelease, missing,
  duplicate, unexpected, or non-HTTPS release assets.
- [ ] Stable mode verifies the artifact checksum before creating or promoting a
  managed candidate; checksum failure leaves the active environment unchanged.
- [ ] Stable downloads and extracts only inside a bounded temporary directory,
  rejects unsafe archive members, validates canonical Harpia source markers
  without requiring `.git`, and removes temporary material on success and
  failure.
- [ ] `harpia update --dev` uses exactly the current directory, performs no
  release-network lookup, and rejects execution outside the exact Git root.
- [ ] Development mode requires `git rev-parse --show-toplevel` to equal the
  current directory, `project.name == "harpia-framework"`, and
  `resolve_local_instance(Path.cwd())` to resolve a project base equal to that
  directory.
- [ ] A development checkout with local modifications is used as-is; no clean
  tree requirement is introduced.
- [ ] Stable and development modes use the same candidate verification,
  promotion, backup, rollback, recovery, and cleanup implementation.
- [ ] The active managed environment and unrelated managed files remain
  unchanged when source validation, release resolution, checksum, extraction,
  candidate verification, or final verification fails.
- [ ] CLI help and focused tests explicitly cover stable-default and `--dev`
  mode behavior, including mode isolation.
- [ ] Focused tests and the complete declared verification suite pass.

## Verification

### Implementer task-perimeter tests

- `uv run pytest tests/test_install_update.py tests/test_cli.py tests/test_install_update_stable.py`
  — cover stable resolution, strict metadata binding, checksum fail-closed
  behavior, safe extraction, temporary cleanup, exact `--dev` root validation,
  no-network development mode, CLI behavior, and shared recovery paths.
- Stable-source tests must use a local fake release boundary and must not call
  GitHub or another live network service.

### Architect full-suite gate

- `uv run pytest` — run exactly once after the implementer perimeter passes and
  before reviewers or gates are launched. Record command, exit code, duration,
  warnings, skips, and limitations.

### Other checks

- `uv run ruff check .`
- `uv run mypy`
- `git diff --check`
- Focused CLI help and mode-isolation tests.
- Isolated stable-artifact extraction test without a `.git` directory.

### Post-suite boundary

- After the architect records a passing full suite, reviewers and gates do not
  rerun repository test suites unless explicitly authorized in this task.
- Reviewers and gates may run supplemental custom tests only in isolated
  `/tmp/opencode/HARPIA-INSTALL-STABLE-UPDATE-006B/` workspaces.
- Any later application or test change invalidates the suite evidence and
  requires a new architect-owned full-suite run before promotion.

## Optional gate selection

- Candidates currently registered for this task: `security-reviewer`,
  `qa-regression-reviewer`, and `cli-reviewer`.
- Harpia MCP `select_gates` result: `selected`.
- Selector answers: `security-reviewer: yes`, `qa-regression-reviewer: yes`,
  `cli-reviewer: yes`.
- Suggested gates: `security-reviewer`, `qa-regression-reviewer`,
  `cli-reviewer`.
- Operator confirmation required: no at selector level; canonical cycle launch
  confirmation is required because more than two gates were suggested.
- Operator choice: launch all three gates, authorized on 2026-12-19.
- Operator-selected optional gates: `security-reviewer`, `qa-regression-reviewer`,
  `cli-reviewer`.
- The mandatory independent reviewer pair and final context-reviewer remain
  outside optional gate selection.

## Agents, reviewers, and context

- Implementer: `backend-developer` (the future card names `python-implementer`,
  which is not an available registered role in this project/harness; the
  configured backend implementer is the available Python-capable alternative).
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports isolated.
- Reviewer model resolution immediately before launch:
  - harness: `OpenCode`
  - semantics: `distinct`
  - `reviewer`: requested `openai/gpt-5.6-luna`, source `installation`,
    materialized status `matched`, attestation unavailable from launch metadata
  - `reviewer-2`: requested `mimo/mimo-v2.6-pro`, source `installation`,
    materialized status `matched`, attestation unavailable from launch metadata
  - no cross-family claim is made from launch parameters alone.
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. Implement in the current task instance. Do not edit the
future card, card-006 worktree, or unrelated worktrees. The application and
test files freeze after the architect-owned full-suite pass.

## Risks and open decisions

- GitHub release availability, rate limiting, or transport failure must fail
  closed before any managed candidate mutation.
- The checksum shares the release origin and therefore detects corruption or
  inconsistency but is not independent origin authentication.
- Recovery remains bounded local compensation and is not concurrency
  transaction protection.
- The coordination index is deliberately not part of `--dev` source identity;
  local kernel resolution is authoritative.

## Completion evidence

- `sign_task` created the task header with outcome `created` for instance
  `inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d`.
- Implementer `backend-developer` reported focused perimeter evidence:
  `uv run pytest tests/test_install_update.py tests/test_cli.py
  tests/test_install_update_stable.py` — 58 passed, 1 skipped.
- Architect full-suite hard gate:
  `uv run pytest` — exit code 0; 1822 passed, 71 skipped, 2 warnings
  (`FastMCPDeprecationWarning` for deprecated `Tool.inputSchema` and
  `Tool.outputSchema` access); duration 469 seconds.
- `uv run ruff check .` — exit code 0, passed.
- `uv run mypy` — exit code 0, no issues in 131 source files.
- `git diff --check` — exit code 0, passed.
- The full-suite evidence is now frozen; reviewers and gates must not modify
  application or test files.
- Final context-reviewer handoff completed before corrective archival. The
  architect independently reviewed the diff to `.harpia/context/current_state.md`,
  `.harpia/context/decisions.md`, and `.harpia/context/modules.md`, confirmed
  it describes the broken stable path and accepted corrective disposition
  without claiming a correction or promotion, and ran
  `git diff --check -- .harpia/context` (exit 0).

## Finding analysis

- Finding-analysis status: human_review_required
- Finding-analysis results: Advisory `harpia_review_findings` returned
  `human_review_required` for all seven consolidated findings with diagnostic
  `finding_malformed`; no automatic correction or promotion occurred.
- Finding-analysis limitations: The advisory payload was accepted but could not
  analyze the consolidated records. System One metadata is advisory only and
  does not change severity or disposition. No live GitHub release or
  clean-machine update was exercised.
- Automatic correction: false
- Automatic promotion: false

## Deviation report and operator disposition

The following confirmed deviations are ordered by severity. Duplicate
participant observations are consolidated while retaining their source IDs and
attribution. On 2026-12-19 the operator requested a corrective cycle addressing
all seven consolidated deviations and approved size limits of 3,567,815 bytes
for the compressed artifact and 13,546,703 bytes for total extracted regular
file content, based on 2.5 times the measured GitHub V0.1.1-jev source archive.
The replacement task is `HARPIA-INSTALL-STABLE-UPDATE-006B-CORR-001`. No
finding has been corrected in this task.

### Critical — DEV-006B-001

- Participants/sources: `reviewer-2` (`R2-001`), `reviewer`
  (`STABLE-UPDATE-006B-001`), `qa-regression-reviewer`
  (`QA-006B-STABLE-NOGIT-001`), and `cli-reviewer`
  (`CLI-UPDATE-STABLE-NOGIT-001`).
- Files/lines: `src/harpia/install/updater.py:365-369`,
  `src/harpia/install/updater.py:513-550`.
- Violated criterion: Stable source validation must allow a release artifact
  without `.git`, and bare `harpia update` must consume the stable release.
- Evidence: `update_stable` validates the extracted source with
  `require_git=False`, then `_update_source` revalidates it with the default
  `require_git=True`. The release workflow uses `git archive`, which does not
  include `.git`; isolated probes reproduced rejection before candidate
  creation.
- Cause: The source-mode validation policy is discarded at the shared lifecycle
  boundary.
- Impact: Every ordinary stable release fails before candidate creation; the
  default update feature is unusable.
- Potential solution: Preserve explicit source mode through `_update_source` or
  trust the already-validated stable source, while retaining Git validation for
  `--dev`; add an end-to-end gitless stable update test.
- Disposition: Confirmed deviation; operator decision pending.
- System One advisory: participant raw statuses were mixed
  (`human_review_required` and `no_suspicion_detected`); this does not alter
  the Critical severity.

### High — DEV-006B-002

- Participants/sources: `reviewer` (`STABLE-UPDATE-006B-002`),
  `reviewer-2` (`R2-005`), `qa-regression-reviewer`
  (`QA-006B-PY311-TARFILTER-002`), and `cli-reviewer`
  (`CLI-UPDATE-STABLE-PY311-002`).
- Files/lines: `src/harpia/install/updater.py:523-545`,
  `pyproject.toml:10`, `install.sh:17-25`.
- Violated criterion: Stable extraction must work within the declared Python
  `>=3.11,<3.16` support range and return bounded failures.
- Evidence: `extractall(filter="data")` is unavailable on early Python 3.11
  patch releases included by the declared floor; the current exception handler
  does not catch the resulting `TypeError`.
- Cause: The implementation uses a newer `tarfile` API than the declared
  compatibility floor.
- Impact: A valid stable update cannot extract on affected supported runtimes
  and may expose an uncaught traceback.
- Potential solution: Implement safe extraction compatible with Python 3.11
  while retaining explicit member checks, or obtain separate operator approval
  to raise the support floor; add compatibility coverage.
- Disposition: Confirmed deviation; operator decision pending.
- System One advisory: raw statuses were `consistent`/`no_suspicion_detected`;
  this does not alter the High severity.

### Medium — DEV-006B-003

- Participant/source: `security-reviewer` (`SEC-006B-001`).
- Files/lines: `src/harpia/install/updater.py:42-59`,
  `src/harpia/install/updater.py:81-107`.
- Violated criterion: Stable release assets must remain bound to the same
  trusted GitHub release identity.
- Evidence: Any HTTPS host whose URL contains
  `/releases/download/<tag>/` and the expected basename is accepted; redirects
  and the `HARPIA_RELEASE_API_URL` override are not origin-constrained. An
  isolated synthetic attacker-host response was accepted.
- Cause: URL validation checks syntax and path fragments, not the expected
  GitHub host/repository and final redirect origin.
- Impact: A self-consistent artifact/checksum pair from another HTTPS origin can
  reach managed installation.
- Potential solution: Structurally validate the fixed GitHub API and release
  origins, move test seams to dependency injection, and validate redirects or
  disable them.
- Disposition: Confirmed deviation; operator decision pending.
- System One advisory: `consistent` / `no_suspicion_detected`.

### Medium — DEV-006B-004

- Participants/sources: `reviewer-2` (`R2-004`), `qa-regression-reviewer`
  (`QA-006B-CHECKSUM-UTF8-003`), and `cli-reviewer`
  (`CLI-UPDATE-MALFORMED-CHECKSUM-DIAGNOSTIC-003`).
- Files/lines: `src/harpia/install/updater.py:57-108`,
  `src/harpia/install/updater.py:588-616`.
- Violated criterion: Malformed checksum metadata must fail closed through the
  bounded CLI error contract.
- Evidence: Invalid UTF-8 in `SHA256SUMS` raises `UnicodeDecodeError` outside
  the handled exceptions and can produce an uncaught traceback.
- Cause: Checksum decoding is outside the `UpdateError` conversion boundary.
- Impact: Managed state remains unchanged, but automation receives an
  uncontrolled exception instead of exit 1 and a bounded diagnostic.
- Potential solution: Convert `UnicodeDecodeError` to a sanitized
  `UpdateError` and add a public `main()` regression test.
- Disposition: Confirmed deviation; operator decision pending.
- System One advisory: `consistent` / `no_suspicion_detected`.

### Medium — DEV-006B-005

- Participants/sources: `reviewer-2` (`R2-002`) and `qa-regression-reviewer`
  (`QA-006B-STABLE-ORACLE-004`).
- Files/lines: `tests/test_install_update_stable.py:34-116`,
  `tests/test_cli.py:513-546`.
- Violated criterion: Focused tests must exercise stable-default and `--dev`
  mode behavior, including extraction, cleanup, and shared lifecycle paths.
- Evidence: The tests cover helpers in isolation but never call
  `Updater.update_stable`, extract a real archive, or invoke the CLI `--dev`
  branch. The current suite passed despite the Critical stable-path defect.
- Cause: Test doubles and private helper tests stop before the public mode
  boundary.
- Impact: The green suite provides no evidence that stable update works
  end-to-end or that CLI mode isolation is enforced.
- Potential solution: Add hermetic public-boundary tests for bare stable mode,
  `--dev`, real gitless extraction, temporary cleanup, checksum failure, and
  shared rollback.
- Disposition: Confirmed deviation; operator decision pending.
- System One advisory: raw statuses included `human_review_required`; this
  advisory metadata does not change the Medium severity.

### Medium — DEV-006B-006

- Participant/source: `reviewer-2` (`R2-003`).
- Files/lines: `src/harpia/install/updater.py:604-613`,
  `tests/test_cli.py:528-546`.
- Violated criterion: Bare update must always resolve stable mode and never
  silently consult the current working directory.
- Evidence: `main` uses `getattr(updater, "update_stable", None)` and falls back
  to `updater.update(repository_root=Path.cwd(), ...)` when the method is
  absent. The CLI failure test relies on that fallback.
- Cause: A compatibility fallback silently changes the source mode when the
  stable capability is missing.
- Impact: A malformed updater implementation or test double can make bare
  update use the development checkout path instead of failing closed.
- Potential solution: Call `update_stable` directly or raise a clear
  unavailable-mode error; update the test double to implement `update_stable`.
- Disposition: Confirmed deviation; operator decision pending.
- System One advisory: `human_review_required`; this does not alter the Medium
  severity.

### Low — DEV-006B-007

- Participant/source: `reviewer-2` (`R2-006`).
- Files/lines: `src/harpia/install/updater.py:617-624`,
  `src/harpia/adapters/cli/commands/install_lifecycle.py:10-24`.
- Violated criterion: Stable-default CLI help and success output must describe
  the selected mode accurately.
- Evidence: Bare stable success always prints
  `Next step: run harpia dev setup in this checkout.` even though stable mode
  may run outside a checkout.
- Cause: The former checkout-only success message remained unconditional.
- Impact: Stable users receive misleading development instructions.
- Potential solution: Keep the hint only for `--dev` and provide stable-specific
  output or no additional hint for stable mode.
- Disposition: Confirmed deviation; operator decision pending.
- System One advisory: `human_review_required`; this does not alter the Low
  severity.
