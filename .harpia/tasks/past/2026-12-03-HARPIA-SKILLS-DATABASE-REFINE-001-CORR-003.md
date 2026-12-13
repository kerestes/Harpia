---
signature_version: 2
task_id: HARPIA-SKILLS-DATABASE-REFINE-001-CORR-003
kind: corrective
status: promoted
date: '2026-12-03'
module: portable-skills
objective: Correct the accepted review findings by removing prose-fragment assertions
  from agent tests and cleaning only empty directories left by deleted skill resources.
scope_summary: Correct HARPIA-SKILLS-REVIEW-MED-001 and HARPIA-SKILLS-REVIEW-LOW-001
  only.
keywords:
- cleanup
- corrective
- skill-library
- test-contract
origin_task: HARPIA-SKILLS-DATABASE-REFINE-001-CORR-002
replacement_task: null
accepted_findings:
- harpia-skills-review-low-001
- harpia-skills-review-med-001
result_summary: Corrected F01 and F02; promoted with CORR-003-HIGH-001 and CORR-003-MEDIUM-001
  accepted as unresolved residuals.
verification_summary: Focused 15 tests, Ruff, full 320-test suite, directory checks,
  structural validation, git diff --check, independent reviews, QA, and final context
  handoff completed.
source_path: .harpia/tasks/current.md
---
# Task: Remove prose assertions and empty skill directories

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-SKILLS-DATABASE-REFINE-001-CORR-003
kind: corrective
status: promoted
date: 2026-12-03
module: portable-skills
objective: Correct the accepted review findings by removing prose-fragment assertions from agent tests and cleaning only empty directories left by deleted skill resources.
scope_summary: Correct HARPIA-SKILLS-REVIEW-MED-001 and HARPIA-SKILLS-REVIEW-LOW-001 only.
keywords:
  - corrective
  - skill-library
  - test-contract
  - cleanup
origin_task: HARPIA-SKILLS-DATABASE-REFINE-001-CORR-002
replacement_task: null
accepted_findings:
  - HARPIA-SKILLS-REVIEW-MED-001
  - HARPIA-SKILLS-REVIEW-LOW-001
result_summary: Corrected F01 and F02; promoted with CORR-003-HIGH-001 and CORR-003-MEDIUM-001 accepted as unresolved residuals.
verification_summary: Focused 15 tests, Ruff, full 320-test suite, directory checks, structural validation, git diff --check, independent reviews, QA, and final context handoff completed.
source_path: .harpia/tasks/current.md
```

The operator states that `sign_task` is unavailable and explicitly requested a
manually prepared task header. This header was authored manually by the
architect and is not represented as tool-generated.

## Lifecycle events

```yaml
events:
  - type: operator_override
    date: 2026-12-03
    scope: Architect directly prepares this corrective task and its header. A python-implementer performs only the whitelisted test and empty-directory cleanup changes.
    skipped:
      - application behavior changes
      - catalog-curator gate
      - context-reviewer before operator review
    disposition: Independent reviewer pair and QA gate are selected after implementation; stop for operator disposition and do not promote automatically.
  - type: operator_override
    date: 2026-12-03
    scope: Authorize the available python-implementer subagent despite its absence from libraries/agents/registry.yml, only for this task's two test files and empty-directory cleanup whitelist.
    skipped:
      - registered Harpia implementation-role availability for this delegation
    disposition: Explicit override; no other authority is granted.
  - type: operator_disposition
    date: 2026-12-04
    decision: approved_with_accepted_residual_findings
    accepted_residual_findings:
      - CORR-003-HIGH-001
      - CORR-003-MEDIUM-001
    scope: Authorize final context-reviewer handoff and promotion after the architect inspects the context diff.
    disposition: Findings are accepted residuals, not corrected findings; final context review completed and promotion approved.
```

## Status and authorization

- Status: promoted with accepted residual findings after final context-reviewer handoff and architect inspection.
- Type: corrective.
- Authorization: The operator explicitly authorized a corrective cycle for
  `HARPIA-SKILLS-REVIEW-MED-001` and `HARPIA-SKILLS-REVIEW-LOW-001` on
  2026-12-03, requested manual task signing because `sign_task` is unavailable,
  selected `qa-engineer` as an optional gate, and explicitly authorized
  `python-implementer` despite its absence from the canonical Harpia agent
  registry for this bounded scope.
- Origin task: `.harpia/tasks/past/2026-12-03-HARPIA-SKILLS-DATABASE-REFINE-001-CORR-002.md`
- Replacement task: none.

## Objective

Remove test fragility caused by assertions on exact prose fragments while
preserving meaningful agent-registry and permission-contract checks. Remove
only empty directories left by skill deletions; never recursively delete
non-empty directories.

## Approved decisions

- Accepted finding `HARPIA-SKILLS-REVIEW-MED-001`: replace exact-prose checks
  in the selected agent tests with structural/observable checks, or remove
  them where no behavioral assertion exists.
- Accepted finding `HARPIA-SKILLS-REVIEW-LOW-001`: remove the nine empty
  resource directories left by the two authorized skill-deletion tasks.
- Findings `HARPIA-SKILLS-REVIEW-LOW-002` and
  `HARPIA-SKILLS-REVIEW-INFO-001` are not part of this correction.
- Do not modify skill prose, registries, role bindings, permissions, package
  data, or application code.
- If any target directory is non-empty, stop and report it; do not use
  recursive deletion.

## Scope and non-goals

### Included

- Remove or replace prose-fragment assertions in:
  `tests/test_agent_skill_bindings.py` and
  `tests/test_agent_registry.py`.
- Remove these empty directories only if empty:
  `libraries/skills/{catalog-authoring,harness-adapters,cross-family-review,mcp-gate,security-gate,design-gate,database-gate,data-modeling,database-specialist}/`.
- Update this task with exact implementation and review evidence.

### Excluded

- Rewriting any skill or agent content.
- Changing skill selection, classifications, catalog support, or package
  registry.
- Correcting the optional content-duplication test observation F03.
- Changing task whitelist history for inherited files (F04).
- Context updates or promotion before operator disposition.

## Permitted files

- `.harpia/tasks/current.md`
- `.harpia/tasks/past/2026-12-03-HARPIA-SKILLS-DATABASE-REFINE-001-CORR-002.md`
- `tests/test_agent_skill_bindings.py`
- `tests/test_agent_registry.py`
- The nine listed empty directories, only through non-recursive `rmdir`.

## Acceptance criteria

- [x] Tests no longer depend on exact prose fragments for context-review,
  context-maintenance, or read-only gate instructions.
- [x] Registry, permission-profile, loader, and binding behavior remains
  asserted without weakening the read-only agent contract.
- [x] All nine directories are absent; if any contains files, the task stops
  without deleting its contents.
- [ ] No tests or assertions unrelated to accepted findings F01/F02 are
  removed or weakened.
- [x] Findings F03 and F04 are not silently included in this correction.
- [x] Focused tests, Ruff, full suite, filesystem checks, and
  `git diff --check` evidence are recorded.

## Verification

- `.venv/bin/pytest tests/test_agent_skill_bindings.py tests/test_agent_registry.py -q`
- `.venv/bin/ruff check tests/test_agent_skill_bindings.py tests/test_agent_registry.py`
- `.venv/bin/pytest -q`
- Check all nine directory paths are absent; before cleanup, confirm each is
  empty and use `rmdir` only.
- `git diff --check`

## Agents, reviewers, and context

- Implementer: `python-implementer`, explicitly authorized by operator override
  for the listed tests and empty directories only. The role is not registered
  in Harpia's canonical agent registry.
- Independent reviewers: `reviewer` and `reviewer-2`, launched independently
  after fresh implementation verification.
- Optional gate selected by operator: `qa-engineer`.
- `catalog-curator`: not selected; this task changes no catalog manifest or
  template.
- Context reviewer: completed after operator approval and before promotion.
- Model-family diversity: report only if model identities are known.

## Worktree plan

Not parallelized. Tests share the same agent-registry contracts.

## Risks and open decisions

- Replacing prose assertions with metadata checks must not leave the
  read-only role/permission contract untested.
- Empty directories are not Git-tracked, so their removal will be evidenced
  by filesystem checks rather than a Git deletion diff.

## Completion evidence

- Implementer changed `tests/test_agent_skill_bindings.py` and
  `tests/test_agent_registry.py`; removed the nine listed directories with
  non-recursive `rmdir` after confirming they were empty.
- Architect independently ran `.venv/bin/pytest tests/test_agent_skill_bindings.py tests/test_agent_registry.py -q`: exit 0; 15 passed.
- Architect independently ran `.venv/bin/ruff check tests/test_agent_skill_bindings.py tests/test_agent_registry.py`: exit 0; all checks passed.
- Architect independently ran `.venv/bin/pytest -q`: exit 0; 320 passed.
- Architect checked all nine target directory paths are absent: exit 0.
- Architect ran `git diff --check`: exit 0.
- The implementer reported an initial plain `python` invocation failed with
  exit 127 because `python` is unavailable; its equivalent
  `.venv/bin/python` check succeeded.
- The current diff removes additional prose-assertion tests from
  `test_agent_registry.py`; reviewers must determine whether those removals
  exceed accepted findings F01/F02. No automatic correction was made.
- Independent review and QA reports are recorded below.

## Deviation report and operator disposition

Implementation verification, the selected review cycle, and final context
handoff are complete. The operator approved promotion with accepted residuals.

## Review cycle results and deviation report

- `reviewer` initial review completed independently.
- `reviewer-2` initial review completed independently without receiving
  reviewer-1's report.
- `qa-engineer` completed the selected read-only QA gate.
- Reviewer 1 identified its family as OpenAI/GPT-6 Luna; reviewer 2 identified
  its family as Mimo. Reviewer 1 shares the implementer's reported OpenAI
  family, so reviewer diversity from the implementer is partial, not complete.
- No catalog-curator gate was selected for this corrective task.
- Fresh evidence: 15 focused tests passed, Ruff passed, full suite passed
  (320), all nine directories are absent, and `git diff --check` passed.

### CORR-003-HIGH-001 — Unaccepted agent-contract tests were removed

- **Severity:** High
- **Source:** reviewer, reviewer-2, qa-engineer
- **File and line:** `tests/test_agent_registry.py`; removed HEAD ranges
  183-249 and 295-310.
- **Violated criterion:** Only accepted findings F01 and F02 may be corrected;
  `.harpia/tasks/current.md:123-124` also requires unrelated tests not be
  removed or weakened.
- **Evidence:** The diff deletes tests for developer TDD/scope contracts,
  database-specialist readiness, and architect role-availability. Those
  concerns are not part of F01's prose-fragment assertions or F02's empty
  directories. F05's architect role-availability prose observation was
  specifically not accepted into this correction.
- **Cause:** The implementer removed whole prose-focused test functions
  rather than limiting the change to assertions for accepted findings.
- **Impact:** Regressions to TDD/scope guidance, database-specialist contract,
  and architect delegation-availability checks may no longer be caught.
  The full suite passing does not restore the removed coverage.
- **Potential solution:** Restore or replace only those unrelated test
  contracts with structural/observable checks in a new, explicitly scoped
  correction. Do not automatically fix.
- **Disposition:** Accepted unresolved residual risk by operator on 2026-12-04;
  no correction was authorized.

### CORR-003-MEDIUM-001 — Structural context-index coverage was removed

- **Severity:** Medium
- **Source:** reviewer-2; corroborated by reviewer and QA scope analysis
- **File and line:** `tests/test_agent_registry.py`; removed HEAD lines
  126-167 in `test_portable_architect_and_context_catalog_contracts`.
- **Violated criterion:** Preserve meaningful structural/observable checks
  while removing prose assertions; `.harpia/tasks/current.md:123-124`.
- **Evidence:** The deleted test mixed brittle text assertions with structural
  checks that both context index files contain the catalog table and expected
  document entries. Current `test_init.py:155-175` covers only a subset of the
  generated index, not the canonical context index.
- **Cause:** The whole mixed-purpose test was deleted instead of retaining its
  structural assertions.
- **Impact:** The canonical context-document routing catalog can drift without
  a test detecting missing entries.
- **Potential solution:** Restore a narrow structural check that parses catalog
  paths/statuses in both index files, without asserting prose fragments, in a
  new corrective task.
- **Disposition:** Accepted unresolved coverage gap by operator on
  2026-12-04; no correction was authorized.

### Reviewer observations not treated as deviations

- Reviewer-2 noted removal of a context-reviewer edit-boundary prose assertion.
  Structural permission behavior remains covered by
  `tests/test_agent_permissions.py:32-38` and
  `tests/test_agent_skill_bindings.py:249-267`; removing the brittle text check
  is consistent with accepted F01.
- Reviewer-2 noted exact-prose assertions remain in non-whitelisted tests such
  as `tests/test_agent_materialization.py` and `tests/test_init.py`. They were
  outside accepted findings F01/F02 and this correction whitelist; no change
  was made.
- The previous optional duplicate-skill-content observation F03 and task
  whitelist bookkeeping observation F04 were not accepted into this cycle.

## Final context-reviewer handoff

- `context-reviewer` changed only `.harpia/context/current_state.md`,
  `architecture.md`, `modules.md`, and `decisions.md`.
- The handoff updated the registry/resource count from 82 to 73, documented
  FastMCP's contextual selection and current reviewer identity bindings, and
  retained both accepted residual findings as unresolved.
- The architect inspected the complete context diff. The deleted-directory
  list was removed from current-state/architecture summaries because it is task
  history, not stable current-state guidance.
- A `grep` check found no stale 82-resource statements under
  `.harpia/context/**`; the expected 73 count, selection facts, role bindings,
  and residual IDs are present.
- Architect ran `git diff --check -- .harpia/context`: exit 0.
- Context reviewer could not access the shell or run tests; its diff was read
  and validated by the architect.

## Operator disposition and accepted residuals

The operator approved promotion with accepted residual findings on
2026-12-04. This is **not** a corrective request. The accepted residuals are:

- `CORR-003-HIGH-001`: tests for developer TDD/scope contracts,
  database-specialist readiness, and architect role availability were removed
  outside the two accepted findings.
- `CORR-003-MEDIUM-001`: structural checks of the canonical context-index
  catalog were removed with prose assertions and were not restored.

These findings remain unresolved and must not be described as corrected. The
final context-reviewer handoff is complete and its diff was inspected by the
architect. This task is archived as promoted with these accepted residuals.
