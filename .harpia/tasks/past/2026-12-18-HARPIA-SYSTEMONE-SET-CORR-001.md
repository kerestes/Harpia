---
signature_version: 2
task_id: HARPIA-SYSTEMONE-SET-CORR-001
kind: corrective
status: promoted
date: '2026-12-18'
module: engine, cli, install, config
objective: Correct accepted System One set review findings across provider behavior,
  CLI, credentials, recovery, and regression evidence.
scope_summary: One correction-only task grouped by logical axes; preserve installer
  semantics and MCP contracts; resolve High, Medium and Low findings with duplicates
  consolidated.
keywords:
- cli
- corrective
- credentials
- onboarding
- system-one
origin_task: .harpia/tasks/past/2026-12-17-HARPIA-SYSTEMONE-SET-002.md
replacement_task: null
accepted_findings:
- auth-set-002-001
- cli-002-001
- cli-002-002
- cli-002-003
- cli-002-004
- cli-002-005
- qa-01
- qa-02
- qa-03
- qa-04
- qa-05
- r1-ollaya-explicit-model-substituted-empty-tags
- r2-credential-compensation-recovery-untested
- r2-sys1-001
- r2-sys1-002
- r3-stale-undecided-hint-claims-command-unavailable
result_summary: Corrected accepted System One findings; operator approved as-is with
  unresolved interrupt publication risk, noninteractive Jev CLI limitation and recovery-test
  assertion weakness; rejected redundant confirmation for explicit model.
verification_summary: Architect suite 1804 passed with two deprecation warnings; ruff,
  mypy and diff checks passed; two independent review receipts and three optional
  gates; models unattested; final context reviewed.
source_path: .harpia/tasks/future/install-init-redesign/002-system-one-set-correction.md
---

# Corrective task: System One set findings by logical axis

## Objective and lineage
Correction-only task for accepted High, Medium and Low findings from archived `.harpia/tasks/past/2026-12-17-HARPIA-SYSTEMONE-SET-002.md`, whose reports are in `.harpia/tasks/past/findings/HARPIA-SYSTEMONE-SET-002/`. The predecessor was deprecated by promote_task outcome created, status deprecated. Operator authorized a single corrective task organized into axes; do not implement two Informational findings AUTH-SET-002-002 and R4-credential-flag-accepted-beyond-enumerated-combinations. Accepted ids are normalized by sign_task; original identifiers and severity remain in archived reports. Implementer: backend-developer.

## Accepted findings and logical axes
- Ollaya explicit requested model: QA-01 and duplicate R1-ollaya-explicit-model-substituted-empty-tags. Honor exactly the requested model or fail without saving; preserve install/download explicit authorization and existing installer contracts.
- Jev nonterminal use: R2-SYS1-001. Distinguish genuinely required interaction and explicit provider selection; preserve operator's requirement to validate stored credential and obtain explicit consent for replacement. Do not invent silent replacement.
- CLI, usability and stale diagnostics: CLI-002-001, CLI-002-002, CLI-002-003, QA-02 and duplicates R3-stale-undecided-hint-claims-command-unavailable and R2-SYS1-002, CLI-002-004, CLI-002-005. Include global_config.py to update stale hint; do not expose secrets when reporting bad input. Do not introduce unrelated CLI-wide changes.
- Secrets and recovery: AUTH-SET-002-001, QA-04 and duplicate R2-credential-compensation-recovery-untested. Avoid secret repr exposure and exercise config/secret commit, compensation, and incomplete rollback with synthetic credentials; do not claim cross-storage atomicity.
- Regression evidence: QA-03 and QA-05. Make authorization test fakes fail on unscripted answers and add denied install/download, negative paths, and idempotency tests as applicable.

## Permitted files
- src/harpia/engine/use_cases/set_system_one.py
- src/harpia/adapters/cli/commands/system_one.py
- src/harpia/install/onboarding.py only if needed while preserving existing installer callers
- src/harpia/config/global_config.py
- src/harpia/secret_store.py
- src/harpia/engine/requests.py and src/harpia/engine/dispatcher.py only if needed to correct accepted findings
- relevant focused tests under tests/
No other files without explicit operator approval. Do not change MCP, init, project schema, provider inventory, or unrelated features. A correction cannot claim an accepted finding was resolved merely by changing test names.

## Acceptance criteria
- The explicit Ollaya model is never silently replaced by a different model in empty-catalog or post-install branches; tests cover both and preserve explicit install/download authorization and existing installer behavior.
- Jev explicit provider+model with existing valid credential is usable through a nonterminal interaction contract as allowed by approved authorization semantics; any truly missing required confirmation fails explicitly rather than silently confirming.
- Invalid CLI combinations have documented, consistent exit behavior; closed input reports interaction/cancellation; repeated conflicting flags are handled explicitly and tested; invalid interactive selection provides useful safe guidance or retry without leaking input.
- `models show`, `status`, and `doctor` point to the now-available `harpia systemone set`, with focused tests updated.
- Deferred secret handle representations do not expose current or previous secrets; focused tests cover publication/config failure, successful compensation, and explicitly reported incomplete rollback, without logging credentials.
- Test interactions cannot silently approve exhausted scripts; negative authorization, selected provider/model failure paths, and repeat-run tests are deterministic.
- No unintended credential, config, or external effects on failed operations; explicitly authorized external install/download effects are not falsely represented as reversible. Preserve existing MCP contracts and global one-provider model.
- Architect full suite passes after implementation before review; scoped tests, Ruff, mypy and diff checks reported.

## Verification
Implementer focused: `uv run pytest tests/test_system_one_set.py tests/test_install_onboarding.py tests/test_install_mcp_resilience.py tests/test_install_real.py tests/test_jev_decider.py tests/test_ollaya_decider.py tests/test_secret_store.py tests/test_cli_models.py tests/test_cli.py tests/test_cli_diagnostics.py tests/test_diagnostics.py`; no full suite. Architect hard gate `uv run pytest` once after perimeter completion and before review, then `uv run ruff check .`, `uv run mypy`, `git diff --check`. Any later application/test change invalidates suite and requires full rerun.

## Gate selection and reviews
Pending automatic gate selection. Original operator choice of gates applied to predecessor, not automatically to this correction. Independent reviewer and reviewer-2 and final context-reviewer remain required.

## Lifecycle events
```yaml
- type: corrective-cycle
  root_task_id: HARPIA-SYSTEMONE-SET-002
  origin_task: .harpia/tasks/past/2026-12-17-HARPIA-SYSTEMONE-SET-002.md
  accepted_findings:
    - QA-01
    - R1-ollaya-explicit-model-substituted-empty-tags
    - CLI-002-001
    - CLI-002-002
    - CLI-002-003
    - QA-02
    - QA-03
    - QA-04
    - R2-credential-compensation-recovery-untested
    - R2-SYS1-001
    - AUTH-SET-002-001
    - CLI-002-004
    - CLI-002-005
    - QA-05
    - R3-stale-undecided-hint-claims-command-unavailable
    - R2-SYS1-002
```

## Gate selection receipt
Status selected. Yes: mcp-protocol-reviewer, qa-regression-reviewer, auth-and-secrets-reviewer, cli-reviewer, filesystem-reviewer, security-reviewer. No: http-api-reviewer, screen-design-reviewer, system-design-reviewer, performance-reviewer, concurrency-reviewer, observability-reviewer. Unclear: none. Six suggested; operator choice of all or subset pending before implementation delegation.

Operator decision 2026-12-18: use the same optional gates as predecessor: cli-reviewer, qa-regression-reviewer, auth-and-secrets-reviewer. Suggested mcp-protocol-reviewer, filesystem-reviewer and security-reviewer are bypassed for this corrective task, not passing evidence. Independent reviewer pair and final context reviewer remain required.

```yaml
- type: operator-bypass
  authorized_at: "2026-12-18"
  authorized_by: operator
  scope: "Suggested optional gates not selected for corrective task"
  skipped_stages:
    - mcp-protocol-reviewer
    - filesystem-reviewer
    - security-reviewer
  reason: "Operator selected same CLI, QA regression, and authentication/secrets gates as predecessor."
```

## Implementation evidence and architect hard gate
Implementer reported TDD and final exact focused command in Verification: exit 0, 388 passed, isolated HOME/XDG. Scoped ruff and `uv run mypy` and `git diff --check` reported exit 0. Architect inspected current changes including global config rollback-byte support and secret repr, and confirms original task application changes are retained. Application/test files frozen pending hard gate and review.

Architect hard gate completed: `uv run pytest` exit 0, 1804 passed, 2 FastMCPDeprecationWarning warnings, 505.45s (506s shell). `uv run ruff check .` exit 0; `uv run mypy` exit 0, 130 files; `git diff --check` exit 0. No application/test changes permitted after pass absent fresh full-suite run. Selected gates cli-reviewer, qa-regression-reviewer, auth-and-secrets-reviewer; other suggested gates bypassed by operator.

Live reviewer resolution: distinct installation slots; reviewer `mimo/mimo-v2.6-pro`, reviewer-2 `openai/gpt-5.6-luna`, both matched and no drift. Same explicit operator-requested assignments as earlier in this session. Launch model identity remains unattested; no cross-family diversity claim is supported.

Launched independent reviewer ses_d781ddde1ffeeYZ67auaxaUX7h (requested mimo/mimo-v2.6-pro), reviewer-2 ses_d781ddddaffevrM9nmKUEnxp2n (requested openai/gpt-5.6-luna), CLI gate ses_d781dddcdffet6GLYle441q7Du, QA gate ses_d781dddc2ffemxJhXX5ovkdaPZ, auth/secrets gate ses_d781ddda8ffezdvhmxtG44pjub. No launch model identity attestation. All instructed not to read current peer reports before submission and not to rerun repository suite.

## Corrective reviews and advisory
Five participant receipts present via resume_findings: reviewer 3b5a30bb8aa4d60efa15d49b2086a9a37c3ddc694ebf3f14a5e0565b15987244; reviewer-2 80ee0487ed73e901cf3a9de7f2b78c89b97f9a63ffb8077e54495fdc5ecd58a6; CLI 5dd21ac13a5588b272cee43d8f4aae9c361ca2821339a6f822c14ad628c253be; QA 78454aa85f77555d7865de07061e42acd3f070ade642fa61d177b9a19ea43cd4; auth 04e66583f0b48f987d0017b4e382c1a17d12f88cee28f39ea567a9b1a65a7cd5. Advisory harpia_review_findings called on seven structured findings ordered by severity: overall and each human_review_required, all diagnostics review_context_unavailable, zero alerts, no automatic correction or promotion. Operator disposition pending.

Perimeter observation: src/harpia/adapters/cli/app.py was changed in the predecessor, before corrective task activation (predecessor implementation report and pre-correction git status); its presence in combined working-tree diff is not evidence this correction modified it. Context current_state.md, decisions.md, modules.md were changed by the authorized final context reviewer handoff for predecessor before deprecation; architect reviewed the diff and recorded this in archived predecessor. These changes remain uncommitted in the combined tree. Reviewer-2 whitelist claim remains an observation with attribution, not an automatically accepted deviation.

## Operator final disposition 2026-12-18
Operator approved promotion as-is after considering current findings. Reject reviewer-2-systemone-explicit-model-auth-001: explicit `--model <id>` already expresses selection; separate authorization still applies to Ollaya installation/download. Accept unresolved residual QA-CORR-001 (interrupt during credential publication may leave changed config with inaccurate cancellation notice), CLI-CORR-001 and AUTH-CORR-001 (duplicate, noninteractive CLI Jev selection unsupported), and corr-recovery-tests-accept-incomplete-class-on-compensated-paths (test assertion weakness). Earlier plan to correct these was superseded by explicit promotion decision; no such fixes were made. reviewer-2-systemone-scope-whitelist-001 is not confirmed as corrective change; predecessor app.py change remains in combined uncommitted diff. corr-perimeter-context-edits-and-combined-tree informational and recorded. Operator did not authorize another corrective cycle. Final context handoff and promotion receipt pending.

## Final context handoff
Context reviewer updated `.harpia/context/current_state.md`, `decisions.md`, and `modules.md`; architect reviewed the final diff against frozen implementation and operator disposition. Architect ran `git diff --check -- .harpia/context`: exit 0. No application/test change after suite. Context preserves interruption risk, noninteractive Jev limitation, test weakness and rejection of redundant explicit-model confirmation. Promotion receipt pending.
