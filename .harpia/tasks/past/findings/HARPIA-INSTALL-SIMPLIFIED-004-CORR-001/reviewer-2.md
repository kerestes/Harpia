---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 341a40032271a436ed373e1a8cc4b0b049cbcc6deda0c7151dc6c2eab2cdf250
findings:
- id: REV2-C-001
  level: Medium
  position: 0
  summary: Installer confirmation with a truly closed stdin still crashes with an uncaught AttributeError traceback instead of the typed not-authorized refusal required by CLI-004-001.
  cause: ConsolePrompt.confirm only maps EOFError and KeyboardInterrupt to a decline; when fd 0 is closed at process start, sys.stdin is None, so _flush_pending_tty_input raises AttributeError at src/harpia/install/installer.py:1064 before the prompt is printed, and builtin input() would raise RuntimeError('lost sys.stdin') in any case. main() catches only (InstallError, OSError, urllib.error.URLError) at src/harpia/install/installer.py:1132, so both exceptions escape as a traceback.
  impact: ./install.sh --apply with closed stdin (0<&-, or runners that close descriptors) exits 1 through a Python traceback leaking repository paths and without the typed not-authorized classification, reproducing the exact harm CLI-004-001 was accepted to remove. Empty-stdin automation is repaired; the explicitly named 'closed' shape is not.
  potential_solution: 'Treat a missing or closed sys.stdin like EOF: guard _flush_pending_tty_input with ''if sys.stdin is not None and sys.stdin.isatty()'' and wrap the input() call so OSError and RuntimeError map to the same decline/typed-refusal path as EOFError, so install() raises the existing typed RealInstallError(''... was not authorized''). Then add an entry-point test that launches the installer with fd 0 genuinely closed in a subprocess and asserts exit 1, the typed not-authorized message on stderr, no traceback text, and no prompt on stdout.'
  references:
  - src/harpia/install/installer.py:1063
  - src/harpia/install/installer.py:1064
  - src/harpia/install/installer.py:1074
  - src/harpia/install/installer.py:1132
  - install.sh:52
  - .harpia/tasks/current.md:55
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REV2-C-002
  level: Low
  position: 1
  summary: 'CLI-004-001 test proof rests on assertions that cannot fail on the failure mode they guard: ''no Traceback'' is checked after pytest.raises on a monkeypatched input, with no entry-point, closed-stdin, or interactive-decline coverage.'
  cause: tests/test_install_real.py:499-521 replaces builtins.input with an EOFError raiser and inspects pytest capsys; pytest.raises intercepts the exception in-process so no traceback can ever be printed during the test, making the 'Traceback' not in captured.out/captured.err assertions at tests/test_install_real.py:519-520 unable to detect an unhandled entry-point crash. No test invokes installer.main or install.sh with a truly closed stdin, and no test feeds an interactive decline answer to verify that clause of the criterion.
  impact: The closed-stdin traceback demonstrated in REV2-C-001 passes the recorded suite unnoticed, so the criterion's 'exits cleanly ... no traceback' and 'interactive decline remains unchanged' clauses have no executable oracle; a regression to a top-level crash at the entry would still leave the suite green.
  potential_solution: Drive the production installer entry in a subprocess under three stdin shapes (closed fd 0, /dev/null, and piped 'n'), asserting exit code 1, the typed not-authorized message on stderr, absence of traceback text on both streams, and no prompt on stdout; keep the existing in-process tests for the decline and prompt-channel units.
  references:
  - tests/test_install_real.py:519
  - tests/test_install_real.py:520
  - tests/test_install_real.py:499
  - tests/test_install_real.py:483
  - .harpia/tasks/current.md:55
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-INSTALL-SIMPLIFIED-004-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 341a40032271a436ed373e1a8cc4b0b049cbcc6deda0c7151dc6c2eab2cdf250

## Finding Medium — REV2-C-001

- Level: Medium
- Position: 0
- Summary: Installer confirmation with a truly closed stdin still crashes with an uncaught AttributeError traceback instead of the typed not-authorized refusal required by CLI-004-001.
- Cause: ConsolePrompt.confirm only maps EOFError and KeyboardInterrupt to a decline; when fd 0 is closed at process start, sys.stdin is None, so _flush_pending_tty_input raises AttributeError at src/harpia/install/installer.py:1064 before the prompt is printed, and builtin input() would raise RuntimeError('lost sys.stdin') in any case. main() catches only (InstallError, OSError, urllib.error.URLError) at src/harpia/install/installer.py:1132, so both exceptions escape as a traceback.
- Impact: ./install.sh --apply with closed stdin (0<&-, or runners that close descriptors) exits 1 through a Python traceback leaking repository paths and without the typed not-authorized classification, reproducing the exact harm CLI-004-001 was accepted to remove. Empty-stdin automation is repaired; the explicitly named 'closed' shape is not.
- Evidence: Supplemental isolated probe through the production entry (installer.main with a synthetic repo, isolated HOME/XDG, repo venv interpreter, PYTHONDONTWRITEBYTECODE=1): with bash 0<&- the call exits 1 with an AttributeError traceback at installer.py:1064 ('NoneType' object has no attribute 'isatty'); with 0</dev/null the same call exits 1 cleanly printing 'Harpia installation failed: Writing Harpia global configuration was not authorized' to stderr with the prompt only on stderr and no traceback. install.sh:52 execs python inheriting caller stdin without normalization, so the closed-fd shape is production-reachable.
- References:
  - src/harpia/install/installer.py:1063
  - src/harpia/install/installer.py:1064
  - src/harpia/install/installer.py:1074
  - src/harpia/install/installer.py:1132
  - install.sh:52
  - .harpia/tasks/current.md:55
- Violated criterion: Acceptance criterion CLI-004-001 in .harpia/tasks/current.md: production installer confirmation with closed/empty stdin exits cleanly with typed not-authorized/stderr behavior, no traceback, and no prompt on stdout.
- Detail: The corrective fix in ConsolePrompt.confirm (print prompt to stderr, catch EOFError/KeyboardInterrupt and return False, so install() raises the typed RealInstallError 'Writing Harpia global configuration was not authorized') fully satisfies the empty-stdin shape: the end-to-end probe with /dev/null shows exit 1, typed message on stderr, prompt on stderr only, no traceback. The closed-fd shape fails earlier and differently: CPython leaves sys.stdin as None when fd 0 is closed at startup, so _flush_pending_tty_input crashes on sys.stdin.isatty() before any prompt, and even if that guard were added, input() raises RuntimeError('lost sys.stdin'), which is also outside main()'s handled set. Both paths therefore surface an interpreter traceback with repository-internal file paths, exactly the failure mode the accepted finding CLI-004-001 described for 'closed/empty stdin'. The residual is the rarer of the two shapes (typical CI passes /dev/null or an empty pipe, which are fixed), so severity is Medium rather than High, matching the severity of the original finding whose harm it partially retains. No partial state is at risk: the crash happens before detection writes or staging, so the failure is still fail-closed with a non-zero exit; the breach is the unclean, untyped exit and traceback for a named criterion input.
- Potential solution: Treat a missing or closed sys.stdin like EOF: guard _flush_pending_tty_input with 'if sys.stdin is not None and sys.stdin.isatty()' and wrap the input() call so OSError and RuntimeError map to the same decline/typed-refusal path as EOFError, so install() raises the existing typed RealInstallError('... was not authorized'). Then add an entry-point test that launches the installer with fd 0 genuinely closed in a subprocess and asserts exit 1, the typed not-authorized message on stderr, no traceback text, and no prompt on stdout.
- position: 0

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 190.2052859950345
- Token usage: input: 2556; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.05, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.83; margin=0.73; probabilities: evidence_missing=0.1, reachable=0.83, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.89; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.94, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

## Finding Low — REV2-C-002

- Level: Low
- Position: 1
- Summary: CLI-004-001 test proof rests on assertions that cannot fail on the failure mode they guard: 'no Traceback' is checked after pytest.raises on a monkeypatched input, with no entry-point, closed-stdin, or interactive-decline coverage.
- Cause: tests/test_install_real.py:499-521 replaces builtins.input with an EOFError raiser and inspects pytest capsys; pytest.raises intercepts the exception in-process so no traceback can ever be printed during the test, making the 'Traceback' not in captured.out/captured.err assertions at tests/test_install_real.py:519-520 unable to detect an unhandled entry-point crash. No test invokes installer.main or install.sh with a truly closed stdin, and no test feeds an interactive decline answer to verify that clause of the criterion.
- Impact: The closed-stdin traceback demonstrated in REV2-C-001 passes the recorded suite unnoticed, so the criterion's 'exits cleanly ... no traceback' and 'interactive decline remains unchanged' clauses have no executable oracle; a regression to a top-level crash at the entry would still leave the suite green.
- Evidence: The recorded full suite (1762 passed, 104 skipped, exit 0) includes both EOF tests and is green while the supplemental probe in REV2-C-001 shows a real traceback for the closed-fd shape; capsys in a pytest.raises test structurally cannot observe a top-level traceback because the interpreter never unwinds; grep over the install test files finds no test that pipes a decline answer or closes fd 0.
- References:
  - tests/test_install_real.py:519
  - tests/test_install_real.py:520
  - tests/test_install_real.py:499
  - tests/test_install_real.py:483
  - .harpia/tasks/current.md:55
- Violated criterion: Acceptance criterion CLI-004-001 in .harpia/tasks/current.md (evidence obligation for clean typed exit, no traceback, and unchanged interactive decline); general verification rule that criterion proof must be able to fail when the behavior is wrong.
- Detail: The typed-refusal and prompt-channel assertions in the two EOF tests are meaningful (they would fail if the prompt went to stdout or the typed error were not raised), but the 'no traceback' assertions are vacuous by construction: pytest.raises catches the exception before any traceback printing, so the assertions only fail if some code explicitly writes the literal 'Traceback'. The criterion's clean-exit claim is really about the production entry mapping exceptions to a clean stderr message and exit code, which is only observable by driving installer.main or install.sh as a subprocess. Combined with the absence of any interactive-decline test ('n' or empty answer) for the 'interactive decline remains unchanged' clause, the evidence for two of the criterion's four clauses would pass even if the behavior were wrong, as REV2-C-001 concretely demonstrates. This is filed separately from REV2-C-001 because the test hardening is an independent deliverable: a narrow behavioral fix at one crash point would leave the other crash point (input() RuntimeError) and the untested decline clause unguarded without entry-level subprocess tests.
- Potential solution: Drive the production installer entry in a subprocess under three stdin shapes (closed fd 0, /dev/null, and piped 'n'), asserting exit code 1, the typed not-authorized message on stderr, absence of traceback text on both streams, and no prompt on stdout; keep the existing in-process tests for the decline and prompt-channel units.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 239.74207299761474
- Token usage: input: 2276; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, inconsistent=0.03, insufficient=0.06, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=evidence_missing; dominant_probability=0.6; margin=0.33; probabilities: evidence_missing=0.6, reachable=0.12, unclear=0.01, unreachable=0.27
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.91; probabilities: defensive_only=0.02, overengineering=0.01, proportionate=0.94, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
