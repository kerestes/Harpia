---
participant_id: cli-reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 6df079137edbbff58ede5a0384442103825a99b6db48afffc6dc362b297ef736
findings:
- id: corr003-console-prompt-strict-stdin-unicode-decode
  level: Medium
  position: 0
  summary: ConsolePrompt reads with built-in input() and only guards UnicodeEncodeError, so strict-encoding stdin raises UnicodeDecodeError on non-ASCII answers.
  cause: confirm() catches only EOFError/KeyboardInterrupt; choose() and text() catch only UnicodeEncodeError around input(), while input() decodes stdin with its strict encoding. No byte-wise or errors='replace' fallback exists, unlike _ManagedPrompt._readline.
  impact: A user typing a non-ASCII answer on an ASCII-strict stdin aborts the prompt path with an uncaught UnicodeDecodeError instead of a safe replacement/default or bounded RealInstallError; installer.main does not catch ValueError, so this becomes a traceback rather than the declared failure return.
  potential_solution: Read ConsolePrompt answers byte-wise or catch UnicodeDecodeError in confirm/choose/text and fall back to a safe read with errors='replace' (mirroring _ManagedPrompt), or map decode failure to RealInstallError/False/default consistently. Add regression tests using an ASCII-strict TextIOWrapper stdin containing UTF-8 bytes for all three methods.
  references:
  - src/harpia/install/installer.py:1075-1111
  - src/harpia/install/managed_session.py:193-218
  - tests/test_install_terminal_progress.py:153-177
  - .harpia/tasks/current.md:62-64
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 6df079137edbbff58ede5a0384442103825a99b6db48afffc6dc362b297ef736

## Finding Medium — corr003-console-prompt-strict-stdin-unicode-decode

- Level: Medium
- Position: 0
- Summary: ConsolePrompt reads with built-in input() and only guards UnicodeEncodeError, so strict-encoding stdin raises UnicodeDecodeError on non-ASCII answers.
- Cause: confirm() catches only EOFError/KeyboardInterrupt; choose() and text() catch only UnicodeEncodeError around input(), while input() decodes stdin with its strict encoding. No byte-wise or errors='replace' fallback exists, unlike _ManagedPrompt._readline.
- Impact: A user typing a non-ASCII answer on an ASCII-strict stdin aborts the prompt path with an uncaught UnicodeDecodeError instead of a safe replacement/default or bounded RealInstallError; installer.main does not catch ValueError, so this becomes a traceback rather than the declared failure return.
- Evidence: Custom probe in /tmp/opencode/HARPIA-CLI-BANNER-INSTALL-UPDATE-001-CORR-003/probe3.py with ASCII-strict TextIOWrapper stdin/stdout/stderr and bytes b"caf\xc3\xa9\n": confirm, choose, and text each raised UnicodeDecodeError. Existing tests/test_install_terminal_progress.py:153-177 use io.StringIO stdin, so they never exercise strict-stdin decoding.
- References:
  - src/harpia/install/installer.py:1075-1111
  - src/harpia/install/managed_session.py:193-218
  - tests/test_install_terminal_progress.py:153-177
  - .harpia/tasks/current.md:62-64
- Violated criterion: Acceptance criteria: prompt writes and model-output streaming are safe; existing behavior, streams, codes preserved. Required coverage: ConsolePrompt confirm/choose/text writes and prompts under strict terminal encodings.
- Detail: Output writes were correctly routed through safe_print/write_safe_text (installer.py:1077, 1086-1093, 1107-1110), and the choose/text fallback re-prompts after UnicodeEncodeError. The uncovered failure is on the read side: input() decodes stdin strictly. All three methods propagate UnicodeDecodeError. The managed prompt avoids this by reading one byte at a time and decoding bytes with errors='replace' (managed_session.py:193-218), showing the codebase already has a safe read pattern that ConsolePrompt lacks. This is not the excluded logging-handler or dry-run/uninstaller scope.
- Potential solution: Read ConsolePrompt answers byte-wise or catch UnicodeDecodeError in confirm/choose/text and fall back to a safe read with errors='replace' (mirroring _ManagedPrompt), or map decode failure to RealInstallError/False/default consistently. Add regression tests using an ASCII-strict TextIOWrapper stdin containing UTF-8 bytes for all three methods.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 268.73809000244364
- Token usage: input: 1869; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.9; margin=0.83; probabilities: evidence_missing=0.07, reachable=0.9, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.94; probabilities: aligned=0.97, mismatch=0.03, missing=0.0, unclear=0.0
