---
signature_version: 2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
kind: standard
status: deprecated
date: '2026-12-22'
module: cli
objective: Show the approved Harpia banner and activity indicators for interactive
  installation and update.
scope_summary: TTY-only banner and indeterminate progress for install.sh --apply including
  remote invocation and harpia update; preserve noninteractive and lifecycle behavior.
keywords:
- banner
- cli
- installation
- progress
- update
origin_task: null
replacement_task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001
accepted_findings: []
result_summary: Deprecated on operator direction for corrective task prioritizing
  incompatible terminal encoding and requested test evidence; unresolved prompt and
  log observations remain outside correction.
verification_summary: 'Architect suite uv run pytest -q exit 0: 2084 passed, 2 deprecation
  warnings; independent reviews identified encoding issue and test evidence gaps;
  final context handoff reviewed.'
source_path: .harpia/tasks/future/cli-experience-evolution/005-branding-and-coverage-extension.md
---

# Interactive banner and activity indicators

## Plan objectives

- OBJ-001: Show the operator-approved HARPIA banner at the beginning of interactive install apply and update, with a compact narrow-terminal fallback.
- OBJ-002: Show indeterminate activity with current stage during lengthy interactive install apply and stable/dev update, including install apply invoked by the remote bootstrap.
- OBJ-003: Preserve noninteractive and lifecycle contracts, prompts, error diagnostics, recovery, and exit status.

## Decisions and scope

Operator approved the displayed HARPIA block-letter artwork and compact `────── HARPIA ──────` fallback, placed at the start of TTY installation and update; approved `install.sh --apply`, including invocation from remote install. Use a discreet indeterminate spinner and stage label without invented percentages. Existing remote bootstrap pre-download stages are not included; install apply reached by that bootstrap is included. Respect the real destination stream TTY; no banner, animations, control sequences, or styling for non-TTY output; keep existing noninteractive messages. Preserve --version, JSON, dry-run, prompts, signals, error reporting, existing effects and exit codes. Do not mask warnings or subprocess diagnostics. No changes to models show, dev setup, MCP, uninstaller or general presentation coverage.

Installer runs before third-party dependencies can be assumed installed: any shared bootstrap presentation helper must remain stdlib-only and not import CLI/Rich at bootstrap. Updater already has a progress callback but production does not connect it; installer/staging has existing progress callbacks. Ensure activity is stopped around prompts and ends for success, failure and interruption; no background activity persists. Avoid duplicate banners and avoid altering remote bootstrap signal forwarding. Preserve existing explicit security and recovery boundaries.

## Permitted files

- `src/harpia/install/installer.py`, `src/harpia/install/staging.py`, `src/harpia/install/updater.py` and new `src/harpia/install/terminal_progress.py` if needed.
- `src/harpia/adapters/cli/commands/install_lifecycle.py`, `install.sh` only if needed for the approved entrypoints.
- `tests/test_install_script.py`, `tests/test_remote_installation.py`, `tests/test_install_update.py`, `tests/test_install_update_stable.py`, `tests/test_install_simplified.py`, `tests/test_install_lifecycle_stage1_stage2.py`, and new `tests/test_install_terminal_progress.py`.
- Documentation `.harpia/context/design.md` only through final context handoff; task record append-only.

## Acceptance criteria

- In interactive output, the approved large HARPIA artwork appears once at the beginning of install apply and update; it falls back to the compact approved rendering on narrow terminals.
- TTY activity indicates ongoing work and stage for both install apply and update without percentage claims; it does not obstruct prompts, errors, warnings or recovery and is stopped on success, failure and interruption.
- Remote bootstrap invocation of install apply reaches the same behavior; no new animation or banner is present for non-TTY streams, FORCE_COLOR notwithstanding. Non-TTY existing output and semantics are preserved.
- `--version`, JSON, dry-run, exit statuses, prompts and installer/updater security, subprocess and rollback behavior remain unchanged.
- Focused behavioral tests cover TTY, non-TTY, narrow width, stage activity, errors and interruption, plus remote-invocation integration without live network or host installation. Tests exercise observable behavior rather than only mocks.
- The architect-owned complete suite passes; static checks pass or limitations are disclosed.

## Verification ownership

Implementer focused perimeter (not complete suite): `uv run pytest -q tests/test_install_terminal_progress.py tests/test_install_script.py tests/test_remote_installation.py tests/test_install_update.py tests/test_install_update_stable.py tests/test_install_simplified.py tests/test_install_lifecycle_stage1_stage2.py`; static checks `uv run ruff check .` and `uv run mypy`.
Architect hard gate after implementer evidence: `uv run pytest -q` exactly once before reviews; record command, exit, duration, warnings and limitations. Reviewers/gates do not run the suite by default. Application/test files freeze after suite passes; later changes invalidate the suite result.

## Roles and risks

Implementer: backend-developer. Independent reviews: reviewer and reviewer-2 after live model resolution. Optional gates selected by MCP before delegation; final context-reviewer handoff before promotion. Risks include bootstrap dependency availability, interference with terminal prompts, subprocess streams and signal handling, and remote pipeline TTY behavior. Stop for out-of-perimeter changes or unresolved decisions.

## Gate selection — 2026-12-22

`select_gates` returned selected: security-reviewer=yes, cli-reviewer=yes, qa-regression-reviewer=yes; system-design-reviewer=no, mcp-protocol-reviewer=no, filesystem-reviewer=no; no unclear gates. Suggested set: security-reviewer, cli-reviewer, qa-regression-reviewer. The receipt reported `operator_confirmation_required: false`; the architect's current two-gate rule requires an operator decision for more than two suggested gates. Awaiting operator choice; no implementer or review delegated.

Operator decision 2026-12-22: launch optional gates `cli-reviewer` and `qa-regression-reviewer`; `security-reviewer` suggested but not selected by operator. Selected set is limited to those two. Independent reviewer pair and final context handoff remain required.

## Approved large banner artwork — clarification 2026-12-22

The operator approved the following preview shown in the planning conversation; this is the exact intended artwork and spacing:

```text
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ██╗  ██╗ █████╗ ██████╗ ██████╗ ██╗ █████╗
  ██║  ██║██╔══██╗██╔══██╗██╔══██╗██║██╔══██╗
  ███████║███████║██████╔╝██████╔╝██║███████║
  ██╔══██║██╔══██║██╔══██╗██╔═══╝ ██║██╔══██║
  ██║  ██║██║  ██║██║  ██║██║     ██║██║  ██║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Implementer initial report: blocked because artwork was absent from task; no files changed and no tests or checks run. This clarification records the existing approval; no scope change.

## Implementation evidence and triage — 2026-12-22

Implementer reported focused perimeter command exit 0 (143 passed), `uv run ruff check .` exit 0, `uv run mypy` exit 0 (139 source files), and `git diff --check` exit 0. TDD report: update banner test failed first then passed. Remote integration reaches actual installer banner but stops before installation activity; interruption tested at helper boundary. Architect inspected the production diff, new helper and focused test files; non-TTY output uses existing paths and helper disables activity on non-TTY. Existing callbacks cover installer staging and update; stable update now reports its download stage. Review should examine observable periodic output and terminal/remote behavior; no live installation claimed.

`implementation_triage` status assessed: OBJ-001 reported_coverage, OBJ-002 partial_or_unclear, OBJ-003 partial_or_unclear; model jev-1.14.0, diagnostic null. This comparison concerns the unverified report only and is not proof; partial results correspond to the above remote activity and interruption evidence limitations and broader lifecycle compatibility requiring suite/review.

## Architect complete-suite hard gate — 2026-12-22

Command: `uv run pytest -q` (timed with `/usr/bin/time`). Exit 0; 2084 passed, 2 FastMCP deprecation warnings; pytest 2256.39 s, wall 2258.51 s. Warnings are deprecated `Tool.inputSchema` and `Tool.outputSchema` access in `tests/test_stack_integration_phase4.py`. No skips reported. This is the architect-owned complete suite; application and test files are now frozen. Remote installation with real network/host and end-to-end remote activity remain unverified.

## Reviewer model resolution and launch limitation

Live `resolve_reviewer_models` returned OpenCode, `shared` semantics, both slots `mimo/mimo-v2.6-pro`, source `project`, materialized `matched`, no drift. Requested assignment is shared, not cross-family diversity; attested model is unknown because no reviewer launched. The harness delegation tool permits setting `model` only when the user explicitly asks for a particular model. The canonical instruction requires explicitly passing resolved models when non-none, so review launch is paused pending an explicit operator request for the resolved model (and model-catalog availability verification); no reviews or gates have been launched.

Operator override 2026-12-22: launch reviewer with `mimo/mimo-v2.6-pro` and reviewer-2 with `openai/gpt-5.6-luna`, replacing the live resolver's shared project assignment for this review launch only; no project config was changed. Both were found active in the harness model catalog. These are requested assignments, not attested launched identities; no cross-family identity claim until attested. No review validation intentionally skipped.

Review launch: `reviewer` session ses_d6022b57effeNrJkc09j8V6YJz requested `mimo/mimo-v2.6-pro`; `reviewer-2` session ses_d6022b55cffeCUoxTnvNUNFc5E requested `openai/gpt-5.6-luna`. Harness returned session IDs but no model attestation; both identities are unattested and no cross-family diversity is claimed. Optional gates `cli-reviewer` session ses_d6022b50affe0xIPllsOWGAQkc and `qa-regression-reviewer` session ses_d6022b506ffeP6Qf2x1Xc6GZgB launched with harness defaults. Independent initial submissions required.

## Review consolidation and advisory — 2026-12-22

All four participants submitted created receipts. Ordered findings: Medium CLI-BANNER-001 (strict non-Unicode TTY crash); Medium QA-BANNER-001 (remote activity evidence gap); Medium QA-BANNER-002 (lifecycle interruption evidence gap); Low QA-BANNER-003 (timing-sensitive test); Low remote-invocation-evidence-gap and R2-BANNER-REMOTE-ACTIVITY-EVIDENCE-001 (overlap QA-BANNER-001; reviewer additionally notes weak failure oracle and fixture risks); Low activity-prompt-boundary-unenforced (future prompt risk, no current obstructed prompt reported); Informational tty-parse-error-startup-log-dropped.

Canonical advisory initial call used summary fields without recognized content and returned human_review_required with finding_malformed for each; this was an input-format failure, not a successful finding assessment. Retried with explicit content and references: aggregate human_review_required; CLI-BANNER-001 and QA-BANNER-001 no_suspicion_detected; QA-BANNER-002, QA-BANNER-003, remote-invocation-evidence-gap, tty-parse-error-startup-log-dropped, R2-BANNER-REMOTE-ACTIVITY-EVIDENCE-001 human_review_required; activity-prompt-boundary-unenforced no_suspicion_detected. All retry alerts and diagnostics empty; no automatic correction or promotion. Participant-level System One metadata remains separately reported in resume findings. Advisory statuses are not severity or disposition decisions. Await operator decision; no correction or promotion performed.

## Operator corrective disposition — 2026-12-23

Operator requests a corrective cycle. Highest priority: CLI-BANNER-001, banner must not break installation or update on terminals unable to encode it. Include tests QA-BANNER-001, QA-BANNER-002 and QA-BANNER-003 and overlapping remote-invocation-evidence-gap and R2-BANNER-REMOTE-ACTIVITY-EVIDENCE-001: strengthen remote activity and failure oracle, lifecycle interruption evidence, and timing stability. The prompt-boundary future risk and invalid-argument startup-log observation are outside the requested correction; they remain unresolved, not corrected. Current cycle will be deprecated for replacement HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-001, preserving its evidence and reviews. Final context handoff required before archival; prior full suite remains evidence only for current frozen code, not for future corrected code.

## Final context handoff — 2026-12-23

`context-reviewer` updated `.harpia/context/design.md` only to describe working-tree interactive presentation, uncorrected strict-encoding failure, evidence gaps and requested corrective cycle. Architect inspected the context diff against implementation and disposition; `git diff --check` exit 0. No suite rerun by context reviewer; no correction claimed. Handoff complete before deprecation.
