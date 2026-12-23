---
signature_version: 2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
kind: corrective
status: promoted
date: '2026-12-23'
module: cli
objective: Make all reachable install and update user-facing writes safe against strict
  terminal encodings.
scope_summary: Comprehensive encoding-safe output for TTY/non-TTY, prompts, failure
  and post-success reporting, continuation child process, and shared installer helpers.
keywords:
- cli
- encoding
- installation
- regression
- terminal
- update
origin_task: .harpia/tasks/past/2026-12-23-HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002.md
replacement_task: null
accepted_findings:
- corr-encoding-guard-residual-unsafe-writes-001
- corr002-installer-main-unguarded-postsuccess-and-failure-prints
- corr002-updater-main-unguarded-postsuccess-warning-print
- r2-corr-encoding-no-compatible-001
result_summary: 'Promoted with operator-approved accepted residual findings: ConsolePrompt
  strict-stdin decode, non-TTY installer progress, test-strength gaps, and dry-run/uninstaller
  scope exclusions.'
verification_summary: 'Architect complete suite uv run pytest -q exit 0: 2101 passed,
  2 FastMCP deprecation warnings; focused perimeter 308 passed; ruff and mypy passed;
  independent reviews and final context handoff completed.'
source_path: null
---

# Comprehensive encoding-safe output

## Plan objectives

- OBJ-001: Make every reachable install/update user-facing write safe against strict or incompatible terminal encodings, preserving content where possible.
- OBJ-002: Add entrypoint regressions proving each class of write cannot raise UnicodeEncodeError or break the intended exit contract.

## Accepted findings

High `r2-corr-encoding-no-compatible-001`; Medium `corr-encoding-guard-residual-unsafe-writes-001` and `corr002-installer-main-unguarded-postsuccess-and-failure-prints`; Low `corr002-updater-main-unguarded-postsuccess-warning-print`. Header normalizes IDs to lowercase. Prompt-boundary future risk and startup-log observation remain out of scope except prompt encoding writes.

## Required coverage

Use one shared safe-write helper for stdout and stderr, with ASCII replacement and safe omission only on second failure. Cover:

- TTY and non-TTY `_print_progress`/`_progress`/`_stage_progress`, banner, activity.
- Installer/updater failure, success, warnings, conflicts, registrations, result paths, tags.
- ConsolePrompt confirm/choose/text writes and prompts.
- `_render_pull_output`, onboarding endpoint prints, model progress.
- Continuation child-process diagnostics and JSON protocol writes, including verify_managed_runtime if reachable or tested.
- Staging package-check helper if present; do not expand to unreachable dead code unless safe writer is trivial and testable.
- Subprocess output decoding remains separate; do not mask security or lifecycle errors.

Preserve streams, return codes, non-TTY silence, TTY banner/activity, dry-run, JSON, --version, prompts, security, recovery. Do not change remote-install.sh, logging handler architecture, uninstaller, or MCP.

## Permitted files

`src/harpia/install/terminal_progress.py`, `installer.py`, `updater.py`, `continuation.py`, `staging.py`, `onboarding.py`, `managed_session.py` only as strictly needed for reachable encoding writes. Tests: `test_install_terminal_progress.py`, `test_install_lifecycle_stage1_stage2.py`, `test_install_update.py`, `test_install_update_stable.py`, `test_install_script.py`, `test_remote_installation.py`, `test_install_simplified.py`, `test_install_onboarding.py`, `test_install_mcp_resilience.py` if needed. Final context-reviewer may edit `.harpia/context/**`.

## Acceptance criteria

- Strict ASCII TTY/non-TTY streams do not raise UnicodeEncodeError from any covered write; non-ASCII content is ASCII-replaced or safely omitted, with capable streams unchanged.
- No-compatible-harness installer returns 1 with safe failure reporting; non-ASCII warning/success output returns 0 after completion; non-TTY incompatible diagnostic does not abort otherwise valid install.
- Prompt writes and model-output streaming are safe; continuation child diagnostics/protocol output are safe.
- Existing behavior, streams, codes, security and recovery preserved. Focused tests and architect complete suite pass.

## Verification ownership

Implementer focused perimeter: `uv run pytest -q tests/test_install_terminal_progress.py tests/test_install_script.py tests/test_remote_installation.py tests/test_install_update.py tests/test_install_update_stable.py tests/test_install_simplified.py tests/test_install_lifecycle_stage1_stage2.py tests/test_install_onboarding.py tests/test_install_mcp_resilience.py`; `uv run ruff check .`; `uv run mypy`. No complete suite by implementer. Architect owns `uv run pytest -q` after implementation and before review; prior suite invalid for corrected code. Freeze after pass.

## Gate/model override

Operator waived `select_gates`. Reuse `cli-reviewer` and `qa-regression-reviewer`. Requested models: reviewer `mimo/mimo-v2.6-pro`, reviewer-2 `openai/gpt-5.6-luna`, qa-regression-reviewer `openai/gpt-5.6-luna`; cli-reviewer harness default. Requested, not attested; no cross-family claim.

## Implementation evidence — CORR-003, 2026-12-23

Implementer reports shared `write_safe_text`/`safe_print`, routing in installer, updater, continuation, staging, onboarding, managed-session and TerminalProgress. Focused perimeter 308 passed; ruff exit 0; mypy exit 0 (139 files). Architect grep confirmed no bare `print` remains in permitted production files except child-process code strings in staging and explicitly excluded dry-run/uninstaller. Triage assessed but objectives partial_or_unclear; advisory only, not proof. Limitations: logging handler architecture unchanged; dry-run and uninstaller excluded.

## Architect complete-suite hard gate — CORR-003, 2026-12-23

`uv run pytest -q` exit 0: 2101 passed, 2 FastMCP deprecation warnings; pytest 1124.44 s, wall 1125.88 s. No skips reported. Application/tests frozen. Gate selection waived by operator; reuse cli-reviewer and qa-regression-reviewer. Requested models recorded in task body.

Review launch: reviewer ses_d5d71a2aeffeyelS4QibJlHPLW requested mimo/mimo-v2.6-pro; reviewer-2 ses_d5d71a290ffeklVhPdCK874aVy requested openai/gpt-5.6-luna; cli-reviewer ses_d5d71a2a2ffexD6nUzP7bkcdLz default; qa-regression-reviewer ses_d5d71a27affeIbmW4t1K53CU91 requested openai/gpt-5.6-luna. Harness returned session IDs without model attestation; requested only, no cross-family claim.

## Review consolidation — CORR-003, 2026-12-23

All participants submitted receipts: cli-reviewer 1, reviewer 5, reviewer-2 1, qa-regression-reviewer 1. Severity order: Medium `corr003-console-prompt-strict-stdin-unicode-decode` (input decoding); Medium `r2-corr003-nontty-installer-progress-001` (non-TTY progress still emitted). Low test-strength findings: `QA-CORR003-PUBLIC-NONCOMPATIBLE-COVERAGE-001`, `corr003-test-omission-contract-unasserted`, `corr003-test-onboarding-print-fixture-ascii-only`, `corr003-test-acceptance-scenarios-indirect-evidence`, `corr003-scope-startup-log-emission-moved`. Informational `corr003-info-dry-run-uninstaller-unguarded-writes` (excluded dry-run/uninstaller, wording conflict). Accepted encoding writes were traced as fixed; residual findings are decode, non-TTY silence, and evidence strength, plus scope/wording.

Participant System One: CLI and QA `human_review_required`/`consistent`; reviewer lows `consistent` except indirect evidence `human_review_required` and dry-run `flagged` triage needs_attention; reviewer-2 Medium `consistent`. Canonical advisory aggregate `alert_detected`: ConsolePrompt `no_suspicion_detected`; QA coverage `no_suspicion_detected`; omission/onboarding `no_suspicion_detected`; indirect evidence `human_review_required`; startup-log `alert_detected` alerts scope/criterion mismatch; dry-run `human_review_required` criterion mismatch; non-TTY progress `human_review_required`. Advisory only, not disposition. Await operator decision; no correction or promotion.

## Operator promotion disposition — 2026-12-23

Operator approves promotion with accepted residual findings. Medium ConsolePrompt strict-stdin decode and non-TTY installer progress are accepted as residual risks, not corrected; Low test-strength and Informational dry-run/uninstaller scope findings are accepted residuals. No correction cycle requested. Final context handoff required before promotion.

## Final context handoff — CORR-003, 2026-12-23

Context-reviewer updated only `.harpia/context/current_state.md`, `decisions.md`, `design.md`, and `modules.md` to record comprehensive safe-write routing, verification evidence, and accepted residuals. Architect inspected diffs; `git diff --check -- .harpia/context/` exit 0. No suite rerun; promotion not claimed by handoff. Handoff complete.
