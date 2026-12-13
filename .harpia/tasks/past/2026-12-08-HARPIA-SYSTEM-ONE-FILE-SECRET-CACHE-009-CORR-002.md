---
signature_version: 2
task_id: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-002
kind: corrective
status: promoted
date: '2026-12-08'
module: system-one-credentials-and-mcp-runtime
objective: Prevent durable Jev secret storage from colliding with the disposable managed
  installation root.
scope_summary: Fail closed when resolved XDG secret and managed paths collide or overlap,
  with focused path and lifecycle regression tests.
keywords:
- corrective-cycle
- jev
- lifecycle
- secret-path
- xdg
origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001.md
replacement_task: null
accepted_findings:
- harpia-corr-secret-path-collision-001
result_summary: Corrected the High XDG secret-path collision by rejecting equal or
  overlapping durable-secret and managed-root domains before secret creation or uninstall
  removal. The remaining Low test-evidence gap was accepted as residual risk.
verification_summary: 773 full-suite tests passed with exit code 0 in 102.73 seconds;
  focused perimeter, Ruff, mypy, and diff checks passed; reviewers and selected gates
  found no functional or security defect; live select_gates confirmation returned
  qa-engineer=yes, security-reviewer=yes, mcp-specialist=no; final context handoff
  made no changes under the operator override; advisory finding analysis was unavailable.
source_path: .harpia/tasks/current.md
---

# Task: Correct XDG durable-secret path collision

## Lifecycle events

```yaml
events:
  - type: corrective-cycle
    root_task_id: HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009
    origin_task: .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001.md
    accepted_findings:
      - HARPIA-CORR-SECRET-PATH-COLLISION-001
  - type: previous-task-deprecated-and-archived
    date: '2026-12-08'
    summary: >-
      The previous corrective task was marked deprecated and preserved at
      .harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001.md.
  - type: task-signature-created
    date: '2026-12-08'
    summary: >-
      The signed corrective task header was produced by Harpia sign_task before
      the first write of this task file.
  - type: operator-corrective-cycle-authorized
    date: '2026-12-08'
    summary: >-
      The operator authorized correcting only the High XDG secret-path collision
      finding. Previously rejected findings and accepted residuals remain
      outside this task.
  - type: gate-selection
    date: '2026-12-08'
    summary: >-
      Harpia select_gates returned definite answers: qa-engineer and
      security-reviewer selected; mcp-specialist not selected. No operator
      confirmation was required.
  - type: architect-full-suite
    date: '2026-12-09'
    summary: >-
      The architect-owned complete suite ran exactly once after focused
      evidence: `.venv/bin/python -m pytest` passed with exit code 0,
      773 tests passed in 102.73 seconds, with no warnings reported. No live
      provider or real credential was used by the implementer or suite.
  - type: independent-review-complete
    date: '2026-12-09'
    summary: >-
      Reviewer, reviewer-2, qa-engineer, and security-reviewer completed
      isolated read-only reports. No functional, QA, or security finding was
      confirmed; reviewer reported one Low test-evidence gap.
  - type: advisory-finding-analysis-unavailable
    date: '2026-12-09'
    summary: >-
      The Harpia MCP tool namespace was unavailable when the mandatory
      harpia_review_findings call was required. No advisory result is claimed;
      the limitation is recorded for operator disposition.
  - type: operator-mcp-confirmation
    date: '2026-12-09'
    summary: >-
      After the project registry was restored, the operator-authorized live MCP
      confirmation via select_gates returned definite answers:
      qa-engineer=yes, security-reviewer=yes, mcp-specialist=no. No unclear
      answer required confirmation.
  - type: operator-disposition
    date: '2026-12-09'
    summary: >-
      The operator conditionally approved promotion if the live MCP
      confirmation passed. The remaining Low test-evidence gap was accepted as
      residual risk; no application or test correction was requested.
  - type: context-review
    date: '2026-12-09'
    summary: >-
      The context-reviewer inspected the final repository, task, decisions,
      evidence, and operator override. No .harpia/context/** update was
      warranted, and no context files changed.
  - type: promotion
    date: '2026-12-09'
    summary: >-
      The task was promoted after the passing architect suite, isolated reviews,
      selected gates, operator disposition with accepted Low residual, live MCP
      confirmation, unavailable advisory limitation, and final context handoff.
```

## Status and authorization

- Status: promoted.
- Type: corrective.
- Authorization: The operator authorized this correction-only cycle on 2026-12-08.
- Origin task: `.harpia/tasks/past/2026-12-08-HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-001.md`.
- Replacement task: none yet.
- Accepted finding: `HARPIA-CORR-SECRET-PATH-COLLISION-001`.
- Excluded reviewed observations:
  - `HARPIA-CORR-SECRET-ANCESTOR-TOCTOU-001` remains an accepted
    out-of-scope threat-model residual.
  - `HARPIA-CORR-SECRET-HEALTH-GATE-002` was rejected as a criterion mismatch.
  - `HARPIA-CORR-CONTEXT-STALE-003` was rejected under the operator override.
  - `HARPIA-CORR-INHERITED-ORIGIN-FILES-004` remains attribution only.
  - `HARPIA-SECRET-PUBLISH-004` and `HARPIA-SECRET-REPLACE-006` remain accepted
    Low residuals.

## Objective

Ensure that the durable Jev secret directory can never resolve to, or be
contained by, the disposable managed installation root under supported or
explicitly configured XDG paths. The implementation must fail closed before
creating the secret directory or credential file when the two storage domains
collide.

## Approved corrective design

- Compare the resolved/normalized durable secret directory and managed
  installation root before secret-directory creation or credential publication.
- Reject exact equality and either containment direction that would allow
  uninstall or staging cleanup to remove durable secrets.
- Preserve the normal distinct default paths:
  `user_data_path("harpia") / "secrets"` for credentials and
  `user_config_path("harpia")` for the managed root.
- Return the existing sanitized `SecretStoreError` boundary without exposing
  environment values or credential contents.
- Do not alter the accepted single-user threat-model disposition for TOCTOU.

## Scope and non-goals

### Included

- Add collision/containment validation at the owned path boundary.
- Ensure collision detection occurs before creating the durable secret
  directory or writing the credential.
- Add regression tests for equal XDG roots, nested/contained roots, and the
  normal distinct-path case.
- Preserve uninstall behavior when paths are distinct.
- Update only the task completion evidence and any directly affected path
  documentation.

### Excluded

- Any change to secret-file format, permissions, ownership, or TOCTOU handling.
- Any health check for OpenCode, Codex, or Claude Code before Jev secret commit.
- Any context-document update; the operator override from the predecessor task
  remains in force and must be recorded, not silently treated as a passed
  context review.
- Any change to MCP cache behavior, provider contracts, keyring handling,
  environment fallback, secret CLI, migration, or accepted residuals.
- Any change to `pyproject.toml` or `uv.lock`; those remain inherited origin
  changes and are outside this correction.

## Permitted files

- `src/harpia/config/paths.py`
- `src/harpia/secret_store.py`
- `tests/test_install_paths.py`
- `tests/test_secret_store.py`
- `tests/test_uninstaller.py`
- `README.md` only if a directly affected path statement requires correction
- `.harpia/tasks/current.md`

No other application or test files are authorized without stopping and
reporting a scope conflict.

## Acceptance criteria

- [ ] Default distinct XDG paths continue to resolve to separate managed and
      durable-secret domains.
- [ ] Equal `XDG_CONFIG_HOME` and `XDG_DATA_HOME` roots fail closed before the
      durable secret directory or credential file is created.
- [ ] Durable secret paths contained by the managed root, or containing the
      managed root, fail closed before secret creation.
- [ ] The failure does not expose XDG path values or credential contents through
      logs, exceptions, or MCP responses.
- [ ] Distinct-path uninstall preserves the durable secret directory.
- [ ] The previously rejected TOCTOU, health-gate, stale-context, and inherited
      origin observations are not reopened or represented as corrected.
- [ ] Focused tests, complete suite, static checks, and diff checks pass.

## Verification

### Implementer task-perimeter tests

```text
.venv/bin/python -m pytest tests/test_install_paths.py tests/test_secret_store.py tests/test_uninstaller.py
```

The implementer must not run the complete repository suite.

### Architect full-suite gate

```text
.venv/bin/python -m pytest
```

The architect runs this exact suite once after focused evidence passes and
before review launch. Exit code, count, warnings, duration, and limitations are
recorded.

### Other checks

```text
.venv/bin/python -m ruff check src/harpia/config/paths.py src/harpia/secret_store.py tests/test_install_paths.py tests/test_secret_store.py tests/test_uninstaller.py
.venv/bin/python -m mypy
git diff --check
```

### Post-suite boundary

- After a passing architect full suite, application and test files are frozen.
- Reviewers and gates do not rerun repository suites by default.
- Supplemental tests may run only in isolated
  `/tmp/opencode/HARPIA-SYSTEM-ONE-FILE-SECRET-CACHE-009-CORR-002/`.
- Any authorized application/test change after the suite requires a new
  architect-owned full-suite run before review or promotion.

## Optional gate selection

The selector may receive only these currently registered/project-configured
optional gates:

- `qa-engineer`
- `security-reviewer`
- `mcp-specialist`

The independent reviewer pair and final context reviewer remain separate.

## Finding analysis

- Finding-analysis status: unavailable.
- Finding-analysis results: no advisory result was produced because the Harpia
  MCP tool namespace was unavailable at the required call point.
- Finding-analysis limitations: no advisory status, diagnostic, alert, or
  decider assessment may be treated as evidence. The architect continues only
  to operator disposition.
- Automatic correction: false.
- Automatic promotion: false.

## Agents, reviewers, and context

- Implementer: `backend-developer`.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`,
  `security-reviewer`, and `mcp-specialist`.
- Gate selector answers: `qa-engineer: yes`, `security-reviewer: yes`,
  `mcp-specialist: no`.
- Selected optional gates: `qa-engineer`, `security-reviewer`.
- Operator confirmation for unclear results: not required.
- Context reviewer: required after implementation and review, with the
  predecessor's explicit context-scope override recorded.
- The project is configured for OpenCode. Model-family diversity is not claimed
  unless independently exposed by the harness.
- Every delegated agent must read `AGENTS.md`, `.harpia/context/index.md`, and
  this active task before acting.

## Worktree plan

Not parallelized. Path ownership and secret-store behavior are one bounded
component.

## Risks and open decisions

- Collision configuration is rejected rather than silently selecting a new
  secret location.
- The accepted TOCTOU residual remains outside this correction.
- No unresolved operator decision remains for this correction-only scope.

## Completion evidence

### Implementer perimeter evidence

- TDD red phase: collision-focused tests failed with exit code 1 as expected.
- Declared perimeter tests: 52 passed with exit code 0.
- Ruff: exit code 0.
- mypy: exit code 0.
- `git diff --check`: exit code 0.
- No complete suite, real secret, or live provider was used by the implementer.

### Architect hard gate

- Exact command: `.venv/bin/python -m pytest`
- Exit code: 0.
- Result: 773 tests passed.
- Duration: 102.73 seconds.
- Warnings: none reported in the captured pytest output.
- Limitations: no live Jev service, real credential, WSL interactive flow, or
  native harness interoperability was exercised.

Application and test files are now frozen for review. Any authorized
application/test change invalidates this suite evidence and requires a new
architect-owned full-suite run.

## Deviation report and operator disposition

### Low

#### HARPIA-CORR-SECRET-PATH-COLLISION-REV-001

- Source: `reviewer`.
- File and line: `tests/test_uninstaller.py:52-69`;
  `src/harpia/install/uninstaller.py:16-20`.
- Violated criterion: The distinct-path uninstall regression test must exercise
  the configured durable-secret path and demonstrate its preservation.
- Evidence: The test patches `secret_store.secret_directory_path`, but
  `uninstaller.py` imported its own alias. The focused test can therefore pass
  without exercising the configured path. An isolated supplemental test with
  both aliases patched passed.
- Cause: Incorrect monkeypatch target in the focused test.
- Impact: A regression in uninstaller handling of the configured durable-secret
  path could evade the repository test.
- Potential solution: Patch `harpia.install.uninstaller.secret_directory_path`
  directly or patch the shared path owner before module import.
- Disposition: Confirmed Low test-evidence gap; operator decision required.

### Final disposition

- The High XDG secret-path collision was corrected and verified.
- `HARPIA-CORR-SECRET-PATH-COLLISION-REV-001` was accepted as a Low
  test-evidence residual.
- The mandatory advisory finding analysis was unavailable and is recorded as a
  limitation, not as successful evidence.
- The final context handoff produced no context diff under the explicit
  operator override.
- No application or test files changed after the architect full-suite gate.

### Review non-findings

- `reviewer-2`: no finding.
- `qa-engineer`: no applicable QA finding.
- `security-reviewer`: no confirmed in-scope security finding.
- Excluded predecessor findings and accepted residuals were not reopened.

### Advisory limitation

The mandatory `harpia_review_findings` operation was unavailable because the
Harpia MCP namespace was not present in the active tool catalog at the required
step. This task records no advisory success, no per-finding advisory status,
and no automatic correction or promotion.

### Overall disposition

The High path-collision correction was confirmed by all applicable reviews and
gates. The only remaining observation is the Low test-evidence gap above. The
task remains active pending operator disposition and cannot be promoted until
the advisory limitation and the Low disposition are recorded.

### Operator disposition

The operator approved promotion conditional on a successful live MCP
`select_gates` confirmation. The confirmation passed with:

- `qa-engineer: yes`
- `security-reviewer: yes`
- `mcp-specialist: no`

The operator accepted `HARPIA-CORR-SECRET-PATH-COLLISION-REV-001` as a Low
test-evidence residual without requesting a correction. The unavailable
`harpia_review_findings` advisory result remains recorded as a process
limitation, not as successful advisory evidence. Final context review remains
required before promotion.
