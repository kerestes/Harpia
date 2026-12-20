---
signature_version: 2
task_id: HARPIA-SYSTEMONE-SET-002
kind: standard
status: deprecated
date: '2026-12-17'
module: engine, cli, install
objective: Implement reusable global System One onboarding and the systemone set CLI
  with safe credential and model updates.
scope_summary: One global provider and model; preserve installer semantics and MCP
  contracts; support provider, model and credential updates with safe verification.
keywords:
- cli
- config
- credentials
- onboarding
- system-one
origin_task: null
replacement_task: HARPIA-SYSTEMONE-SET-CORR-001
accepted_findings: []
result_summary: Operator requested one corrective task by logical axes for all High,
  Medium and Low findings with duplicates consolidated; two informational observations
  deferred; findings remain uncorrected.
verification_summary: 1767 tests passed with two warnings; ruff, mypy, diff checks
  passed; five participant reports; initial reviewer isolation imperfect; final context
  reviewed and validated; selected optional gates completed.
source_path: .harpia/tasks/future/install-init-redesign/002-system-one-set-command.md
---

# Task: Global System One set command

## Objective and approved decisions
Implement the approved simple plan from future card 002. System One is one global provider and one active model, no local selection, provider catalog, multiple models, or `--global` flag. Implementer: backend-developer, selected by operator. Extract reusable provider onboarding and interaction boundary; preserve current installer behavior until card 004. No init changes until card 005. Do not modify MCP contracts or implement cross-process cache invalidation; warn successful changes may require MCP session restart.

## Commands and behavior
- `harpia systemone set`: full interactive provider selection and onboarding.
- `--provider ollaya|jev|none`: start at selected provider; `none` writes null endpoint/model/auth and unknown target. `none` plus model or credential is invalid.
- `--model <id>` alone: update only model for current provider; retain unrelated configuration. Fail for none or undecided. Validate discovered model and typed liveness before saving.
- `--provider <ollaya|jev> --model <id>`: validate discovery and typed verification before saving.
- `--credential`: boolean prompt for protected secret input, never argv secret; alone only for active Jev, optionally combined with `--provider jev`; reject other providers. Confirm replacement and verify new credential before publication. Preserve old secret on failure; do not implicitly delete it on switching providers.
- Jev provider selection checks for existing credential; if absent say so and request it; on explicit authentication rejection say invalid and request replacement. Transport/service failures are not labeled invalid credentials and do not prompt replacement as a remedy.
- Ollaya selection probes localhost; when available ask use local or another endpoint; otherwise ask authorize local install or use another endpoint. Preserve existing explicit install/download authorizations and typed verification behavior.
- Missing required interaction with no terminal/interaction fails explicitly, no default selection. Cancellation, invalid combinations, and verification failures do not persist configuration or secrets; separately authorized installation/download external effects cannot be assumed reversible.

## Permitted files
- src/harpia/engine/requests.py and src/harpia/engine/dispatcher.py
- new System One use-case module(s) in src/harpia/engine/use_cases/
- src/harpia/adapters/cli/app.py and new System One CLI module(s) under src/harpia/adapters/cli/commands/
- src/harpia/install/onboarding.py; existing installer collaborator files src/harpia/install/installer.py, src/harpia/install/managed_session.py, src/harpia/install/contracts.py only as strictly needed to extract/reuse onboarding without installer behavior change
- src/harpia/secret_store.py only as needed to reuse safe deferred publication/compensation, no storage semantics regression
- relevant focused tests under tests/
No other files without prior operator approval. Do not edit project config, MCP adapters, init, documentation, or application files outside whitelist. Installer flow changes excluded; API-compatible extraction only.

## Acceptance criteria
- `systemone set` supports full flow and the explicit provider, model, and credential modes and combinations above; no multi-provider/multi-model/local selection.
- Both providers discover and verify selected models before configuration writes; existing provider and unrelated global fields remain unchanged when changing only model.
- Jev absent and invalid credential cases prompt as directed; network/other provider failures remain distinct. Credentials never appear in arguments, config, output, or logs. Credential replacement is confirmed and validated before publication; failure preserves or explicitly reports incomplete recovery.
- Ollaya probes localhost and offers the approved choices; explicit authorization remains required for install and downloads; unavailable alternates retain current behavior.
- None, undecided, invalid combinations and missing interaction fail or succeed as specified; failed or cancelled flow has no config/secret writes except explicitly reported incomplete recovery. Do not assert rollback of authorized external installs/downloads.
- Global config retains schema v1, harness and unrelated fields; existing installer behavior and model show read-only semantics remain intact. Global changes communicate possible MCP restart; MCP tool contracts and init remain unchanged.
- Use case is callable with nonterminal interaction and no subprocess needed for orchestration; existing explicitly authorized Ollaya installation may use its established subprocess path.
- Focused tests and architect-owned full suite pass; ruff, mypy and diff checks pass or limitations reported.

## Verification
Implementer focused perimeter: `uv run pytest tests/test_install_onboarding.py tests/test_install_mcp_resilience.py tests/test_install_real.py tests/test_jev_decider.py tests/test_ollaya_decider.py tests/test_secret_store.py tests/test_cli_models.py tests/test_cli.py` plus any new focused system-one tests by exact path, explicitly report commands and results. Do not run full suite.
Architect suite hard gate: `uv run pytest` exactly once after implementation, before review; repeat after any application/test modification. Additional checks `uv run ruff check .`, `uv run mypy`, `git diff --check`. Record exit codes, durations, warnings, and limitations.

## Risk and review
Credential publication and config write are not one atomic transaction; test recovery and incomplete rollback. Guard against exposed secrets, provider transport failures misclassified as invalid credentials, existing installer compatibility, process-scoped stale MCP cache, and no-interaction effects. Gate selection pending. Required independent reviewers reviewer and reviewer-2 and final context-reviewer; reviewers must not run repository suite or read peer reports before submission.

## Gate selection result
Selector status selected; yes: mcp-protocol-reviewer, system-design-reviewer, qa-regression-reviewer, auth-and-secrets-reviewer, cli-reviewer, filesystem-reviewer, security-reviewer. No: http-api-reviewer, screen-design-reviewer, performance-reviewer, concurrency-reviewer, observability-reviewer. Unclear: none. Seven suggested gates; operator selection pending per two-gate rule. No implementation delegation before operator choice.

Operator decision 2026-12-17: launch optional gates `cli-reviewer`, `qa-regression-reviewer`, and `auth-and-secrets-reviewer`; exclude suggested `mcp-protocol-reviewer`, `system-design-reviewer`, `filesystem-reviewer`, `security-reviewer`. Two independent reviewers and final context handoff remain required. Skipped specialized gate reviews are not passing evidence.

## Lifecycle events
```yaml
- type: operator-bypass
  authorized_at: "2026-12-17"
  authorized_by: operator
  scope: "Suggested optional gates not selected for task 002"
  skipped_stages:
    - mcp-protocol-reviewer
    - system-design-reviewer
    - filesystem-reviewer
    - security-reviewer
  reason: "Operator selected CLI, QA regression, and authentication/secrets gates."
```

## Architect inspection and verification
Implementer reported zero changed installer files, focused new tests 19 passed, perimeter 315 passed before final rename-only refactor, and scoped ruff/mypy/diff checks passed. Architect inspected the new use case, CLI and tests. Known pre-review limitation: task-001 undecided hint in global_config.py still describes `harpia systemone set` as not yet available; global_config.py is outside this task whitelist, so no unilateral edit was made. Application/test files frozen for architect-owned suite.

## Architect hard gate
After implementation freeze: `uv run pytest` exit 0, 1767 passed, 2 pre-existing FastMCPDeprecationWarning warnings, 520.29s pytest (shell 510s reported by harness granularity). `uv run ruff check .` exit 0. `uv run mypy` exit 0, 130 files. `git diff --check` exit 0. Implementer perimeter was reported 315 passed before rename-only refactor and 19 new focused tests after. Known stale undecided hint in global_config.py remains outside whitelist and is to be treated as an explicit limitation/finding, not silently corrected.

Live resolver returned distinct installation assignments, both matched and no drift: reviewer `mimo/mimo-v2.6-pro`, reviewer-2 `openai/gpt-5.6-luna`. These are the exact operator-requested assignments already known in this session; requested values will be passed explicitly and remain unattested unless launch receipts attest them. No cross-family claim is made from launch parameters.

Launched independent reviewers ses_d79bb66efffellvZpx5qd3N6Co (`reviewer`, requested `mimo/mimo-v2.6-pro`) and ses_d79bb66ecffewMbHdg1h2ONyy4 (`reviewer-2`, requested `openai/gpt-5.6-luna`), plus selected optional gates cli-reviewer ses_d79bb66ebffe7qZRn4I7BkGdTs, qa-regression-reviewer ses_d79bb66eaffeQnJJi4CY8YXoiJ, auth-and-secrets-reviewer ses_d79bb66e4ffeWWcUeFJT6we0kw. Each was instructed to submit independently through participant MCP and not read peers or rerun suite. Requested reviewer models are unattested by the launch tool.

Initial reviewer-2 session ses_d79bb66ecffewMbHdg1h2ONyy4 ended with usage limit before submission. Relaunched same declared participant as ses_d79bb5316ffeaSpV4dD7DLstWg requesting `openai/gpt-5.6-luna`; no model attestation.

Relaunched reviewer-2 ses_d79bb5316ffeaSpV4dD7DLstWg also ended immediately with usage limit and produced no submission. No substitute model was silently used. Reviewer-2 remains pending operator instruction or later relaunch under the requested assignment.

## Review participation status
`cli-reviewer`, `qa-regression-reviewer`, `auth-and-secrets-reviewer`, and `reviewer` each reported created participant submissions. Reviewer reports that repository-wide grep inadvertently surfaced excerpts from two peer report files before its submission; reviewer states it did not open them or use them. Initial-review isolation is therefore imperfect; no claim of fully isolated reviewer review. `reviewer-2` initial and same-model relaunch both ended with usage limit and no reported submission. Operator requested checking premature termination; no other participant reported token/usage failure. Reviewer-2 requires operator disposition for alternate model or later retry/bypass, with no model substitution without operator authorization.

## Consolidation and advisory
Operator-requested third reviewer-2 session ses_d784d0438ffeCGP6A1aPqmBVm0 succeeded: participant receipt created sha256 b958c62005143cf8b4c3e54c09d21e93ed459658133f4ac1a1bc4f96aeab2591, two findings. `resume_findings` returned five participant reports; initial reviewer isolation imperfect as recorded. Ordered consolidated advisory `harpia_review_findings` was called with content and structured fields; overall human_review_required, all 18 results human_review_required with `review_context_unavailable`; only CLI-002-003 alerts SCOPE_CLAIM_INCONSISTENCY and SOLUTION_SCOPE_EXPANSION. No automatic correction or promotion. Findings and operator disposition pending. Full suite remains passing for frozen implementation; supplemental reviewer probes do not replace suite.

## Corrective operator disposition 2026-12-18
Operator requested one correction task grouped by logical axes, accepting all High, Medium and Low findings with duplicates consolidated; Informational AUTH-SET-002-002 and R4-credential-flag-accepted-beyond-enumerated-combinations remain excluded and pending later disposition. Replacement: HARPIA-SYSTEMONE-SET-CORR-001. Planning artifact: `.harpia/tasks/future/install-init-redesign/002-system-one-set-correction.md`. Operator stated no finding was identified as overengineering or excessive defensive development; this is operator disposition, not a System One advisory status. Predecessor findings remain uncorrected pending the corrective cycle.

Final context-reviewer handoff for deprecation: updated `.harpia/context/current_state.md`, `modules.md`, and `decisions.md`; architect reviewed diff against current code and operator disposition. `git diff --check -- .harpia/context` exit 0. Findings remain unresolved; no application/test edits occurred after suite. Pending deprecated archive receipt.
