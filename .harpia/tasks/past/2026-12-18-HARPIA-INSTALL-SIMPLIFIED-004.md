---
signature_version: 2
task_id: HARPIA-INSTALL-SIMPLIFIED-004
kind: standard
status: deprecated
date: '2026-12-18'
module: install
objective: Simplify installation while preserving existing configuration and harness
  registration outcomes.
scope_summary: Remove installer System One and global model onboarding; preserve valid
  reinstall settings, retain multi-harness registration and align dry-run.
keywords:
- dry-run
- harness
- install
- reinstall
- undecided
origin_task: null
replacement_task: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
accepted_findings: []
result_summary: Simplified installation implemented and reviewed; deprecated in favor
  of a corrective cycle mainly for REV2-01 and other accepted findings.
verification_summary: Focused 297 passed; architect full suite exit 0 with 1743 passed,
  117 skipped, 2 warnings; Ruff and git diff pass; isolated dry-run pass; mypy exit
  1 with 22 errors, not waived.
source_path: .harpia/tasks/future/install-init-redesign/004-simplified-installation-flow.md
---

# Simplified installation flow

## Authorization and objective
Operator authorized the canonical cycle and superseded the future card's global harness selection and installer model prompts. New installation uses undecided System One, asks no provider or model questions, and preserves explicit configuration-write authorization. Preserve valid existing decider settings and global model preferences on reinstall through staging; invalid existing configuration must not be silently replaced. Global model preferences are configured through the models command, not installer.

## Acceptance criteria
- No provider onboarding, secrets access, provider service calls, model selection/download, GPU probes, or global model questions in install apply, including injected-collaborator paths. Remove installer-only obsolete code/options after verifying consumers; keep shared System One configuration functionality.
- Fresh config has provider undecided, null endpoint/model, unknown compute; reinstall preserves valid existing decider including timeouts and auth reference and model preferences. Preserve secret store; no credentials in process arguments, logs, or config. Invalid/unsafe prior configs fail without silently replacing them.
- Detect all supported harnesses; require at least one compatible harness and one completed owned MCP registration. Attempt all compatible harnesses, success with warning for partial failure. Persist detected, compatible and registered separately: e.g. compatible Codex and OpenCode, only OpenCode registered when Codex fails. Never misrepresent a failed MCP registration as harness absence. No global selection.
- Keep staging, rollback, launcher, authorization, registration and continuation safety, and validate fresh, reinstall, cancellation, failure, partial success. Update dry-run, remove obsolete provider/harness/model preview options and installer preference options with no remaining purpose. No network or host mutation in preview. Necessary behavior-facing documentation only.
- Card 005 owns selecting compatible project harness and warning when its MCP is not registered, and other downstream restoration; no init implementation here. No new harness reconciliation command, update redesign, schema migration, broader concurrency guarantees, or new providers. Existing known trail skips and mypy failures are not passing evidence.

## Permitted implementation files
- src/harpia/install/installer.py, contracts.py, continuation_state.py, finalization.py, staging.py, continuation.py, cli.py, flow.py, managed_session.py, onboarding.py (only where necessary to remove installer-only unused paths while preserving shared consumers), harness_detection.py, registration.py
- tests/test_install_real.py, tests/test_install_lifecycle_stage1_stage2.py, tests/test_harness_detection_install.py, tests/test_install_script.py, tests/test_install_flow.py, tests/test_install_onboarding.py, tests/test_install_mcp_resilience.py, and new focused tests/test_install_simplified.py
- README.md and documentation directly describing installation if needed; ask architect before editing other paths. Do not edit application or tests outside whitelist. Do not edit future cards.

## Verification ownership
Implementer focused: uv run pytest tests/test_install_simplified.py tests/test_install_real.py tests/test_install_lifecycle_stage1_stage2.py tests/test_harness_detection_install.py tests/test_install_script.py tests/test_install_flow.py tests/test_install_onboarding.py tests/test_install_mcp_resilience.py (create the new file). Run focused TDD as appropriate; no full suite.
Architect hard gate: uv run pytest (exactly once after implementation); separately uv run ruff check ., uv run mypy, git diff --check and isolated dry-run if safe. Record exit codes, warnings, skips and limitations; failures block review. Known historical 117 skips and 22 mypy errors are not fresh evidence.

## Agents and review
Implementer: backend-developer (registered project role and available harness agent; future card's python-implementer is not in project role inventory). Independent reviewers: reviewer and reviewer-2; optional gates selected by MCP before delegation; final context-reviewer before promotion. No agents may run full suite without architect authorization.

## Risks
Staging starts empty and swaps managed root; preserve validated old config before promotion, avoid exposing secrets. Existing loader, symlink, FIFO and concurrent mutation residuals remain; no new concurrency or durable transaction guarantees implied. Full init is broken during migration and is outside this task.

## Evidence and gate selection
Pending.

Gate selector receipt: status selected; yes: qa-regression-reviewer, cli-reviewer, filesystem-reviewer, security-reviewer; no: http-api-reviewer, mcp-protocol-reviewer, dba-reviewer, screen-design-reviewer, system-design-reviewer, auth-and-secrets-reviewer, performance-reviewer, concurrency-reviewer, observability-reviewer. Unclear: none. Selector reported operator_confirmation_required=false; architect's current two-gate rule requires operator choice because four are suggested. Operator choice: pending. No implementation delegated.
Operator choice: launch all four suggested optional gates (qa-regression-reviewer, cli-reviewer, filesystem-reviewer, security-reviewer); operator identified this as a critical area. Gates launch only after the architect-owned suite passes.

## Whitelist refinement
Architect authorizes tests/test_mcp_runtime_corrections.py solely to remove obsolete InstallRequest.model_preferences fixture use and verify affected behavior, within the operator-approved removal of obsolete installer options. Implementer may run uv run pytest tests/test_mcp_runtime_corrections.py as an additional focused test, isolated HOME/XDG; this is not the full suite.

## Architect verification in progress
Implementer reports isolated focused suite 297 passed, exit 0, including authorized extra test; simulated runner, not real install. Architect started exact full suite `uv run pytest` once; still running after 120 seconds, result pending. `uv run ruff check .`: exit 0, 0.05s. `uv run mypy`: exit 1, 1.43s, 22 errors in seven files, all related to removed HarnessSettings.name/constructor; context records 22 historical migration errors, no claim of fresh baseline equivalence. `git diff --check`: exit 0. No review launched.
Architect full-suite hard gate: `uv run pytest` exit 0, duration 437.63 s; 1743 passed, 117 skipped, two FastMCP deprecation warnings. Skips are not passing evidence. Isolated dry-run `HOME=<temporary> XDG_CONFIG_HOME=<temporary>/config XDG_DATA_HOME=<temporary>/data ./install.sh --dry-run` exit 0; no host mutation claimed, no live installation exercised. Application/test files frozen pending reviews. Mypy remains failing; not waived or reported passing.
Reviewer model resolution: distinct semantics; reviewer requested openai/gpt-5.6-luna source installation materialized matched; reviewer-2 requested mimo/mimo-v2.6-pro source installation materialized matched. Both assignments unattested. Harness tool policy forbids explicitly passing a model unless user explicitly requests a particular model; this conflicts with mandatory explicit reviewer launch parameters. No reviewer/gate launched; operator informed and explicit model request required, or an explicit reviewer bypass. No family-diversity claim.

## Reviewer launch disposition
Operator explicitly instructed: do not call reviewer; call reviewer-2 only. reviewer is recorded as operator-bypassed and skipped independent review; no pass claim. reviewer-2 remains pending its launch and MCP participant submission. The tool model restriction prevents passing the resolved model without an explicit user request for that particular model; launch will use harness default and record requested assignment separately as unattested/not attested by launch parameters. No cross-family claim.

### Participant submission repair
The first participant submissions were rejected under the generic signed-task message. Local diagnosis showed the signed header valid but load_review_task_context required a literal Acceptance criteria heading; body heading was Scope and acceptance. Architect renamed only that body heading; header unchanged. Failed participants must resubmit unchanged batches after other running participants finish.

## Post-review governance correction
After all launched reviewers/gates completed (reviewer explicitly operator-bypassed), at operator direction the architect edited only libraries/skills/task-authoring/SKILL.md to make literal ## Acceptance criteria mandatory and document the participant loader requirement. This does not change application/tests and no suite was rerun for this documentation/governance edit.
Participant submissions: reviewer-2, qa-regression-reviewer, cli-reviewer, filesystem-reviewer, security-reviewer persisted with created receipts; reviewer skipped by explicit operator instruction and is not claimed passed. Resume findings returned 10 findings ordered below.
Advisory harpia_review_findings returned status human_review_required; all 10 records diagnostic finding_malformed, no alerts/model/latency. This advisory outcome is recorded as a limitation only; it did not change severity, correct findings, or promote.

## Operator corrective disposition
Operator requested a corrective cycle, mainly REV2-01. Accepted for correction: CLI-004-001, QA-004-001, REV2-01, CLI-004-002, CLI-004-003, FS-004-001, QA-004-002. Not accepted into this corrective scope: REV2-02 and SEC-INSTALL-SIMPLIFIED-004-001 retained managed onboarding removal, and REV2-03 as a code fix; both remain recorded residuals. Corrective task: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001.
