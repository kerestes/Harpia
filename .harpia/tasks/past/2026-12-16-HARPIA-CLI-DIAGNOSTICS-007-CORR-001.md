---
signature_version: 2
task_id: HARPIA-CLI-DIAGNOSTICS-007-CORR-001
kind: corrective
status: deprecated
date: '2026-12-16'
module: cli diagnostics
objective: Correct global configuration symlink diagnostics and selected-directory
  reconciliation guidance.
scope_summary: Fix only accepted QA-001 symlink classification and CLI-001 project-specific
  reconciliation remedy, with focused tests; preserve read-only and existing security
  boundaries.
keywords:
- corrective
- doctor
- reconciliation
- status
- symlink
origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-DIAGNOSTICS-007.md
replacement_task: HARPIA-CLI-DIAGNOSTICS-007-CORR-002
accepted_findings:
- cli-diagnostics-007-cli-001
- harpia-cli-diagnostics-007-qa-001
result_summary: Deprecated for operator-requested correction of trailing punctuation
  in reconciliation remedy and origin global reviewer assignment outside valid local
  project; other findings accepted as residual except rejected credential-identifier
  finding.
verification_summary: Architect suite 1693 passed with two FastMCP deprecation warnings;
  ruff and mypy passed; independent reviewers submitted; operator bypassed optional
  gates; final context reviewed.
source_path: .harpia/tasks/future/cli-mcp-adapter-evolution/007-status-and-doctor-diagnostics.md
---

# Correct diagnostic symlink and reconciliation guidance

## Authorization and scope

Operator authorized a corrective cycle solely for findings `HARPIA-CLI-DIAGNOSTICS-007-QA-001` and `CLI-DIAGNOSTICS-007-CLI-001`. Origin `.harpia/tasks/past/2026-12-16-HARPIA-CLI-DIAGNOSTICS-007.md` archived with deprecated receipt, original review bundle preserved. Do not fix or treat as accepted any other finding; the credential-exposure finding OBS-001 remains unresolved and outside this correction. The operator expressly bypassed every optional specialized gate for this corrective cycle; both independent reviewers and final context review remain required. Do not delegate any optional gate regardless of selection. Record selection and override honestly.

## Permitted files

- `src/harpia/engine/use_cases/diagnostics.py`, `src/harpia/adapters/cli/commands/diagnostics.py` only as necessary to fix the two findings.
- `tests/test_diagnostics.py`, `tests/test_cli_diagnostics.py` for focused regression tests.
- `.harpia/tasks/current.md` lifecycle; final context-reviewer may update only `.harpia/context/**`.

No unrelated files, behavior, shared loader changes, model/secret sanitization correction, MCP changes, or other findings are authorized. Do not change global model mutation behavior.

## Acceptance criteria

- A global configuration final symlink pointing to a valid regular YAML config is correctly diagnosed as valid and usable, consistent with the shared read loader. Preserve partial error handling and nonblocking behavior for FIFO/special targets, dangling symlinks, and unreadable/malformed targets. Use bounded regular-file validation and appropriate race-safety without claiming guarantees not established; no writes to project, index or config and no provider/network calls. Existing logging exception remains.
- When doctor reports an actionable instance reconciliation warning for a selected `--directory`, its remedy directs the user to reconcile the resolved project rather than the caller's unrelated working directory. Provide safe and unambiguous presentation for roots with spaces and shell metacharacters, or clear instructions rather than unsafe executable interpolation. Text and JSON reflect same remedy.
- Regression tests cover final symlink to valid file, dangling link and FIFO/special target safety, and selected project path differing from cwd, including a path containing spaces or shell metacharacters. Confirm old failure modes via TDD and retain focused regression evidence.
- Preserve previous command contracts, classifications, and explicit reconcile `apply=False`. Remaining origin findings stay unresolved and must not be claimed fixed or accepted.

## Verification ownership

Implementer `backend-developer`: TDD and `uv run pytest tests/test_diagnostics.py tests/test_cli_diagnostics.py tests/test_cli_reconcile.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_cli.py`; no full suite.
Architect after implementation: `uv run pytest` exactly once as complete-suite hard gate; also `uv run ruff check .` and `uv run mypy`. Record exit codes, warnings, elapsed and limitations. Freeze application/tests after passing suite. Subsequent application/test change invalidates suite evidence. Reviewers use recorded evidence, no repository-suite runs by default; supplemental isolated checks allowed under `/tmp/opencode/HARPIA-CLI-DIAGNOSTICS-007-CORR-001/`.

Independent `reviewer` and `reviewer-2`; final `context-reviewer`. Resolve reviewer models before pair launch according to harness restrictions; report requested and attested model separately. No optional gate delegation under operator override.

## Lifecycle events

- type: corrective-cycle
  root_task_id: HARPIA-CLI-DIAGNOSTICS-007
  origin_task: .harpia/tasks/past/2026-12-16-HARPIA-CLI-DIAGNOSTICS-007.md
  accepted_findings:
    - HARPIA-CLI-DIAGNOSTICS-007-QA-001
    - CLI-DIAGNOSTICS-007-CLI-001
- type: operator-bypass
  authorized_at: "2026-12-16"
  authorized_by: operator
  scope: "All optional specialized gates for this corrective cycle only"
  skipped_stages:
    - optional specialized gates
  reason: "Operator expressly requested only independent reviewers for the correction."
- Selector returned selected: yes `qa-regression-reviewer`, `cli-reviewer`, `filesystem-reviewer`, `security-reviewer`; no `http-api-reviewer`, `mcp-protocol-reviewer`, `dba-reviewer`, `screen-design-reviewer`, `system-design-reviewer`, `auth-and-secrets-reviewer`, `performance-reviewer`, `concurrency-reviewer`, `observability-reviewer`; unclear none. Operator expressly bypassed all optional gates, including the four yes gates; they will not be invoked and no gate review evidence will be claimed.
- Implementer launched: `backend-developer`, session `ses_d812fe279ffevQau6qp0E0vWGQ`, harness default, model unattested. Implementation ongoing.
- Implementer reported focused RED for both regressions, GREEN 4 passed, and perimeter `uv run pytest tests/test_diagnostics.py tests/test_cli_diagnostics.py tests/test_cli_reconcile.py tests/test_cli_models.py tests/test_reviewer_model_resolution.py tests/test_cli_layout.py tests/test_cli.py` exit 0, 153 passed in 23.43s. Limits: descriptor check verifies opened target regular but no atomic path resolution or bounded file size claimed. OBS-001 remains unresolved.
- Architect `git diff --check` exit 0; `uv run ruff check .` exit 0; `uv run mypy` exit 0 (128 source files). Complete suite `uv run pytest` launched exactly once and is running; reviews await result.
- Architect full-suite hard gate: `uv run pytest` timed via `/usr/bin/time -p`, exit 0, 1693 passed, 2 FastMCP deprecation warnings on `Tool.inputSchema`/`Tool.outputSchema` in `tests/test_stack_integration_phase4.py`; pytest 1532.09 s, elapsed 1534.16 s. Application/test files frozen; reviewers use this evidence.
- Reviewer model resolution reused from same session: reviewer installation `mimo/mimo-V2.6-pro`, reviewer-2 installation `openai/gpt-5.6-luna`, distinct semantics, both materialized matched, drift false. Operator explicitly requested lowercase catalog-listed `mimo/mimo-v2.6-pro` at prior launch and use of both models; this case override is not a config change. Requested identities are unattested absent harness launch metadata; no cross-family review claim.
- Launched independent `reviewer` session `ses_d81168260ffez3R6aLJ21CREOi` with requested `mimo/mimo-v2.6-pro` and `reviewer-2` session `ses_d81168242ffewwwRs5wRPdHVsE` with requested `openai/gpt-5.6-luna`; returned session receipts contain no attested model metadata. Both reviews pending. Optional gates not launched per explicit operator bypass.
- Both independent reviews submitted; `resume_findings` returned `reviewer` and `reviewer-2`, one finding each. REV-001 Low: trailing period joins command path; participant System One `human_review_required` / `finding_too_long`, no triage. R2-001 Medium: no regular-file size bound; participant System One `human_review_required` / `review_context_unavailable`, no triage. Advisory `harpia_review_findings` on both structured findings: overall and per finding `human_review_required`, diagnostic `review_context_unavailable`, no alerts, no automatic correction or promotion. Existing out-of-scope origin findings remain unresolved. Operator bypassed all optional specialized gates; no gate evidence claimed. Await operator disposition.
- Operator disposition clarification 2026-12-16: rejects origin OBS-001 and duplicate diagnostics-identifier-sanitization-gap as outside normal use; regards oversized locally controlled global config (CORR-001-R2-001) as not a practical risk and test-coverage findings as non-blocking. Asked about the trailing-period fix and requested an illustration of global versus project reviewer assignment; no new corrective cycle or promotion authorized by those questions alone. Retain all original reviewer findings and severity; rejection/acceptance is operator disposition, not proof of correction. Project-independent reviewer-report omission remains under discussion.
- 2026-12-16: Operator requests a new corrective cycle solely for `HARPIA-CLI-DIAGNOSTICS-007-CORR-001-REV-001` (trailing period in suggested command) and origin `R2-007-REVIEWER-ABSENT-001` (global reviewer assignments outside a valid local project). Operator accepts all remaining unresolved findings as residual except previously expressly rejected origin OBS-001 and duplicate diagnostics-identifier-sanitization-gap. Operator directs only the two independent reviewers, with no optional specialized gates in the new corrective cycle. Final context handoff and deprecated archive precede new task.
- Final context-review handoff completed. Context-reviewer updated `.harpia/context/current_state.md` and `decisions.md`; architect examined diff and `git diff --check -- .harpia/context` exited 0. Context distinguishes fixed symlink, pending period/global assignment, rejected secret finding, accepted residuals; no application/test edits or suite rerun.
