---
signature_version: 2
task_id: HARPIA-UNDECIDED-DECIDER-001
kind: standard
status: promoted
date: '2026-12-17'
module: config, decider, diagnostics
objective: Add an explicit undecided System One decider provider safely unavailable
  and clearly reported.
scope_summary: Extend global schema v1, factory availability, and CLI diagnostics
  without changing installation, init, MCP contracts, or existing providers.
keywords:
- config
- decider
- diagnostics
- install
- system-one
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Implemented undecided System One global provider and safe diagnostic
  reporting; operator approved as-is with unresolved review and evidence residuals;
  optional specialized gates bypassed.
verification_summary: Architect suite 1748 passed, 2 deprecation warnings; ruff, mypy
  and git diff --check passed; two independent review receipts, reviewer models unattested,
  advisory malformed/human review required; final context reviewed.
source_path: .harpia/tasks/future/install-init-redesign/001-undecided-decider-provider.md
---

# Task: Undecided System One decider provider

## Objective and scope
Implement future card 001: accept `undecided` in schema v1 with null endpoint, model, and auth reference and `compute_target: unknown`; preserve existing provider behavior. The factory raises a distinct sanitized DecisionUnavailableError before clients or secret access. Report state and hint in models show, status and doctor, text and JSON. Hint must not imply the future `harpia systemone set` command already exists. Treat pending decision as informational. Preserve external MCP contracts, sanitization, and no provider requests. Do not change installation, init, command creation, documentation, or other providers.

## Permitted files
- src/harpia/config/global_config.py
- src/harpia/decider/factory.py; contracts.py/runtime.py only if necessary for unavailable diagnostic
- src/harpia/engine/use_cases/diagnostics.py
- src/harpia/engine/use_cases/model_configuration.py
- relevant focused tests under tests/
No other files without operator approval. Preserve existing unrelated work.

## Acceptance and risks
Reject non-null undecided endpoint/model/auth and non-unknown compute target; load existing ollaya/jev/none unchanged. No undecided client or network request; distinguish unavailable from none and transport failures. CLI outputs identify state and future remedy, sanitized, with informational finding. Preserve MCP unavailable/pending contracts. Validate regression and no unexpected persistence.

## Acceptance criteria

- Reject non-null undecided endpoint, model, or auth reference and any compute target other than unknown.
- Load existing ollaya, jev, and none configurations unchanged.
- No undecided client construction or network request; unavailable is distinguishable from none and from transport failures.
- CLI outputs in models show, status, and doctor identify the state and the future remedy, sanitized, with an informational finding.
- Preserve MCP unavailable and pending contracts.
- Validate regression behavior and no unexpected persistence.

## Verification
Implementer focused perimeter: `uv run pytest tests/test_project_config.py tests/test_ollaya_decider.py tests/test_jev_decider.py tests/test_decide_stack.py tests/test_gate_selection.py tests/test_cli_models.py tests/test_diagnostics.py tests/test_cli_diagnostics.py tests/test_mcp_decide_stack.py tests/test_mcp_search_past_tasks.py tests/test_search_past_tasks.py`.
Architect complete-suite hard gate: `uv run pytest` exactly once after implementation, before review; rerun after any subsequent code/test change. Additional architect checks: `uv run ruff check .`, `uv run mypy`, `git diff --check`. Record exit codes, warnings, duration and limitations. Reviewers do not rerun suite.

## Participants and gate selection
Planned implementer: python-implementer (future card); availability and project authorization must be verified before delegation. Independent reviewer and reviewer-2; final context-reviewer. Optional gate selection pending; operator explicitly bypassed optional specialized gates, including any suggested by selector. Mandatory independent reviews and final context handoff remain.

## Lifecycle events
```yaml
- type: operator-bypass
  authorized_at: "2026-12-17"
  authorized_by: operator
  scope: "Optional specialized gates for task 001"
  skipped_stages:
    - optional-specialized-gates
  reason: "Operator requested only the two independent reviewers because the task is simple."
```

## Gate selection receipt and launch limitation
Selector status: selected. Answers: http-api no; mcp-protocol no; screen-design no; system-design no; qa-regression yes; auth-and-secrets no; cli yes; performance no; concurrency no; observability yes; filesystem no; security no. Suggested: qa-regression-reviewer, cli-reviewer, observability-reviewer. Operator explicitly bypassed all optional specialized gates, including the three suggestions; this is not passing review evidence. Selected optional launch set: empty by operator override.

The future card names python-implementer, available in the harness, but it is not present in the project's configured agent inventory or canonical library registry. backend-developer is configured and available; an explicit operator decision is needed before substituting the implementer. No implementation was delegated.

Operator decision 2026-12-17: substitute configured and available `backend-developer` for `python-implementer` as implementer. This changes the implementer only; scope and verification remain unchanged.

## Architect verification
- Implementer RED/GREEN plus focused perimeter: reported exit 0, 352 passed after remedy fix. MCP undecided-specific paths not directly exercised by focused tests; existing MCP regressions ran.
- First architect `uv run pytest`: terminated by background command timeout after 120 seconds, exit 143; incomplete, not a pass. The shell stopped before ruff, mypy, and diff checks.
- Architect authorizes an additional complete-suite run `uv run pytest` with a longer timeout because the initial run was interrupted by the harness timeout, not a completed test failure. No application/test changes since implementation handoff.
- Second `uv run pytest`: exit 0, 1748 passed, 2 FastMCPDeprecationWarning warnings, pytest duration 508.65s (shell 510s).
- `uv run ruff check .`: exit 1, duration <1s; I001 unsorted imports in `src/harpia/engine/use_cases/model_configuration.py`.
- `uv run mypy`: exit 0, duration 2s, 128 source files, no issues.
- `git diff --check`: exit 0, duration <1s.
- Review launch blocked: task-declared lint verification failed. Operator disposition requested for the import-order correction. Any application/test change invalidates suite evidence and requires a fresh architect-owned full suite before review.

## Operator-directed formatting correction
Operator explicitly directed architect to fix the Ruff formatting issue directly and continue. Override scope: architect reordered imports in `src/harpia/engine/use_cases/model_configuration.py`; no implementer delegation or separate focused TDD loop for this formatting-only correction. Prior full-suite evidence invalidated by application-file change; architect reruns the full suite and checks before review.

## Post-correction architect hard gate
Application/test files frozen after passing checks. `uv run pytest`: exit 0, 1748 passed, 2 FastMCPDeprecationWarning warnings, 514.67s pytest / 516s shell. `uv run ruff check .`: exit 0, <1s. `uv run mypy`: exit 0, 1s, 128 source files. `git diff --check`: exit 0, <1s. Existing FastMCP inputSchema/outputSchema warnings remain. No direct undecided MCP-specific test was reported.

## Reviewer model resolution and launch blocker
Live `resolve_reviewer_models` returned OpenCode, distinct semantics, no materialized drift: reviewer requested `mimo/mimo-v2.6-pro` from installation (matched); reviewer-2 requested `openai/gpt-5.6-luna` from installation (matched). Neither model is attested by a launched session. The subagent tool requires an explicit user request for any model parameter, whereas canonical review requires passing these resolved models explicitly. Operator must explicitly request these assignments to proceed without violating the tool restriction. No reviewer has been launched; no cross-family diversity claim is supported.

Operator explicitly requested the two live-resolved model assignments. Launched independent `reviewer` session ses_d7a4684ccffeoe6wpjK51VZMl5 requesting `mimo/mimo-v2.6-pro` and `reviewer-2` session ses_d7a4684beffeZU830BGmqZvJG6 requesting `openai/gpt-5.6-luna`. Launch receipts do not attest actual models; distinct requested assignments are not evidence of cross-family diversity. Both instructed on independent one-batch MCP submission, no peer reports, and no suite rerun.

## Review submission status
`reviewer-2` initial submission failed due to task acceptance-section recognition; after operator-authorized task-body clarification, retry returned outcome `created`, status `human_review_required`, one finding, sha256 `873159bdcfdf712eefff5a07cce465fcc7efe36e4b80f5c9ee29725271585fe9`. `reviewer` initial session ended with harness error: response still truncated after two output token limit continuations; no submission receipt was provided. Relaunching the same declared participant independently; no model attestation is available.

## Independent reviews and advisory
Relaunched reviewer receipt created, SHA256 e2848a670de6e7fe970bce180a270e28126a2c734c3049fae868c6c0e089e1f5, two findings; reviewer-2 receipt created, SHA256 873159bdcfdf712eefff5a07cce465fcc7efe36e4b80f5c9ee29725271585fe9, one finding. Model assignments requested but unattested. resume_findings returned both. Each finding's System One disposition human_review_required, no triage tags or alerts, diagnostic review_context_unavailable.
Canonical advisory `harpia_review_findings` called on consolidated structured front-matter fields: overall human_review_required; all three findings human_review_required, diagnostics finding_malformed, no alerts, model null. Input was not accepted as analyzable; no successful advisory review claimed. No automatic correction or promotion. Operator disposition pending.

## Operator disposition
Operator approved promotion as-is and declared the test issue non-blocking (2026-12-17). No finding was corrected. Residuals include no direct undecided MCP-specific test, shared MCP unavailable message, ambiguous models-show informational-finding criterion, and shared validator wording; advisory finding_malformed remains unresolved. Optional gates remained bypassed. Final context handoff and promotion receipt pending.

## Final context handoff
Context reviewer updated `.harpia/context/current_state.md` and `.harpia/context/decisions.md`; architect inspected their diff against the frozen implementation and operator disposition. `git diff --check -- .harpia/context`: exit 0. No application or test changes were made after the full suite. Context accurately retains unresolved residuals and no claim of corrected findings; promotion receipt pending.
