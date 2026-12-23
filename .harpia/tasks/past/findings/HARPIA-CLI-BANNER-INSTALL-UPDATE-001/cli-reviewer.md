---
participant_id: cli-reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: e04a8fa1f53a675fbd71dc6f7ce8bd42db32a5263ac2c286c631fa53444354a8
findings:
- id: CLI-BANNER-001
  level: Medium
  position: 0
  summary: Non-Unicode terminal encodings abort interactive install and update
  cause: The new banner unconditionally writes Unicode box-drawing characters to every TTY without checking whether the destination encoding supports them.
  impact: A terminal configured with ASCII or another incompatible strict output encoding fails before installation or update begins, with an uncaught UnicodeEncodeError instead of continuing the lifecycle.
  potential_solution: Check stream encoding or safely attempt banner rendering with an ASCII-compatible fallback; presentation failures should not prevent the existing lifecycle. Add a strict non-Unicode TTY-stream behavioral regression test.
  references:
  - src/harpia/install/terminal_progress.py:34
  - src/harpia/install/terminal_progress.py:40
  - src/harpia/install/installer.py:1129
  - src/harpia/install/updater.py:782
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: e04a8fa1f53a675fbd71dc6f7ce8bd42db32a5263ac2c286c631fa53444354a8

## Finding Medium — CLI-BANNER-001

- Level: Medium
- Position: 0
- Summary: Non-Unicode terminal encodings abort interactive install and update
- Cause: The new banner unconditionally writes Unicode box-drawing characters to every TTY without checking whether the destination encoding supports them.
- Impact: A terminal configured with ASCII or another incompatible strict output encoding fails before installation or update begins, with an uncaught UnicodeEncodeError instead of continuing the lifecycle.
- Evidence: A supplemental python3 -B check instantiated TerminalProgress with a TTY-reporting TextIOWrapper over BytesIO using encoding='ascii', errors='strict'; entering the context raised UnicodeEncodeError: 'ascii' codec can't encode characters in position 0-59. Both wide and compact artwork contain incompatible Unicode characters. installer.main and updater.main enter this context before invoking their operations, and neither catches UnicodeEncodeError.
- References:
  - src/harpia/install/terminal_progress.py:34
  - src/harpia/install/terminal_progress.py:40
  - src/harpia/install/installer.py:1129
  - src/harpia/install/updater.py:782
- Violated criterion: Preserve noninteractive and lifecycle contracts, error diagnostics and exit status; input handling must surface encoding surprises instead of breaking the command.
- Detail: Interactive stdout can have an ASCII or other restricted encoding, for example when PYTHONIOENCODING=ascii:strict is set. isatty alone does not establish Unicode encodability. The first banner print occurs in __enter__ before either main calls the installer or updater, so UnicodeEncodeError propagates with a traceback rather than the preexisting lifecycle or a controlled failure. The narrow-terminal fallback uses Unicode as well and does not resolve this. The focused banner tests use StringIO, so they cannot detect an encoding failure. The supplemental check isolated the presentation helper and did not execute a real installation or update.
- Potential solution: Check stream encoding or safely attempt banner rendering with an ASCII-compatible fallback; presentation failures should not prevent the existing lifecycle. Add a strict non-Unicode TTY-stream behavioral regression test.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 4319.752546995005
- Token usage: input: 1696; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, inconsistent=0.0, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.83; margin=0.75; probabilities: evidence_missing=0.08, reachable=0.83, unclear=0.02, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.88; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.93, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.84; probabilities: aligned=0.91, mismatch=0.07, missing=0.02, unclear=0.0
