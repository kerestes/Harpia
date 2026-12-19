---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: fc1a5429a505e2bec4705f02eb06290c14c3c6bde986040d8b1eb50394c804b8
findings:
- id: qa-corr001-001
  level: High
  position: 0
  summary: Closed-fd stdin still tracebacks in installer confirmation instead of typed not-authorized decline
  cause: ConsolePrompt.confirm calls _flush_pending_tty_input() before its EOFError-guarded input(); _flush dereferences sys.stdin.isatty() unguarded, and with fd 0 closed sys.stdin is None, raising AttributeError outside the try. The regression tests monkeypatch builtins.input to raise EOFError, so they structurally bypass _flush and cannot detect this path.
  impact: 'CLI-004-001 is only half-proven: empty pipe and /dev/null stdin decline cleanly, but a literally closed stdin (0<&-) in the production installer produces a traceback rather than the declared typed not-authorized/stderr outcome with no prompt on stdout. Automation invoking the installer with closed stdin hits the exact failure the criterion promised to remove.'
  potential_solution: Guard _flush_pending_tty_input against sys.stdin being None (and ideally OSError from isatty/fileno), or move it inside the try in confirm so any stdin failure maps to the same False decline; apply consistently to choose/text. Add a subprocess-level regression test with stdin fd closed (0<&-) asserting Installer/main outcome is typed not-authorized, no traceback on either stream, and no prompt on stdout, alongside the existing DEVNULL/empty cases.
  references:
  - src/harpia/install/installer.py:1063
  - src/harpia/install/installer.py:1068
  - tests/test_install_real.py:483
  - tests/test_install_real.py:498
  - .harpia/tasks/current.md:55
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: fc1a5429a505e2bec4705f02eb06290c14c3c6bde986040d8b1eb50394c804b8

## Finding High — qa-corr001-001

- Level: High
- Position: 0
- Summary: Closed-fd stdin still tracebacks in installer confirmation instead of typed not-authorized decline
- Cause: ConsolePrompt.confirm calls _flush_pending_tty_input() before its EOFError-guarded input(); _flush dereferences sys.stdin.isatty() unguarded, and with fd 0 closed sys.stdin is None, raising AttributeError outside the try. The regression tests monkeypatch builtins.input to raise EOFError, so they structurally bypass _flush and cannot detect this path.
- Impact: CLI-004-001 is only half-proven: empty pipe and /dev/null stdin decline cleanly, but a literally closed stdin (0<&-) in the production installer produces a traceback rather than the declared typed not-authorized/stderr outcome with no prompt on stdout. Automation invoking the installer with closed stdin hits the exact failure the criterion promised to remove.
- Evidence: Custom QA probe (isolated /tmp/opencode/HARPIA-INSTALL-SIMPLIFIED-004-CORR-001/, repo venv python, ConsolePrompt().confirm): stdin=DEVNULL rc=0 stdout='False' stderr='Write config? [y/N] '; empty pipe identical rc=0; closed fd0 (0<&-) rc=1 stderr traceback AttributeError: 'NoneType' object has no attribute 'isatty' at installer.py:1070 confirm -> installer.py:1064 _flush_pending_tty_input, stdout empty. Repo tests test_install_real.py:483-522 monkeypatch builtins.input to raise EOFError and never exercise closed/None stdin or _flush. Architect full suite (1762 passed/104 skipped) therefore does not cover this case.
- References:
  - src/harpia/install/installer.py:1063
  - src/harpia/install/installer.py:1068
  - tests/test_install_real.py:483
  - tests/test_install_real.py:498
  - .harpia/tasks/current.md:55
- Violated criterion: CLI-004-001: production installer confirmation with closed/empty stdin exits cleanly with typed not-authorized/stderr behavior, no traceback, and no prompt on stdout
- Detail: The EOF handling itself (installer.py:1072-1075) is correct for DEVNULL/empty-pipe stdin, verified by the custom probe and by the repo tests through Installer.install raising RealInstallError 'not authorized'. The defect is placement: _flush_pending_tty_input at line 1070 runs before/outside that guard and assumes sys.stdin exists and has isatty(). When fd 0 is closed at exec, CPython sets sys.stdin to None, so line 1064 raises AttributeError before the prompt is even printed to stderr and before input() is reached; main()'s handler (installer.py:1132) catches InstallError/OSError/URLError, not AttributeError, so the traceback escapes. The same unguarded _flush is called by choose() and text() (installer.py:1079,1094), though confirm is the production installer path in this task. Test calibration issue compounds it: both new tests replace builtins.input, so _flush sees pytest's captured non-tty stdin and passes; a test that would distinguish correct from defective behavior must use a real subprocess with closed fd0 (or monkeypatch sys.stdin to None) and assert no traceback plus typed decline.
- Potential solution: Guard _flush_pending_tty_input against sys.stdin being None (and ideally OSError from isatty/fileno), or move it inside the try in confirm so any stdin failure maps to the same False decline; apply consistently to choose/text. Add a subprocess-level regression test with stdin fd closed (0<&-) asserting Installer/main outcome is typed not-authorized, no traceback on either stream, and no prompt on stdout, alongside the existing DEVNULL/empty cases.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 201.62702399829868
- Token usage: input: 2444; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.04, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.83; margin=0.75; probabilities: evidence_missing=0.08, reachable=0.83, unclear=0.02, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
