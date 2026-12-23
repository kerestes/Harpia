---
participant_id: reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 2c09f7b8f82815f3dcbac9c443534df66ed9967656f72ae1b6484c757d946341
findings:
- id: corr-encoding-guard-residual-unsafe-writes-001
  level: Medium
  position: 0
  summary: 'Encoding-safe routing is incomplete: model-pull progress output and non-TTY/post-apply installer writes can still abort install apply on strict encodings.'
  cause: CORR-002 routed only the TTY-assigned _progress/_stage_progress sinks through TerminalProgress._write_safe; Installer._render_pull_output (installer.py:752-753), the non-TTY default _print_progress (installer.py:125-126), and main's post-apply result/warning prints (installer.py:1150-1164) remain bare print calls with no encoding guard.
  impact: On a strict ASCII TTY, non-ASCII ollaya pull output (or a valid non-ASCII model identifier echoed by the tool) raises UnicodeEncodeError during model download and aborts an otherwise healthy installation; on non-TTY strict-ASCII stdout a Unicode detection diagnostic still aborts before staging; post-apply warnings/results carrying non-ASCII paths crash the entrypoint after successful apply. The accepted High finding's abort class therefore remains reachable through unguarded production-entrypoint writes.
  potential_solution: 'Expose the existing _write_safe logic (terminal_progress.py:52-63) as a reusable module-level encoding-safe writer and route the remaining production-entrypoint stdout writes through it: Installer._render_pull_output, the non-TTY default _print_progress, and main''s post-apply result/warning prints (optionally also updater main''s post-result prints), keeping exact output on capable streams and preserving direct API callback semantics. Add entrypoint regressions for non-ASCII model-pull output on a strict ASCII TTY and for a Unicode detection diagnostic on non-TTY strict-ASCII stdout, asserting install continues and that content is ASCII-replaced rather than dropped.'
  references:
  - src/harpia/install/installer.py:752-753
  - src/harpia/install/installer.py:755-761
  - src/harpia/install/installer.py:125-126
  - src/harpia/install/installer.py:1150-1164
  - src/harpia/install/terminal_progress.py:52-63
  - src/harpia/install/contracts.py:93-102
  - .harpia/tasks/current.md:44
  - .harpia/tasks/current.md:35
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 2c09f7b8f82815f3dcbac9c443534df66ed9967656f72ae1b6484c757d946341

## Finding Medium — corr-encoding-guard-residual-unsafe-writes-001

- Level: Medium
- Position: 0
- Summary: Encoding-safe routing is incomplete: model-pull progress output and non-TTY/post-apply installer writes can still abort install apply on strict encodings.
- Cause: CORR-002 routed only the TTY-assigned _progress/_stage_progress sinks through TerminalProgress._write_safe; Installer._render_pull_output (installer.py:752-753), the non-TTY default _print_progress (installer.py:125-126), and main's post-apply result/warning prints (installer.py:1150-1164) remain bare print calls with no encoding guard.
- Impact: On a strict ASCII TTY, non-ASCII ollaya pull output (or a valid non-ASCII model identifier echoed by the tool) raises UnicodeEncodeError during model download and aborts an otherwise healthy installation; on non-TTY strict-ASCII stdout a Unicode detection diagnostic still aborts before staging; post-apply warnings/results carrying non-ASCII paths crash the entrypoint after successful apply. The accepted High finding's abort class therefore remains reachable through unguarded production-entrypoint writes.
- Evidence: Isolated synthetic check (inline python3 -c with PYTHONDONTWRITEBYTECODE=1, workspace /tmp/opencode/HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002, no repository commands run) against strict ASCII streams: _print_progress('incompatible harness: cafe-unicode') raised UnicodeEncodeError; Installer._render_pull_output('pulling cafe-unicode\n') raised UnicodeEncodeError on a strict ASCII TTY wrapper; TerminalProgress(stream).diagnostic('incompatible harness: cafe-unicode') raised nothing and wrote "Harpia: incompatible harness: caf?...". Reachability in production: installer.py:601 _OnboardingCollaborators.bootstrap_model calls installer.py:755-761 _bootstrap_model, which passes on_output=self._render_pull_output to SubprocessRunner.run_streaming (installer.py:295-315) that forwards combined tool output as arriving text; model identifiers may legally contain non-ASCII per contracts.py:93-102 (only whitespace and control characters are rejected). The fixed sink works: the CORR-002 diagnostic routing (installer.py:1006-1007 via installer.py:1138-1139) is guarded and is covered by tests/test_install_lifecycle_stage1_stage2.py::test_install_apply_survives_unicode_incompatible_harness_diagnostic. No regression test exercises non-ASCII pull output or non-TTY Unicode diagnostics.
- References:
  - src/harpia/install/installer.py:752-753
  - src/harpia/install/installer.py:755-761
  - src/harpia/install/installer.py:125-126
  - src/harpia/install/installer.py:1150-1164
  - src/harpia/install/terminal_progress.py:52-63
  - src/harpia/install/contracts.py:93-102
  - .harpia/tasks/current.md:44
  - .harpia/tasks/current.md:35
- Violated criterion: .harpia/tasks/current.md:44 (Included and excluded bullet 1: 'Route all installer-facing stdout diagnostic/progress writes used in production entrypoint through one encoding-safe path ... protect writes where they occur') and OBJ-001 (current.md:35: prevent installer diagnostics and activity rendering from aborting installation/update on strict or incompatible terminal encodings); also the overlapping accepted Low corr-encoding-guard-partial disposition recorded at current.md:40 ('route all installer-facing presentation writes safely').
- Detail: Verified chain for the accepted findings first: (1) High r2-corr-banner-installer-diagnostic-encoding-001 is fixed on its named path - harness_detection.py:63-70 appends _safe_diagnostic-sanitized diagnostics that can retain Unicode, installer.py:1006-1007 prints them via self._progress, and main assigns that sink to the guarded TerminalProgress.diagnostic on TTY (installer.py:1138-1139), with an entrypoint regression (test_install_apply_survives_unicode_incompatible_harness_diagnostic) using an incompatible OpenCode emitting Unicode version output plus compatible Codex/Claude Code fixtures and asserting install completes (exit 0, config.yml written) on a strict ASCII TTY. (2) Medium corr-remote-eof-coverage-removed is addressed by a separate real-fixture EOF scenario (tests/test_remote_installation.py:309 test_remote_real_install_eof_declines_with_failure) with real install.sh in the release artifact, remote-install.sh driver, EOF stdin at the confirmation prompt (ConsolePrompt.confirm catches EOFError and declines), asserting exit 1, 'Harpia installation failed', banner reachability and no managed data directory, while the stub EOF tests remain separate. (3) Low corr-remote-activity-termination-unasserted is addressed: test_remote_real_install_apply_reaches_terminal_activity asserts no '| ', '/ ' or '- ' frame lines after the final 'Harpia installation failed' diagnostic, using bounded select-loop draining with a deadline and killpg fallback. (4) Non-ASCII activity-label safety is covered at the rendering helper (tests/test_install_terminal_progress.py::test_strict_ascii_activity_and_diagnostic_do_not_raise). The deviation this finding records concerns the residual of the overlapping Low corr-encoding-guard-partial: the plan bullet at current.md:44 requires ALL installer-facing stdout diagnostic/progress writes used in the production entrypoint to go through one encoding-safe path and to 'protect writes where they occur', but only the TTY-assigned sinks were routed. Installer._render_pull_output (installer.py:752-753) is a production-entrypoint progress write: during onboarding model download it streams raw ollaya pull output via bare print to stdout on both TTY and non-TTY. Its content is external tool output and model identifiers validated by contracts.py:93-102 may contain non-ASCII, so the exact abort class of the accepted High finding (UnicodeEncodeError escaping install apply on strict ASCII stdout) remains reachable on the strict ASCII TTY named in acceptance criterion 1. This TTY instance cannot be excused by the 'preserving non-TTY behavior and direct API callback semantics' qualifier, because an encoding-safe write preserves output byte-for-byte on capable streams and preserves callback behavior. The non-TTY default _print_progress (installer.py:125-126) and main's post-apply prints (installer.py:1150-1164, including 'Warning: {warning}') are the same un-routed surface; the implementation record acknowledges them as residual caveats and characterizes them as outside accepted findings, but current.md:44 was not amended, and OBJ-001 is not TTY-scoped. The isolated check demonstrates each residual write raising UnicodeEncodeError while the guarded diagnostic safely emits ASCII-replaced text, confirming both the fix and the gap. Test gap: no focused regression covers non-ASCII pull output on a strict ASCII TTY or a Unicode detection diagnostic on non-TTY strict-ASCII stdout, so this residual would not be caught by the suite. Severity Medium: the acceptance criterion's literal scenario (incompatible-harness Unicode diagnostic on strict ASCII TTY) is fixed and verified, but the plan's routing bullet and OBJ-001 are incompletely implemented and the same abort impact is demonstrable through another production write. Attribution note: updater.py and tests/test_install_update*.py mtimes (2026-12-22 21:42-21:43, 2026-12-23 00:05) predate the CORR-002 working window (2026-12-23 08:32-08:37), so the updater's similar post-result prints (updater.py:799-808) belong to the earlier banner cycle and are cited here only as the same class, not as a CORR-002 change.
- Potential solution: Expose the existing _write_safe logic (terminal_progress.py:52-63) as a reusable module-level encoding-safe writer and route the remaining production-entrypoint stdout writes through it: Installer._render_pull_output, the non-TTY default _print_progress, and main's post-apply result/warning prints (optionally also updater main's post-result prints), keeping exact output on capable streams and preserving direct API callback semantics. Add entrypoint regressions for non-ASCII model-pull output on a strict ASCII TTY and for a Unicode detection diagnostic on non-TTY strict-ASCII stdout, asserting install continues and that content is ASCII-replaced rather than dropped.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_budget_exceeded
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none
