---
participant_id: cli-reviewer
task_id: HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: d3b2ac3c227d514f7ccc0f68b6e1097e845490d5a3eb7b1899e878bca83df2f2
findings:
- id: CLI-PRESENTATION-FORCE-COLOR-001
  level: Medium
  position: 0
  summary: Console styling can leak into non-TTY output when FORCE_COLOR is set
  cause: build_console delegates terminal detection to Rich with force_terminal=None; Rich 15 treats any non-empty FORCE_COLOR environment variable as terminal capability even when the supplied output stream is not a TTY.
  impact: A piped or redirected command using this foundation can emit ANSI escape sequences instead of plain deterministic output, violating the card's no-styling-off-TTY automation contract and potentially corrupting machine-consumed text.
  potential_solution: Make the default factory disable styling whenever the selected output stream is not a TTY, independently of FORCE_COLOR, while retaining explicit force_terminal=True as the test/developer override if that is approved. Add a regression test with a non-TTY StringIO (or pipe) and FORCE_COLOR=1 asserting no ANSI sequences.
  references:
  - src/harpia/adapters/cli/shared/presentation.py:56-74
  - src/harpia/adapters/cli/shared/presentation.py:6-10
  - tests/test_cli_presentation.py:35-62
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: d3b2ac3c227d514f7ccc0f68b6e1097e845490d5a3eb7b1899e878bca83df2f2

## Finding Medium — CLI-PRESENTATION-FORCE-COLOR-001

- Level: Medium
- Position: 0
- Summary: Console styling can leak into non-TTY output when FORCE_COLOR is set
- Cause: build_console delegates terminal detection to Rich with force_terminal=None; Rich 15 treats any non-empty FORCE_COLOR environment variable as terminal capability even when the supplied output stream is not a TTY.
- Impact: A piped or redirected command using this foundation can emit ANSI escape sequences instead of plain deterministic output, violating the card's no-styling-off-TTY automation contract and potentially corrupting machine-consumed text.
- Evidence: With the repository's Rich 15.0.0 environment, running with TERM=xterm, FORCE_COLOR=1, and NO_COLOR unset, build_console(file=io.StringIO()) produced '\x1b[31merror\x1b[0m\n' for render_state(..., 'error'); the resulting console reported is_terminal=True even though StringIO.isatty() is false. presentation.py explicitly documents that omitted arguments honor FORCE_COLOR (lines 6-10, 64-68).
- References:
  - src/harpia/adapters/cli/shared/presentation.py:56-74
  - src/harpia/adapters/cli/shared/presentation.py:6-10
  - tests/test_cli_presentation.py:35-62
- Violated criterion: No styling is emitted when stdout is not a TTY or NO_COLOR is set.
- Detail: The factory's default path is intended to be safe for automation, but Rich's native FORCE_COLOR override supersedes the actual output stream's TTY status. The focused tests cover force_terminal=False and NO_COLOR, but do not cover FORCE_COLOR with a non-TTY file, so this contract violation remains undetected. The issue is latent because no command currently consumes the presenter, but it will affect the first command migrated to the shared foundation.
- Potential solution: Make the default factory disable styling whenever the selected output stream is not a TTY, independently of FORCE_COLOR, while retaining explicit force_terminal=True as the test/developer override if that is approved. Add a regression test with a non-TTY StringIO (or pipe) and FORCE_COLOR=1 asserting no ANSI sequences.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 344.65923899983864
- Token usage: input: 1919; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.04, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.03, outside=0.01, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.62; probabilities: evidence_missing=0.16, reachable=0.78, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.87; margin=0.79; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.87, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0
