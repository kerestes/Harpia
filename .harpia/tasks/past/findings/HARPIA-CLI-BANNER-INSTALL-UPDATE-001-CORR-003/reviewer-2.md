---
participant_id: reviewer-2
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 5d08a728879c46a669f60b706444a49690a9fe848c07d12ee9199b584e6987b6
findings:
- id: r2-corr003-nontty-installer-progress-001
  level: Medium
  position: 0
  summary: Installer apply still emits progress on non-TTY stdout
  cause: Installer.__init__ assigns _progress and _stage_progress to _print_progress unconditionally. installer.main replaces those callbacks with TerminalProgress methods only inside the sys.stdout.isatty() branch, so non-TTY installs retain the direct safe_print progress callback.
  impact: A redirected or piped install produces intermediate progress lines instead of preserving the required non-TTY silence. This changes automation-visible stdout beyond the final reporting contract and can corrupt consumers that expect quiet/non-progress output while still receiving completion output.
  potential_solution: Make the production non-TTY callbacks no-ops (or route both callbacks through a callback that checks the stream's TTY status) while retaining safe final reporting, and add an installer.main entrypoint regression with strict non-TTY stdout asserting no intermediate progress markers.
  references:
  - src/harpia/install/installer.py:125
  - src/harpia/install/installer.py:645
  - src/harpia/install/installer.py:646
  - src/harpia/install/installer.py:1032
  - src/harpia/install/installer.py:1145
  - tests/test_install_terminal_progress.py:65
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 5d08a728879c46a669f60b706444a49690a9fe848c07d12ee9199b584e6987b6

## Finding Medium — r2-corr003-nontty-installer-progress-001

- Level: Medium
- Position: 0
- Summary: Installer apply still emits progress on non-TTY stdout
- Cause: Installer.__init__ assigns _progress and _stage_progress to _print_progress unconditionally. installer.main replaces those callbacks with TerminalProgress methods only inside the sys.stdout.isatty() branch, so non-TTY installs retain the direct safe_print progress callback.
- Impact: A redirected or piped install produces intermediate progress lines instead of preserving the required non-TTY silence. This changes automation-visible stdout beyond the final reporting contract and can corrupt consumers that expect quiet/non-progress output while still receiving completion output.
- Evidence: The default callbacks are assigned unconditionally in Installer.__init__ and StagingLifecycle receives _stage_progress during install. The production main only replaces both callbacks when stdout.isatty() is true. The added non-TTY test exercises TerminalProgress directly, whose stage method is silent, but does not exercise installer.main with a non-TTY stream and therefore cannot catch this path.
- References:
  - src/harpia/install/installer.py:125
  - src/harpia/install/installer.py:645
  - src/harpia/install/installer.py:646
  - src/harpia/install/installer.py:1032
  - src/harpia/install/installer.py:1145
  - tests/test_install_terminal_progress.py:65
- Violated criterion: Acceptance criterion: preserve non-TTY silence; OBJ-002 requires entrypoint regressions for each covered write class.
- Detail: For a non-TTY stdout, TerminalProgress is still constructed but installer.main does not assign progress.diagnostic or progress.stage to the Installer instance. The instance therefore keeps _print_progress for _progress and _stage_progress. During staging, each lifecycle milestone invokes that callback, which calls safe_print and writes a line regardless of isatty(). This is directly reachable from the install entrypoint and is distinct from TerminalProgress.stage's own non-TTY guard. The focused test at test_install_terminal_progress.py:65 only confirms that a standalone TerminalProgress suppresses stage output; it does not cover the callback wiring through installer.main, so the recorded pass and complete-suite pass do not establish the stated non-TTY silence contract.
- Potential solution: Make the production non-TTY callbacks no-ops (or route both callbacks through a callback that checks the stream's TTY status) while retaining safe final reporting, and add an installer.main entrypoint regression with strict non-TTY stdout asserting no intermediate progress markers.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 307.67997400835156
- Token usage: input: 1748; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.86; probabilities: evidence_missing=0.06, reachable=0.92, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.8; margin=0.64; probabilities: aligned=0.8, mismatch=0.16, missing=0.03, unclear=0.01
