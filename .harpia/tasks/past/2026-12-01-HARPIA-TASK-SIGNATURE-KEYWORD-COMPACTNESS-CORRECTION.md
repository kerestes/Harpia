---
signature_version: 2
task_id: HARPIA-TASK-SIGNATURE-KEYWORD-COMPACTNESS-CORRECTION
kind: corrective
status: under-review
date: '2026-12-01'
module: legacy-archive
objective: Correct only `HARPIA-SIGN-MEDIUM-001` by applying an approved deterministic
  compactness policy to task-signature keywords and serialized metadata, without changing
  the task-signature contract outside that finding.
scope_summary: task-signature keyword compactness correction
keywords:
- '001'
- an
- and
- applying
- approved
- by
- changing
- compactness
- contract
- correct
- correction
- deterministic
- finding
- harpia
- keyword
origin_task: .harpia/tasks/past/2026-12-01-HARPIA-DETERMINISTIC-TASK-SIGNATURE-METADATA.md
replacement_task: null
accepted_findings:
- harpia-sign-medium-001
result_summary: null
verification_summary: null
source_path: null
---
# Task: task-signature keyword compactness correction

## Status and authorization

- Status: under-review
- Type: corrective
- Authorization: `pode lançar um ciclo corretivo somente para o achado medio,
  os lower sao falsos achados` (2026-12-01)
- Origin task: `.harpia/tasks/past/2026-12-01-deterministic-task-signature-metadata.md`
- Replacement task: none

## Objective

Correct only `HARPIA-SIGN-MEDIUM-001` by applying an approved deterministic
compactness policy to task-signature keywords and serialized metadata, without
changing the task-signature contract outside that finding.

## Context and accepted finding

- The original implementation passed all declared verification commands and was
  independently reviewed.
- The accepted finding is that `src/harpia/tasks/signing.py:124-155` allows
  fallback and caller-provided keywords to grow without a deterministic bound.
- The operator rejected the two Low findings from the original review.
- The correction must not modify the original task, historical tasks, templates,
  agent instructions, MCP schemas, or unrelated runtime behavior.
- The operator approved a maximum of 15 normalized keywords. The architect may
  derive the remaining deterministic bounds needed to keep the serialized
  metadata compact.
- Derived correction policy: explicit keyword values longer than 64 characters
  are rejected; fallback keywords are deduplicated deterministically and
  limited to 15; serialized YAML front matter is rejected when it exceeds
  4096 UTF-8 bytes. These bounds are validation limits, not silent truncation
  of objective or scope text.

## Scope and non-goals

### Included

- Define and implement one approved deterministic compactness policy for task
  keywords and serialized signature metadata.
- Preserve deterministic normalization and lineage validation.
- Add focused regression tests for normal, boundary, and oversized inputs.
- Preserve the compact MCP response shape.

### Excluded

- Any change to task kinds, statuses, task IDs, lineage rules, finalization,
  templates, architect instructions, or MCP request fields.
- Historical-task migration or `consultar_historico`.
- Ollaya, model classification, cryptographic signatures, or task-file writes.
- Correction of the rejected Low observations.
- Any unrelated application or documentation change.

## Permitted files

- `src/harpia/tasks/signing.py`
- `tests/test_task_signing.py`

The context reviewer may modify only `.harpia/context/**` after implementation,
tests, and independent reviews if the final verified state warrants a context
update.

## Acceptance criteria

- [x] The approved compactness policy is explicit and deterministic.
- [x] The output contains no more than 15 normalized keywords.
- [x] Normal valid task signatures retain their current metadata semantics.
- [x] Oversized keyword or metadata input cannot produce unbounded output.
- [x] Boundary behavior is covered by focused tests.
- [x] The correction preserves the existing MCP payload contract and all
  non-accepted behavior.
- [x] Existing focused and full regressions pass.

## Verification

- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py`
  — focused signing and MCP regressions pass.
- `uv run ruff check .` — no lint errors.
- `uv run mypy` — no type errors.
- `uv run pytest` — the complete suite passes.
- `uv build --wheel --out-dir /tmp/opencode/harpia-task-signature-correction-build`
  — the wheel builds successfully.
- `git diff --check` — no whitespace errors.

## Agents, reviewers, and context

- Implementer: `python-implementer`, after the blocking compactness policy is
  approved.
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates selected by the operator: none explicitly selected.
- Context reviewer: required after implementation, tests, and code review,
  before task promotion.

## Worktree plan

Not parallelized. The correction is limited to one implementation module and
its focused tests.

## Risks and open decisions

The operator approved a maximum of 15 keywords and authorized the architect to
derive the remaining compactness limits. The approved derived policy is a
64-character maximum per explicit keyword and a 4096-byte UTF-8 maximum for
serialized YAML front matter. The correction must use deterministic fixed
bounds and reject oversized metadata rather than silently losing task meaning.
The implementer must not broaden the correction beyond those bounds.

## Completion evidence

The implementer reported and the architect independently verified:

- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py`
  — exit code 0; 14 passed in 11.02 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 62 source files.
- `uv run pytest` — exit code 0; 199 passed in 20.25 seconds.
- `uv build --wheel --out-dir /tmp/opencode/harpia-task-signature-correction-build`
  — exit code 0; wheel built successfully.
- `git diff --check` — exit code 0; no whitespace errors.

Warnings and limitations:

- Cross-family review diversity could not be confirmed; both reviewers identify
  OpenAI GPT-5.6 Luna and the implementer family is not independently
  available.
- The pre-existing untracked System-One documentation remains untouched and
  outside this correction scope.
- No optional gate was selected or launched.

## Deviation report and operator disposition

The accepted `HARPIA-SIGN-MEDIUM-001` correction was independently reviewed by
both reviewers. No Critical, High, Medium, or Low corrective deviations were
confirmed.

### Informational

#### REVIEW2-CORRECTION-INFO-001 — Corrective task evidence was initially stale

- **Source:** Independent `reviewer-2` report.
- **File and line:** `.harpia/tasks/current.md:110-113` before this update.
- **Violated criterion:** Task completion evidence must accurately record
  implementation and verification state.
- **Evidence:** The task initially stated that implementation had not started
  after implementation and verification had completed.
- **Cause:** The completion-evidence section had not yet been updated.
- **Impact:** Temporary auditability and promotion-status inaccuracy; no runtime
  impact.
- **Potential solution:** Record the exact implementation and verification
  evidence in the active task.
- **Disposition:** Resolved by this architect evidence update; no application
  correction required.

The two Low findings from the origin task remain rejected by the operator and
are not part of this corrective task.

## Promotion disposition

- Status: promoted
- Operator authorization: `pode promover a task e me da uma msg de commit`
  (2026-12-01)
- Context reviewer handoff completed before promotion.
- Context reviewer changed only:
  - `.harpia/context/current_state.md`
  - `.harpia/context/architecture.md`
  - `.harpia/context/modules.md`
  - `.harpia/context/decisions.md`
- `.harpia/context/index.md` was unchanged.
- The architect reviewed the context diff; it matched the implemented behavior,
  approved limits, ownership boundaries, and fresh verification evidence.
- Context-only `git diff --check` exited 0.
- No optional gate was selected.
- Cross-family review diversity remained unavailable and is recorded as a
  limitation, not as passing diversity evidence.
