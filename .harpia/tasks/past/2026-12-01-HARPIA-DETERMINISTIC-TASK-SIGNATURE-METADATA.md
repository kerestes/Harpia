---
signature_version: 2
task_id: HARPIA-DETERMINISTIC-TASK-SIGNATURE-METADATA
kind: standard
status: under-review
date: '2026-12-01'
module: legacy-archive
objective: Implement a deterministic, compact task-signature contract and lifecycle
  integration so every newly authored Harpia task can receive normalized, machine-readable
  metadata before it is written. The same contract must support completion metadata
  without sending the full task body to a model.
scope_summary: deterministic task signature metadata
keywords:
- a
- and
- authored
- before
- body
- can
- compact
- completion
- contract
- deterministic
- every
- full
- harpia
- implement
- integration
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-01-HARPIA-TASK-SIGNATURE-KEYWORD-COMPACTNESS-CORRECTION.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Task: deterministic task signature metadata

## Status and authorization

- Status: under-review
- Type: standard
- Authorization: `Proceed with the canonical cycle` (2026-12-01)
- Origin task: none
- Replacement task: none

## Objective

Implement a deterministic, compact task-signature contract and lifecycle
integration so every newly authored Harpia task can receive normalized,
machine-readable metadata before it is written. The same contract must support
completion metadata without sending the full task body to a model.

## Context and approved decisions

- The historical benchmark recommends normalized metadata before historical
  classification. Header-first classification achieved F1 0.826 with no
  context errors; the tested hybrid achieved F1 0.875. Full-task submission had
  eight context-limit errors.
- The signature is normalized task metadata, not a cryptographic signature.
- The architect must call the signing operation before writing
  `.harpia/tasks/current.md`; a failed signing operation blocks task creation.
- The model-facing call must remain compact and must not receive the complete
  task body.
- Task kind is an explicit governance input, not an Ollaya or model inference:
  `standard`, `corrective`, `continuation`, or `governance`.
- `standard` represents a new root task and has no `origin_task`.
- `corrective` requires `origin_task` and at least one accepted finding.
- `continuation` requires `origin_task` and is not a repair of accepted findings.
- `governance` represents an agent, task-process, or project-rule change.
- Initial status is `active`. The supported lifecycle statuses are
  `active`, `under-review`, `decision-pending`, `incomplete`, `promoted`, and
  `deprecated`.
- `replacement_task` is populated during replacement/deprecation, not during
  initial task signing.
- Historical task files must not be rewritten automatically.
- Keywords are optional model input, normalized deterministically, and may use a
  deterministic fallback derived from the objective and scope summary.
- Task IDs are explicitly supplied stable identifiers; the signing function
  must not silently generate a replacement ID.
- The initial implementation exposes a pure typed function through a thin MCP
  adapter. It does not create or modify task files.
- The current repository has no `src/harpia/tasks/` module, no task-signing
  request/use case, and no `sign_task` MCP tool.

Relevant context:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `docs/system-one-history-query-benchmark.md`
- `.harpia/tasks/current.template.md`
- `libraries/agents/architect.md`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`

## Scope and non-goals

### Included

- Typed task-signature and task-draft models under `src/harpia/tasks/`.
- A deterministic `sign_task` function with the compact contract:
  `task_id`, `kind`, `objective`, `scope_summary`, `module`,
  `origin_task`, `accepted_findings`, `keywords`, and optional `source_path`.
- Validation of kind and lineage relationships.
- Compact YAML front matter containing the normalized metadata fields:
  signature version, task ID, kind, status, date, module, objective,
  scope summary, keywords, origin task, replacement task, corrective-loop
  subject, accepted findings, result summary, verification summary, and source
  path.
- A completion/finalization operation that updates result summary,
  verification summary, status, and replacement-task metadata without changing
  the original task identity.
- Explicit engine request, dispatcher, and use-case integration.
- A thin protocol-safe MCP `sign_task` adapter returning the task ID and
  serialized header without writing files.
- Architect instructions requiring the signing call before writing a task.
- Current-task and distributed project-task templates containing the metadata
  contract and the `continuation` kind.
- Focused unit, MCP, template, and initialization regressions.

### Excluded

- `consultar_historico` or historical candidate ranking.
- Ollaya calls, model classification, confidence thresholds, or context-budget
  decisions.
- Automatic rewriting or migration of historical tasks.
- Cryptographic hashes or tamper-proof signatures.
- An atomic `create_task` file-writing operation.
- Automatic task-kind inference.
- Changes to review, correction, promotion, or context-handoff authority.
- Database storage, generic command manifests, or dynamic plugin loading.

## Permitted files

- `src/harpia/tasks/__init__.py`
- `src/harpia/tasks/signing.py`
- `src/harpia/engine/requests.py`
- `src/harpia/engine/dispatcher.py`
- `src/harpia/engine/use_cases/sign_task.py`
- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/adapters/mcp/server.py`
- `tests/test_task_signing.py`
- `tests/test_mcp_task_signing.py`
- `tests/test_init.py`
- `.harpia/tasks/current.template.md`
- `templates/project/.harpia/tasks/current.template.md`
- `libraries/agents/architect.md`

The context reviewer may modify only `.harpia/context/**` after implementation,
tests, and independent reviews if the final verified state warrants a context
update.

## Acceptance criteria

- [ ] A valid draft produces deterministic typed metadata and a compact,
  protocol-safe serialized header.
- [ ] The signing function rejects blank required fields and invalid task-kind
  relationships before any task write is attempted.
- [ ] `standard`, `corrective`, `continuation`, and `governance` behavior is
  distinguishable without model inference.
- [ ] Corrective tasks require an origin task and accepted finding references;
  continuation tasks require an origin task without corrective findings.
- [ ] Initial signing produces `active` status and leaves completion-only fields
  empty or null.
- [ ] Finalization updates result, verification, status, and replacement
  metadata while preserving task identity and origin relationships.
- [ ] Repeated signing of the same draft produces the same normalized metadata
  apart from the explicitly generated signing date.
- [ ] The MCP adapter returns only the approved compact result and sanitizes
  invalid input and internal failures into deterministic tool errors.
- [ ] The architect resource explicitly requires signing before writing
  `.harpia/tasks/current.md`.
- [ ] Both task templates expose the same signature metadata and task-kind
  contract.
- [ ] Existing initialization behavior and historical task files remain
  unchanged.

## Verification

- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py tests/test_init.py`
  — focused signing, MCP, and template regressions pass.
- `uv run ruff check .` — no lint errors.
- `uv run mypy` — no type errors.
- `uv run pytest` — the complete suite passes.
- `uv build --wheel --out-dir /tmp/opencode/harpia-task-signature-build` —
  the wheel builds successfully with the new resources.
- `git diff --check` — no whitespace errors.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated. Cross-family diversity must be disclosed if unavailable.
- Optional gates selected by the operator: none explicitly selected.
- Gate selections declined by the operator: none recorded.
- The `mcp-specialist` and `qa-engineer` gates were proposed but are not
  launched without explicit operator selection.
- Context reviewer: required after implementation, tests, and code review,
  before task promotion.

## Worktree plan

Not parallelized. The signing contract, engine request, MCP adapter, templates,
and architect instruction share one bounded contract and must be implemented
and reviewed together.

## Risks and open decisions

- The architect instruction is a process requirement; this task does not add
  an atomic task writer or complete native harness enforcement.
- Historical task formats remain heterogeneous and are read-only scope for this
  task.
- The task ID is stable and caller-supplied, but repository-wide collision
  detection is outside this initial pure signing boundary.
- The deterministic keyword fallback is intentionally limited to compact
  metadata and is not a substitute for future semantic historical search.

The independent reviews identified two pending operator dispositions:

- whether to accept the compactness residual caused by unbounded keyword
  normalization/fallback, or authorize a correction with an explicit size
  policy;
- whether the two pre-existing untracked System-One documents remain outside
  this changeset or receive a separate operator authorization.

## Completion evidence

The implementer reported and the architect independently verified:

- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py tests/test_init.py`
  — exit code 0; 26 passed in 2.71 seconds.
- `uv run ruff check .` — exit code 0; all checks passed.
- `uv run mypy` — exit code 0; no issues found in 62 source files.
- `uv run pytest` — exit code 0; 195 passed in 10.71 seconds.
- `uv build --wheel --out-dir /tmp/opencode/harpia-task-signature-build`
  — exit code 0; wheel built successfully.
- `git diff --check` — exit code 0; no whitespace errors.

Warnings and limitations:

- Cross-family review diversity could not be confirmed; both available reviewer
  reports identify OpenAI GPT-5.6 Luna, and the implementer family is not
  independently available.
- The working tree contains pre-existing untracked
  `docs/system-one-alert-triage.md` and
  `docs/system-one-history-query-benchmark.md`; they were not edited by this
  implementation and remain outside the permitted files.
- No optional gate was selected or launched.

## Deviation report and operator disposition

### Medium

#### HARPIA-SIGN-MEDIUM-001 — Unbounded compact metadata

- **Source:** Independent `reviewer` report.
- **File and line:** `src/harpia/tasks/signing.py:124-155`.
- **Violated criterion:** Valid drafts must produce compact, protocol-safe
  metadata suitable for small-model MCP calls.
- **Evidence:** Fallback keywords include every unique alphanumeric token from
  the objective and scope. Caller-provided keyword sequences are also
  unbounded.
- **Cause:** No deterministic count, length, or serialized-size policy is
  applied to keywords.
- **Impact:** Large valid inputs can produce disproportionately large headers
  and undermine the compact-call objective.
- **Potential solution:** Define an approved keyword count/length/serialized
  size policy with deterministic truncation or rejection, then add focused
  regression tests.
- **Disposition:** Confirmed deviation, pending operator decision. No automatic
  correction was applied.

### Low

#### HARPIA-TASK-LOW-001 — Completion evidence initially stale

- **Source:** Independent `reviewer` report.
- **File and line:** `.harpia/tasks/current.md:192-194` before this evidence
  update.
- **Violated criterion:** Completion evidence must record commands actually run,
  results, warnings, and limitations.
- **Evidence:** The task initially stated that no implementation or verification
  commands had run after those commands had completed.
- **Cause:** The active task record had not yet been updated after verification.
- **Impact:** The task audit trail was temporarily inaccurate.
- **Potential solution:** Record the exact verification evidence in the active
  task.
- **Disposition:** Resolved by this architect evidence update; no application
  correction required.

#### REVIEW2-SCOPE-001 — Pre-existing untracked documentation

- **Source:** Independent `reviewer-2` report.
- **File and line:** `docs/system-one-alert-triage.md:1-327` and
  `docs/system-one-history-query-benchmark.md:1-339`.
- **Violated criterion:** The implementation changeset must remain within the
  active task's permitted-files boundary.
- **Evidence:** Both files are untracked and are not listed in this task's
  permitted files.
- **Cause:** They remain in the working tree from a separate
  operator-authorized documentation activity.
- **Impact:** An unrestricted promotion could accidentally include unrelated
  documentation.
- **Potential solution:** Keep them excluded and separately authorize or
  remove them before promotion.
- **Disposition:** Confirmed out-of-scope observation, pending operator
  disposition. The files were not edited or included by this task.

### Informational

- No additional confirmed deviations were reported.
- Both reviewers independently found the lineage rules, finalization identity
  preservation, MCP payload/error handling, template synchronization,
  initialization behavior, and wheel packaging consistent with the acceptance
  criteria.

## Corrective-cycle disposition

- Status: deprecated
- Replacement task: `.harpia/tasks/current.md` (keyword compactness correction)
- Operator authorization: `pode lançar um ciclo corretivo somente para o achado
  medio, os lower sao falsos achados` (2026-12-01)
- Accepted finding for correction: `HARPIA-SIGN-MEDIUM-001`
- Rejected findings:
  - `HARPIA-TASK-LOW-001` — rejected by the operator as a false finding.
  - `REVIEW2-SCOPE-001` — rejected by the operator as a false finding.
- The original task history above is preserved. No application correction was
  applied to the original task.
