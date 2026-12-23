---
participant_id: cli-reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 4f3ea23531a5e9bc264b8499513d133e925a09be89bf52bbb342f30388baa64f
findings:
- id: corr002-installer-main-unguarded-postsuccess-and-failure-prints
  level: Medium
  position: 0
  summary: installer.main still prints post-success warnings/conflicts/registrations and failure diagnostics with bare print() on strict ASCII TTY streams.
  cause: TerminalProgress._write_safe guards only banner, diagnostic(), and _render(). installer.main replaces _progress/_stage_progress on TTY but leaves lines 1148-1180 using print() directly for the failure message, success summary, Conflict/Warning, and MCP registration lines.
  impact: A successful install can raise UnicodeEncodeError while printing a non-ASCII warning/conflict/registration message, producing a traceback instead of return 0; a failed install can raise UnicodeEncodeError while printing the stderr failure message, losing the controlled 'Harpia installation failed' diagnostic instead of returning 1 cleanly.
  potential_solution: Route main's success, warning/conflict, registration, and failure reporting through the same encoding-safe writer (e.g. a TerminalProgress method handling stdout and stderr streams, or a shared safe-print helper with ASCII replacement and silent omission only for presentation writes), preserving stderr routing for conflicts/failed registrations and the non-TTY behavior. Add strict-ASCII entrypoint regressions for a non-ASCII warning and a non-ASCII failure message asserting return 0 and return 1 respectively.
  references:
  - src/harpia/install/installer.py:1148
  - src/harpia/install/installer.py:1150
  - src/harpia/install/installer.py:1162
  - src/harpia/install/installer.py:1164
  - src/harpia/install/installer.py:1177
  - src/harpia/install/terminal_progress.py:52
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: corr002-updater-main-unguarded-postsuccess-warning-print
  level: Low
  position: 1
  summary: updater.main prints post-success warnings with bare print() on strict ASCII TTY streams.
  cause: updater.main replaces Updater._progress with progress.stage on TTY, but lines 799-808 print the success summary, Warning lines, stable-release tag, and next-step hint directly to stdout without the TerminalProgress encoding guard.
  impact: A successful update can raise UnicodeEncodeError while printing a non-ASCII warning, producing a traceback instead of return 0. The failure handler at line 797 has the same unguarded stderr print pattern, though the supplemental check confirmed only the warning path.
  potential_solution: Apply the same encoding-safe result-reporting helper used for the installer (stdout warnings and stderr failure line), preserving the current streams and return codes. Add a strict-ASCII updater regression with a non-ASCII warning asserting return 0.
  references:
  - src/harpia/install/updater.py:797
  - src/harpia/install/updater.py:799
  - src/harpia/install/updater.py:804
  - src/harpia/install/updater.py:785
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 4f3ea23531a5e9bc264b8499513d133e925a09be89bf52bbb342f30388baa64f

## Finding Medium — corr002-installer-main-unguarded-postsuccess-and-failure-prints

- Level: Medium
- Position: 0
- Summary: installer.main still prints post-success warnings/conflicts/registrations and failure diagnostics with bare print() on strict ASCII TTY streams.
- Cause: TerminalProgress._write_safe guards only banner, diagnostic(), and _render(). installer.main replaces _progress/_stage_progress on TTY but leaves lines 1148-1180 using print() directly for the failure message, success summary, Conflict/Warning, and MCP registration lines.
- Impact: A successful install can raise UnicodeEncodeError while printing a non-ASCII warning/conflict/registration message, producing a traceback instead of return 0; a failed install can raise UnicodeEncodeError while printing the stderr failure message, losing the controlled 'Harpia installation failed' diagnostic instead of returning 1 cleanly.
- Evidence: Isolated supplemental check in /tmp/opencode/HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002/check_post_success.py with synthetic strict-ASCII TTY TextIOWrappers and fake installers: post-success-warning raised UnicodeEncodeError ('ascii' codec can't encode character '\xe9' in position 12) instead of returning 0; failure-stderr raised UnicodeEncodeError in position 31 instead of returning 1. The guarded diagnostic/activity paths were not exercised by this check.
- References:
  - src/harpia/install/installer.py:1148
  - src/harpia/install/installer.py:1150
  - src/harpia/install/installer.py:1162
  - src/harpia/install/installer.py:1164
  - src/harpia/install/installer.py:1177
  - src/harpia/install/terminal_progress.py:52
- Violated criterion: Included/excluded: route all installer-facing stdout diagnostic/progress writes used in production entrypoint through one encoding-safe path; acceptance: strict ASCII TTY non-ASCII diagnostics do not abort install apply and exit behavior preserved.
- Detail: The CORR-002 fix correctly routes harness-detection diagnostics (installer.py:1006-1007 via _progress) and staging activity (installer.py:1035 via _stage_progress) through TerminalProgress on TTY. The remaining surface is main's own result reporting, which is also installer-facing output on the same stdout/stderr streams. Warnings, conflicts, and registration messages are dynamic content derived from continuation/harness handling and can contain non-ASCII text or paths; the failure handler formats an InstallError/OSError/URLError, whose message can embed a non-ASCII diagnostic. Neither print site is guarded, and the except tuple at installer.py:1147 does not catch UnicodeEncodeError, so the exception propagates out of main. This was noted as a residual in the architect triage, but it remains a reachable CLI encoding/exit-code defect under the task's broad 'all installer-facing' wording, not a pre-existing banner regression.
- Potential solution: Route main's success, warning/conflict, registration, and failure reporting through the same encoding-safe writer (e.g. a TerminalProgress method handling stdout and stderr streams, or a shared safe-print helper with ASCII replacement and silent omission only for presentation writes), preserving stderr routing for conflicts/failed registrations and the non-TTY behavior. Add strict-ASCII entrypoint regressions for a non-ASCII warning and a non-ASCII failure message asserting return 0 and return 1 respectively.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 286.4845659933053
- Token usage: input: 2114; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.01, outside=0.05, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.93; margin=0.89; probabilities: evidence_missing=0.04, reachable=0.93, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.64; margin=0.3; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.64, scope_expansion=0.34, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.87; probabilities: aligned=0.93, mismatch=0.06, missing=0.01, unclear=0.0

## Finding Low — corr002-updater-main-unguarded-postsuccess-warning-print

- Level: Low
- Position: 1
- Summary: updater.main prints post-success warnings with bare print() on strict ASCII TTY streams.
- Cause: updater.main replaces Updater._progress with progress.stage on TTY, but lines 799-808 print the success summary, Warning lines, stable-release tag, and next-step hint directly to stdout without the TerminalProgress encoding guard.
- Impact: A successful update can raise UnicodeEncodeError while printing a non-ASCII warning, producing a traceback instead of return 0. The failure handler at line 797 has the same unguarded stderr print pattern, though the supplemental check confirmed only the warning path.
- Evidence: Isolated supplemental check in /tmp/opencode/HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-002/check_updater.py run with uv run python, synthetic strict-ASCII TTY stdout/stderr and a fake updater returning a non-ASCII warning: UnicodeEncodeError propagated ('ascii' codec can't encode character '\xe9' in position 12) instead of returning 0.
- References:
  - src/harpia/install/updater.py:797
  - src/harpia/install/updater.py:799
  - src/harpia/install/updater.py:804
  - src/harpia/install/updater.py:785
- Violated criterion: Acceptance: strict ASCII/incompatible TTY streams do not raise an encoding exception or prevent update; existing exit behavior preserved.
- Detail: The stage/activity path in updater.main is guarded via TerminalProgress.stage, and update_stable's first progress call uses that guarded callback. Result reporting is not. Warnings are dynamic strings from the update flow, so non-ASCII content is reachable in the same class as the installer diagnostics the task guarded. Severity is Low because the success summary and tag lines are ASCII literals and only the dynamic Warning line is demonstrated reachable in this check.
- Potential solution: Apply the same encoding-safe result-reporting helper used for the installer (stdout warnings and stderr failure line), preserving the current streams and return codes. Add a strict-ASCII updater regression with a non-ASCII warning asserting return 0.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 245.91830000281334
- Token usage: input: 1674; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.75; margin=0.52; probabilities: conflict=0.01, outside=0.23, unclear=0.01, within=0.75
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.87; probabilities: evidence_missing=0.05, reachable=0.92, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.61; margin=0.24; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.37, scope_expansion=0.61, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.87; margin=0.76; probabilities: aligned=0.87, mismatch=0.11, missing=0.02, unclear=0.0
