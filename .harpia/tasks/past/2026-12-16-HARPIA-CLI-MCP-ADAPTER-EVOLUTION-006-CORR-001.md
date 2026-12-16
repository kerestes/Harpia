---
signature_version: 2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
kind: corrective
status: promoted
date: '2026-12-16'
module: cli-models
objective: Correct accepted reviewer-model CLI display, local failure reporting, configuration
  path compatibility, and focused test gaps.
scope_summary: Correction only for accepted card 006 findings CLI-006-001, CLI-006-002,
  FS-006-001, REV-001, REV-002 duplicate, REV-003, REV-005; preserve secret safety
  and reject final config symlinks while allowing legitimate symlinked ancestors;
  no concurrent parent-swap hardening or MCP changes.
keywords:
- card-006
- cli
- config
- corrective-cycle
- reviewer-models
origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006.md
replacement_task: null
accepted_findings:
- cli-006-001
- cli-006-002
- fs-006-001
- rev-001
- rev-002
- rev-003
- rev-005
result_summary: 'Reviewer model CLI correction promoted by operator with accepted
  residuals: URL-shaped model display redaction, global loader/finalization symlink/FIFO
  reads, omitted temporary rollback recovery paths, and previously excluded concurrent
  parent swap. Auth-and-secrets gate operator-cancelled; security gate no-finding
  narrative without submitted batch.'
verification_summary: Architect uv run pytest 1668 passed with 2 FastMCP deprecation
  warnings in 1015.11s; uv run ruff check . and uv run mypy passed. Five participant
  reports persisted, security no-batch and auth cancelled disclosed. Advisory requires
  human review. Final context handoff independently inspected and git diff --check
  passed.
source_path: null
---

## Authorization and lineage

- On 2026-12-16 the operator approved the correction proposal and explicitly launched a corrective cycle with a new developer session. The original task was archived by `promote_task` with outcome `created`, status `deprecated`, replacement `HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001`; archive `.harpia/tasks/past/2026-12-16-HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006.md`, findings `.harpia/tasks/past/findings/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006/`. Original full suite: 1657 passed, two warnings; this baseline does not prove the correction.
- Signing receipt: outcome `created`, header SHA-256 `b2c00521b0b71b2995323e3c4a883e13ad2762e015a9af8f114c7e566b7c05cd`; exact instance `inst_a763d60a7246407492d2cce234ea14d7`.
- Rejected as disproportionate for the local scenario: `R2-006-GLOBAL-PARENT-RACE-001`; no descriptor-relative concurrent parent swap hardening. The race is an acknowledged residual, not fixed. Informational `REV-004` created global config mode 0600 is retained as proposed rather than claimed corrected. Never alter other original findings.

## Correction scope

1. `CLI-006-001` and duplicate `REV-002`: preserve valid opaque reviewer model identifiers containing `#` or `?` in text/JSON show, raw scopes and before/after dry-run output. Keep field-aware secret redaction, never expose secret values.
2. `CLI-006-002`: show configured System One endpoint if safe; indicate omitted parts when sensitive, and never leak userinfo, path, query or fragment secrets. Do not change decider config or transport.
3. `FS-006-001`: distinguish `ProjectWriteError` with incomplete rollback, report safe instance-relative recovery paths, without leaking arbitrary exception details; keep ordinary failure simple.
4. `REV-001`: meaningful tests prove rejection of unsafe configs and output redaction, with synthetic secret values, no conditional assertion that allows a vacuous pass.
5. `REV-003`: allow legitimate symlinked ancestor directories in global config read/save while continuing to reject a symlinked final configuration file. Preserve validated atomic replacement and the original install finalization contract; no promise of serialized compare-and-swap or protection against a concurrent parent swap.
6. `REV-005`: test that stale expected bytes reject conflicting changes without unintended writes.

## Permitted files and non-goals

- `src/harpia/adapters/cli/commands/models.py`, `src/harpia/engine/use_cases/model_configuration.py`, `src/harpia/config/global_config.py`, and `src/harpia/install/finalization.py` only if needed for accepted findings; focused tests `tests/test_cli_models.py` and relevant installer/config tests if needed. No speculative refactoring.
- No MCP schema/tool changes, no change to reviewer assignment precedence, no automatic rematerialization, no new decider configuration features, no hardening of the rejected parent-directory swap race, no modification of unrelated application behavior, no app/test edits after the architect full suite passes absent renewed authorization and rerun.

## Acceptance criteria

- Valid opaque model identifiers are faithfully displayed in every show/preview surface; secrets are never printed. Endpoint display preserves safe endpoint details or clearly marks redacted portions; test both safe paths and synthetic secret-bearing forms.
- A local rollback failure surfaces a fixed incomplete-rollback notice and safe instance-relative recovery paths; normal failure stays sanitized. A deterministic failure-injection test proves the distinction.
- A regular global config under a symlinked ancestor is readable and writable, while a symlinked final config is rejected with no write-through. Original finalization timeout, conflict, and authorization behaviors remain; existing config data is preserved.
- Validated global replacement rejects stale `expected_bytes` and preserves the competing change; focused test verifies this. The output-redaction tests cannot pass through an unasserted conditional path.
- No unrelated original finding is presented as corrected. The original parent-swap race remains an explicit residual. Full suite and independent reviews are completed as recorded before disposition.

## Roles and verification

- Implementer: `backend-developer`, in a new session distinct from the original implementer. Reviewers: `reviewer`, `reviewer-2`; optional gates as selected by Harpia MCP; context reviewer final before any promotion.
- Implementer perimeter: `uv run pytest tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_project_config.py tests/test_install_flow.py tests/test_install_real.py tests/test_cli.py tests/test_cli_layout.py` using isolated HOME/XDG roots and synthetic secrets; implementer must not run repository full suite.
- Architect hard gate after implementer evidence: `uv run pytest` with 3600-second timeout; also `uv run ruff check .` and `uv run mypy`. Record exact commands, exit codes, warnings and duration. Any later app/test change invalidates suite evidence.
- Reviewers and gates are independent and read-only; no repository suite reruns unless explicitly authorized and recorded. Supplemental custom tests may run only in isolated `/tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001/`.

## Lifecycle events

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
  origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006.md
  accepted_findings:
    - CLI-006-001
    - CLI-006-002
    - FS-006-001
    - REV-001
    - REV-002
    - REV-003
    - REV-005
```

## Gate selection

- Harpia MCP `select_gates` returned `selected`, no unclear answers. `yes`: `qa-regression-reviewer`, `auth-and-secrets-reviewer`, `cli-reviewer`, `filesystem-reviewer`, `security-reviewer`. `no`: `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`. All are registered and available. The prior task's operator bypass of QA/security was explicitly scoped to that original cycle; no new bypass has been declared for this corrective cycle.

## Implementation and architect verification

- New implementer session `ses_d81e8f3c8ffeRdCNtBDPg3TW6P` reported correction complete, with five expected focused RED failures then eight GREEN tests. Implementer perimeter `uv run pytest tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_project_config.py tests/test_install_flow.py tests/test_install_real.py tests/test_cli.py tests/test_cli_layout.py`: 234 passed in 52.63s with isolated HOME/XDG roots. Focused Ruff on changed files passed. Rejected parent-swap race remains unresolved.
- Architect inspected working tree and combined original/corrective diff; new files are untracked and must be included in review. `git diff --check` exit 0. `uv run ruff check .`: exit 0, 0.11s, no warnings. `uv run mypy`: exit 0, 1.62s, 126 source files, no warnings. Full suite pending.

- Architect full suite after correction: `uv run pytest`, exit 0, 1668 passed, 2 warnings, pytest duration 1015.11s, wall 1016.57s. Warnings are FastMCP deprecations for `Tool.inputSchema` and `Tool.outputSchema` in `tests/test_stack_integration_phase4.py`. Log: `/tmp/opencode/HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001/architect-pytest.log`. Application and tests are frozen for review; subsequent authorized change invalidates suite evidence.

- Live `resolve_reviewer_models` for the corrective task again reports distinct installation assignments: `reviewer` = `mimo/mimo-V2.6-pro`, `reviewer-2` = `openai/gpt-5.6-luna`, both materialized status matched. Harness catalog previously returned lowercase `mimo/mimo-v2.6-pro`, and the operator's previous case substitution was recorded explicitly for the original cycle only. The corrective reviewer launch awaits authorization for the available lowercase model rather than silently extending that override. Requested assignments remain unattested.

- Operator reconfirmed on 2026-12-16 to proceed with `mimo/mimo-v2.6-pro` for reviewer and `openai/gpt-5.6-luna` for reviewer-2 and run the entire review cycle. This authorizes the available lowercase identifier in this corrective cycle despite the live configuration's uppercase `V`. No configuration was changed; requested models remain unattested absent harness model metadata.

- Independent reviews launched: `reviewer` requested `mimo/mimo-v2.6-pro`, session `ses_d81d225c1ffexosQtaMi3gkI7S`; `reviewer-2` requested `openai/gpt-5.6-luna`, session `ses_d81d2257dffeO7VrdgRHadhE53`. Harness provides session IDs only; models unattested, no cross-family identity claim. Optional gates launched with default harness models: `qa-regression-reviewer` (`ses_d81d22586ffe06SPO5vlwT8uUN`), `auth-and-secrets-reviewer` (`ses_d81d22558ffetf5Qji3di84SVr`), `cli-reviewer` (`ses_d81d22554ffeO3EhE7y6xuya6a`), `filesystem-reviewer` (`ses_d81d2254cffeVMNs4K9CP4AvjQ`), and `security-reviewer` (`ses_d81d2251bffea46xcErH37O4mY`). All instructed to review independently and submit one MCP batch without reading peers' reports.

- `security-reviewer` finished and reported no applicable security findings, but reported participant validation rejects empty batches; no MCP report/receipt was submitted. Do not equate this narrative with a persisted submission or infer tool completeness. It inspected the suite log, did not rerun repository tests, and retained the explicitly excluded parent-swap race as a residual.

- `auth-and-secrets-reviewer` session `ses_d81d22558ffetf5Qji3di84SVr` was cancelled before submitting; no review or receipt is claimed. Relaunching the same selected participant in a fresh session; no peer report may be read before its initial submission.

- Operator clarified on 2026-12-16 that the cancelled `auth-and-secrets-reviewer` was intentionally cancelled and must not be relaunched. Architect interrupted the subsequently relaunched session `ses_d81d13092ffepK7z86X8B33BV6`; no submission is claimed. This is an explicit operator bypass of the selected optional gate for the corrective task; other reviews continue.

```yaml
- type: operator-bypass
  authorized_at: "2026-12-16"
  authorized_by: operator
  scope: "Corrective task optional review gates"
  skipped_stages:
    - auth-and-secrets-reviewer
  reason: "Operator cancelled this gate and instructed that it not be relaunched."
```

## Review consolidation

- `resume_findings` returned five persisted participant reports: `cli-reviewer` (1 finding), `filesystem-reviewer` (2), `qa-regression-reviewer` (1), `reviewer` (2), and `reviewer-2` (1). `security-reviewer` reported no findings in its session but did not submit a batch (empty batch rejected); `auth-and-secrets-reviewer` was operator-cancelled and bypassed. Do not claim missing submissions were passed or persisted.
- Note duplicate identifier: `FS-CORR-001` from filesystem-reviewer (installer unsafe read) and `FS-CORR-001` from reviewer (recovery paths) are different findings; identify by participant and ID. `CLI-CORR-001`, `QA-CORR-001`, and `REV-CORR-001` overlap on URL-shaped model fidelity. `filesystem-reviewer:FS-CORR-002` and `reviewer:FS-CORR-001` overlap on incomplete recovery-path reporting. `reviewer-2:CORR001-R2-001` overlaps the finalization symlink-read aspect of `filesystem-reviewer:FS-CORR-001` but also addresses the shared loader.
- Advisory `harpia_review_findings` without participant_id returned overall `human_review_required` and per finding `human_review_required`, diagnostic `review_context_unavailable`, no alerts for all seven positions, original findings preserved and no automatic correction or promotion. Attribution and position distinguish the duplicate `FS-CORR-001` identifiers. This is separate from participant System One metadata and does not change severity.
- Participant front matter: `filesystem-reviewer:FS-CORR-001` and `qa-regression-reviewer:QA-CORR-001` human_review_required (`review_context_unavailable`); `reviewer:REV-CORR-001` human_review_required (`finding_too_long`); other findings consistent, no triage tags. All pending operator disposition. No automatic correction or promotion.

## Operator disposition

- On 2026-12-16 the operator approved promotion with accepted unresolved residuals: URL-shaped model identifiers may be redacted such that distinct values appear identical (`CLI-CORR-001`, `QA-CORR-001`, `reviewer:REV-CORR-001`); global-config loader/finalization may follow a final symlink before rejection or block on a FIFO (`filesystem-reviewer:FS-CORR-001`, `CORR001-R2-001`); incomplete rollback may omit a contained temporary recovery path (`filesystem-reviewer:FS-CORR-002`, `reviewer:FS-CORR-001`); and original parent-directory concurrent swap race (`R2-006-GLOBAL-PARENT-RACE-001`) remains excluded. These are accepted risks, not corrected findings. `security-reviewer` provided no-finding narrative but no participant receipt (empty-batch refusal); `auth-and-secrets-reviewer` was operator-cancelled and bypassed. Advisory analysis requires human review, as recorded. Operator explicitly authorized promotion after final context handoff.

- Final `context-reviewer` handoff updated `.harpia/context/current_state.md`, `architecture.md`, `decisions.md`, `cli_mcp_adapter_evolution.md`, and corrected stale wording in `modules.md`. Architect independently inspected the full context diff and follow-up, verified accepted residuals and missing-gate limitations are not described as fixed/passed, and ran `git diff --check` (exit 0). Context-only edits did not invalidate application/test suite evidence.
