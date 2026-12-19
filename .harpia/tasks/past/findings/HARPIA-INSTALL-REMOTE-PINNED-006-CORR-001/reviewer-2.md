---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 6fce9f3941e9189da0439e9cb48b292c4a746c42f6c554c0bbfedb38d6d89ed9
findings:
- id: r2c-001
  level: Medium
  position: 0
  summary: Signal handling swallows termination outside the installer wait window and races cleanup against an un-reaped installer child, regressing the pre-change abort-on-signal behavior.
  cause: remote-install.sh:13-20 replaced the previous INT/TERM/HUP traps that exited 130 with forward_signal-only handlers that do nothing when installer_pid is empty and never terminate the bootstrap; after forwarding, the script never waits for the signaled child before exit and EXIT-trap cleanup (remote-install.sh:150-168).
  impact: 'A termination request delivered before the installer child exists is ignored entirely: a supplemental probe sending SIGTERM during the (slowed) download phase shows the bootstrap running to completion, invoking the installer, and exiting 0 after the signal. After forwarding, the temporary checkout is deleted while the installer is still alive; a child that defers or ignores its trap can keep performing managed-installation side effects after the bootstrap has reported 143 and cleaned up, which is the impact class accepted finding R2-004 was raised for, and the child is left unreaped.'
  potential_solution: 'Make the trapped-signal path always terminate: forward to the installer child when one exists, wait for and reap that child before proceeding, then exit 130 (or re-raise the signal after cleanup). This single change restores abort-on-signal before the child exists and removes the cleanup race. Extend the focused tests with (a) a signal delivered during a slowed download asserting abort, no installer invocation, and temp cleanup, and (b) an assertion that the child has exited before the temp directory is removed.'
  references:
  - remote-install.sh:13
  - remote-install.sh:18
  - remote-install.sh:150
  - remote-install.sh:152
  - remote-install.sh:161
  - tests/test_remote_installation.py:247
  - .harpia/tasks/current.md:117
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-002
  level: Medium
  position: 1
  summary: 'Accepted finding R2-005''s diagnostic leak is not fixed: the TTY probe still prints the shell error on every no-terminal run, and the test''s substring oracle tolerates the noise.'
  cause: 'remote-install.sh:149 probes with ''if [[ -c /dev/tty ]] && exec 3</dev/tty; then''; -c /dev/tty is true even with no controlling terminal, and the failing exec redirection still writes ''/dev/tty: No such device or address'' to stderr. The tests only assert the substring ''no terminal'' in stderr (tests/test_remote_installation.py:244, 302), so they pass with the noise present.'
  impact: Every clean no-terminal run carries a confusing shell error before the intended message, which is the exact diagnostic defect R2-005 demanded be removed and contradicts the acceptance requirement of bounded, clear diagnostics without masking errors. Because the test certifies the current stderr as acceptable, a regression in the no-terminal diagnostic cannot be distinguished from the noise it already tolerates.
  potential_solution: Probe terminal availability with a redirection whose failure cannot leak (for example (exec 3</dev/tty) 2>/dev/null, then reopen once availability is established), and tighten the tests to assert stderr contains the intended message and no shell error text such as 'No such device' or the script path with a redirection failure.
  references:
  - remote-install.sh:149
  - remote-install.sh:160
  - tests/test_remote_installation.py:244
  - tests/test_remote_installation.py:302
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-003
  level: Medium
  position: 2
  summary: 'The archive-safety test cannot detect removal of the extraction safety checks: it accepts ''unexpected layout'', the message emitted exactly when an unsafe member was extracted and only the post-extraction layout check objected.'
  cause: tests/test_remote_installation.py:222-225 asserts returncode != 0 and that stderr contains either 'unsafe' or 'unexpected layout'; it never asserts the unsafe-member diagnostic specifically nor that nothing was written outside the extraction root. With the guards at remote-install.sh:135-138 deleted, extraction proceeds and the layout check at remote-install.sh:143 produces the accepted alternative phrase.
  impact: The acceptance claim that the focused tests cover traversal, absolute-path, symlink, and hardlink archive members is not backed by an oracle that binds those behaviors to the script's own checks. On the interpreter the recorded run used (Python 3.14), a mutation deleting both guards still passes the test for the symlink, hardlink, and absolute kinds; on admissible Python 3.11-3.13 (requires-python is >=3.11,<3.16, where tarfile has no default filter) it passes for all four kinds, and there the traversal member is actually written outside the extraction root with only the temporary directory bounding the escape.
  potential_solution: 'Assert the specific unsafe-path or unsafe-member message per kind and add an escape oracle: include a member such as ../../escape-target and assert after the run that no such file exists anywhere outside the extraction root. Optionally pass an explicit tarfile filter in the extractor so the incidental interpreter protections stop masking which layer enforces safety.'
  references:
  - tests/test_remote_installation.py:212
  - tests/test_remote_installation.py:222
  - remote-install.sh:135
  - remote-install.sh:137
  - remote-install.sh:139
  - remote-install.sh:143
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-004
  level: Medium
  position: 3
  summary: 'The no-terminal and signal tests are not hermetic: they pass only when the test runner has no controlling terminal and fail when the focused command is run from an interactive terminal.'
  cause: 'remote-install.sh:149 takes the TTY branch whenever the process has a controlling terminal, and the tests neither detach the child from the terminal nor parameterize the branch: test_remote_install_reports_no_terminal_and_passes_eof asserts returncode 0 from a fixture that exits 9 on a TTY stdin, and test_remote_install_forwards_termination_and_cleans_up additionally asserts ''no terminal'' in stderr (tests/test_remote_installation.py:242-244, 302).'
  impact: The recorded '10 passed' evidence is valid only in terminal-free environments. Run from a developer terminal, the same command fails two tests (the fixture installer sees a TTY and exits 9; the signal test sees the TTY branch and no 'no terminal' message), which contradicts the scope requirement for hermetic focused regression tests and means the intended branch coverage silently depends on how the suite is invoked.
  potential_solution: Run the bootstrap with start_new_session (or an equivalent detach) for the no-terminal cases so the child has no controlling terminal regardless of the runner, add a separate case that exercises the TTY branch deliberately, and drop or parameterize the 'no terminal' assertion in the signal test so signal forwarding is verified independently of terminal state.
  references:
  - tests/test_remote_installation.py:228
  - tests/test_remote_installation.py:242
  - tests/test_remote_installation.py:302
  - remote-install.sh:149
  - .harpia/tasks/current.md:87
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-005
  level: Low
  position: 4
  summary: The duplicate-asset test's before-download assertion is vacuous and installer non-invocation is never asserted, so the fail-before-download criterion rests only on a stderr substring.
  cause: tests/test_remote_installation.py:162 asserts not (tmp_path / 'duplicate').exists(), but that path is the fake curl's fixture source for the URL https://fixture/duplicate; no code path ever creates it, so the assertion is true in every world. The test sets no HARPIA_TEST_MARKER and therefore never observes whether the installer was invoked.
  impact: The acceptance criterion that duplicate asset names fail before any asset download or installer invocation is only localized by the 'metadata' substring in stderr. The download-order and installer-non-invocation halves of the criterion are unasserted; a future change that detects duplicates after downloads or that reached the installer would not be distinguished by this oracle.
  potential_solution: Give the duplicate URL a real sentinel source file in the fixture root and assert it was never copied into any output or temp location (point TMPDIR at a test-owned directory and assert it holds no downloaded artifact), and set HARPIA_TEST_MARKER to assert the installer was never invoked.
  references:
  - tests/test_remote_installation.py:153
  - tests/test_remote_installation.py:162
  - tests/test_remote_installation.py:39
  - remote-install.sh:64
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-006
  level: Low
  position: 5
  summary: 'The named no-terminal prompt oracle is missing: no test uses a prompt-attempting installer under EOF stdin, which accepted finding QA-006-001 explicitly required.'
  cause: The delivered no-terminal test (tests/test_remote_installation.py:228-244) uses a fixture installer that only checks '[ -t 0 ]' and never attempts a prompt; the scope named 'no-terminal prompt behavior' and QA-006-001 demanded a no-TTY fake installer that attempts a prompt and asserts a clear nonzero result and cleanup.
  impact: The declared behavior that prompt-dependent paths fail clearly rather than hang and that installer prompts receive EOF is unasserted. A regression that left prompt paths hanging or silently proceeding would keep all ten focused tests green.
  potential_solution: Add a fixture installer that attempts a read on stdin and exits nonzero when it receives EOF; assert a bounded nonzero exit, a clear diagnostic, and temporary-directory cleanup, while retaining the existing no-prompt success case.
  references:
  - tests/test_remote_installation.py:228
  - tests/test_remote_installation.py:231
  - remote-install.sh:161
  - .harpia/tasks/current.md:89
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-007
  level: Low
  position: 6
  summary: The malformed checksum manifest path has no test at all, dropping coverage named in accepted finding QA-006-001, and the manifest-to-artifact binding parser is unguarded by any oracle.
  cause: The checksum tests cover only a digest mismatch against a well-formed SHA256SUMS (tests/test_remote_installation.py:105-122). QA-006-001's required 'malformed checksum manifests' cases were narrowed out of the corrective scope list, which names only 'checksum-failure cleanup', and no test exercises remote-install.sh:102-115.
  impact: The parser at remote-install.sh:102-115 is the only guard binding SHA256SUMS to the expected artifact name and requiring exactly one manifest line. Regressions there (accepting extra lines, a wrong filename, or a malformed digest) would pass all ten focused tests while weakening the fail-closed checksum contract.
  potential_solution: Add hermetic manifest fixtures for zero lines, two lines, a filename that does not match the artifact, a non-hex or wrong-length digest, and non-ASCII content, asserting nonzero exit, no installer invocation, and cleanup; consider wrapping the manifest parser's stderr like the metadata parser's so a decode error cannot surface as a raw traceback.
  references:
  - remote-install.sh:102
  - remote-install.sh:108
  - remote-install.sh:111
  - tests/test_remote_installation.py:105
  - .harpia/tasks/current.md:85
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-008
  level: Low
  position: 7
  summary: The release-workflow consistency test pins hardcoded literals and never parses the workflow or checks README tags against the version source, so the rewritten release.yml is unverified by any delivered oracle.
  cause: tests/test_remote_installation.py:306-313 asserts substring presence of the pinned checkout SHA, the ancestry command fragment, the regex fragment, and the literal 'raw.githubusercontent.com/kerestes/Harpia/v0.1.2/remote-install.sh' in each README. R2-001's proposed consistency oracle (README tag equals v + harpia.__version__; release.yml parses and names harpia-framework-<tag>.tar.gz) was replaced by these literals.
  impact: A version bump that updates the runtime source but not the READMEs keeps all ten tests green, and a future edit that breaks the workflow YAML or its artifact naming also passes, since the only verification of the rewritten workflow this cycle is string containment and the recorded evidence covers only the pytest run. Failures surface only at real tag-push time, which the task itself excludes from testing.
  potential_solution: Assert README tags equal 'v' + harpia.__version__ (importing the version source instead of hardcoding), parse release.yml with a YAML loader in the test and assert the artifact name pattern harpia-framework-<tag>.tar.gz and the strict regex come from the parsed run steps, and record a workflow syntax check in the corrective verification.
  references:
  - tests/test_remote_installation.py:306
  - tests/test_remote_installation.py:308
  - tests/test_remote_installation.py:310
  - tests/test_remote_installation.py:313
  - .github/workflows/release.yml:18
  - .github/workflows/release.yml:38
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: r2c-009
  level: Low
  position: 8
  summary: 'Metadata parser diagnostics are masked: the parser''s stderr, including crash tracebacks, is redirected to a temp file that is never shown and is deleted at cleanup.'
  cause: remote-install.sh:34 redirects the parser's stderr to $tmp_dir/parser-error; on failure the bootstrap prints only its generic wrapper line at remote-install.sh:81 and the captured file is removed by the EXIT trap without ever being read or logged.
  impact: The distinction between malformed metadata (the parser's one-line reason) and an unexpected parser crash (a traceback) is lost, and the wrapper misreports a crash as invalid metadata. This is the masking half of the acceptance requirement that parser failures produce bounded, clear diagnostics without masking errors, and it departs from R2-005's proposed remedy of aborting with the parser's message.
  potential_solution: Echo the captured parser stderr to the bootstrap's stderr (it is already bounded to one line by design) before or instead of the wrapper message, or follow R2-005's remedy and abort with the parser's message; add a test asserting the parser's reason line is observable on malformed metadata and that a parser crash surfaces its error rather than the metadata wrapper.
  references:
  - remote-install.sh:34
  - remote-install.sh:77
  - remote-install.sh:81
  - tests/test_remote_installation.py:190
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
- Task: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 6fce9f3941e9189da0439e9cb48b292c4a746c42f6c554c0bbfedb38d6d89ed9

## Finding Medium — r2c-001

- Level: Medium
- Position: 0
- Summary: Signal handling swallows termination outside the installer wait window and races cleanup against an un-reaped installer child, regressing the pre-change abort-on-signal behavior.
- Cause: remote-install.sh:13-20 replaced the previous INT/TERM/HUP traps that exited 130 with forward_signal-only handlers that do nothing when installer_pid is empty and never terminate the bootstrap; after forwarding, the script never waits for the signaled child before exit and EXIT-trap cleanup (remote-install.sh:150-168).
- Impact: A termination request delivered before the installer child exists is ignored entirely: a supplemental probe sending SIGTERM during the (slowed) download phase shows the bootstrap running to completion, invoking the installer, and exiting 0 after the signal. After forwarding, the temporary checkout is deleted while the installer is still alive; a child that defers or ignores its trap can keep performing managed-installation side effects after the bootstrap has reported 143 and cleaned up, which is the impact class accepted finding R2-004 was raised for, and the child is left unreaped.
- Evidence: Supplemental probes on throwaway copies (no repository runs): SIGTERM at t=0.5s with a 3s-slowed fake curl produced returncode 0 and installer marker 'installed'; SIGTERM during the wait window with a fixture installer whose TERM trap defers behind its running sleep produced bootstrap returncode 143, empty temp dir at bootstrap exit, and the child trap writing its marker after exit showing its checkout already deleted ('gone').
- References:
  - remote-install.sh:13
  - remote-install.sh:18
  - remote-install.sh:150
  - remote-install.sh:152
  - remote-install.sh:161
  - tests/test_remote_installation.py:247
  - .harpia/tasks/current.md:117
- Violated criterion: Acceptance criterion 'Bootstrap signal handling forwards handled termination signals to the installer child and cleans up the temporary directory' read with the preserved handled-interruption contract and accepted finding R2-004 (interruption must stop the run and clean up, not merely forward).
- Detail: The corrective narrows R2-004 to the wait window only. Bash defers a trapped signal until the current foreground child (curl, the python3 parser, the extractor) completes, so a signal during any pre-install phase reaches the handler only after that phase ends; the handler then finds installer_pid empty, forwards nothing, does not exit, and the script proceeds through extraction, starts the installer, and completes a full installation. This is a compatibility regression: the original script trapped INT/TERM/HUP to exit 130, so an interruption aborted with cleanup; the delivered traps only forward. The second facet is ordering: wait is interrupted and returns 143, the handler kills the child, and the script immediately exits and rm -rf's the checkout without reaping the child. A fixture installer whose TERM trap defers behind a running sleep demonstrably executes after the bootstrap exited and observes its own script file already deleted. The new focused test signals only after the fixture installer has written its started marker, so it exercises exactly the one well-behaved window and cannot detect either facet. A minimal additional window also exists between the fork and the installer_pid assignment where a signal forwards to nobody and the subsequent wait can block indefinitely.
- Potential solution: Make the trapped-signal path always terminate: forward to the installer child when one exists, wait for and reap that child before proceeding, then exit 130 (or re-raise the signal after cleanup). This single change restores abort-on-signal before the child exists and removes the cleanup race. Extend the focused tests with (a) a signal delivered during a slowed download asserting abort, no installer invocation, and temp cleanup, and (b) an assertion that the child has exited before the temp directory is removed.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 207.71289500044077
- Token usage: input: 2157; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.86; margin=0.77; probabilities: conflict=0.09, outside=0.05, unclear=0.0, within=0.86
  - reachability: choice=reachable; dominant_probability=0.52; margin=0.18; probabilities: evidence_missing=0.34, reachable=0.52, unclear=0.05, unreachable=0.09
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.78; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.88, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.78; margin=0.59; probabilities: aligned=0.78, mismatch=0.19, missing=0.03, unclear=0.0

## Finding Medium — r2c-002

- Level: Medium
- Position: 1
- Summary: Accepted finding R2-005's diagnostic leak is not fixed: the TTY probe still prints the shell error on every no-terminal run, and the test's substring oracle tolerates the noise.
- Cause: remote-install.sh:149 probes with 'if [[ -c /dev/tty ]] && exec 3</dev/tty; then'; -c /dev/tty is true even with no controlling terminal, and the failing exec redirection still writes '/dev/tty: No such device or address' to stderr. The tests only assert the substring 'no terminal' in stderr (tests/test_remote_installation.py:244, 302), so they pass with the noise present.
- Impact: Every clean no-terminal run carries a confusing shell error before the intended message, which is the exact diagnostic defect R2-005 demanded be removed and contradicts the acceptance requirement of bounded, clear diagnostics without masking errors. Because the test certifies the current stderr as acceptable, a regression in the no-terminal diagnostic cannot be distinguished from the noise it already tolerates.
- Evidence: Supplemental probe of the copied script on a host without a controlling terminal: stderr was exactly '.../remote-install.sh: line 149: /dev/tty: No such device or address' followed by 'No terminal is available; installer prompts will receive EOF', and the test-8 assertion ('no terminal' in stderr) evaluated True over that output.
- References:
  - remote-install.sh:149
  - remote-install.sh:160
  - tests/test_remote_installation.py:244
  - tests/test_remote_installation.py:302
- Violated criterion: Acceptance criterion 'Metadata parser failures and no-terminal fallback produce bounded, clear diagnostics without masking errors', and accepted finding R2-005 which named this exact error text and required a probe that cannot leak a shell error.
- Detail: R2-005's cause statement quoted the literal '/dev/tty: No such device or address' leak and proposed probing with (exec 3</dev/tty) 2>/dev/null before reopening. The corrective restructured the probe into '[[ -c /dev/tty ]] && exec 3</dev/tty' but left the failing redirection unsuppressed, so the leak is unchanged end to end. The delivered test asserts only that the clean message appears somewhere in stderr, never that stderr is clean, so the ten-test pass cannot evidence the diagnostic criterion. The bash semantics were confirmed directly: the failing exec prints the error, the condition evaluates false, and the script continues into the else branch, so the observable contract is one clean message plus one leaked shell error.
- Potential solution: Probe terminal availability with a redirection whose failure cannot leak (for example (exec 3</dev/tty) 2>/dev/null, then reopen once availability is established), and tighten the tests to assert stderr contains the intended message and no shell error text such as 'No such device' or the script path with a redirection failure.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 188.77806499949656
- Token usage: input: 1886; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.84; margin=0.72; probabilities: aligned=0.84, inconsistent=0.12, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.58; margin=0.3; probabilities: evidence_missing=0.28, reachable=0.58, unclear=0.04, unreachable=0.1
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Medium — r2c-003

- Level: Medium
- Position: 2
- Summary: The archive-safety test cannot detect removal of the extraction safety checks: it accepts 'unexpected layout', the message emitted exactly when an unsafe member was extracted and only the post-extraction layout check objected.
- Cause: tests/test_remote_installation.py:222-225 asserts returncode != 0 and that stderr contains either 'unsafe' or 'unexpected layout'; it never asserts the unsafe-member diagnostic specifically nor that nothing was written outside the extraction root. With the guards at remote-install.sh:135-138 deleted, extraction proceeds and the layout check at remote-install.sh:143 produces the accepted alternative phrase.
- Impact: The acceptance claim that the focused tests cover traversal, absolute-path, symlink, and hardlink archive members is not backed by an oracle that binds those behaviors to the script's own checks. On the interpreter the recorded run used (Python 3.14), a mutation deleting both guards still passes the test for the symlink, hardlink, and absolute kinds; on admissible Python 3.11-3.13 (requires-python is >=3.11,<3.16, where tarfile has no default filter) it passes for all four kinds, and there the traversal member is actually written outside the extraction root with only the temporary directory bounding the escape.
- Evidence: Supplemental mutation probe on a throwaway copy with both raise guards deleted: Python 3.14 (the venv interpreter uv run pytest resolves) - symlink, hardlink, and absolute each satisfied the test assertions with stderr 'Release archive has an unexpected layout' (only traversal was incidentally caught by tarfile's default data filter, raising OutsideDestinationError); Python 3.10 unfiltered-extractall behavior representative of 3.11-3.13 - all four kinds satisfied the assertions. A direct micro-check confirmed Python 3.14's data filter silently strips a leading slash from absolute member names instead of raising, so the absolute case extracts benignly and the assertion passes via 'unexpected layout'.
- References:
  - tests/test_remote_installation.py:212
  - tests/test_remote_installation.py:222
  - remote-install.sh:135
  - remote-install.sh:137
  - remote-install.sh:139
  - remote-install.sh:143
- Violated criterion: Acceptance criterion 'The focused tests cover every accepted metadata, archive-safety, checksum-cleanup, interruption, and no-terminal oracle named in this task', specifically the traversal, absolute-path, symlink, and hardlink archive-member oracles named in the scope.
- Detail: The four fixture kinds are well constructed, but the shared oracle collapses them into a disjunction that includes the failure mode of the wrong layer. 'Release archive has an unexpected layout' is printed when extraction succeeded and only the single-root/install.sh layout check failed afterwards, which is precisely what happens when the safety checks are gone: a dangling symlink or a stripped absolute member is extracted and then rejected by layout. The test therefore proves only that the run fails somewhere, not that unsafe members are refused before extraction. The product is additionally protected on Python 3.14 by tarfile's default data filter, but that protection is interpreter-version-dependent, is not part of the tested contract, and does not exist on 3.11-3.13 where the script's own checks are the sole traversal guard.
- Potential solution: Assert the specific unsafe-path or unsafe-member message per kind and add an escape oracle: include a member such as ../../escape-target and assert after the run that no such file exists anywhere outside the extraction root. Optionally pass an explicit tarfile filter in the extractor so the incidental interpreter protections stop masking which layer enforces safety.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 177.06567300047027
- Token usage: input: 2059; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.55; margin=0.35; probabilities: evidence_missing=0.16, reachable=0.55, unclear=0.09, unreachable=0.2
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.95, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, mismatch=0.04, missing=0.02, unclear=0.0

## Finding Medium — r2c-004

- Level: Medium
- Position: 3
- Summary: The no-terminal and signal tests are not hermetic: they pass only when the test runner has no controlling terminal and fail when the focused command is run from an interactive terminal.
- Cause: remote-install.sh:149 takes the TTY branch whenever the process has a controlling terminal, and the tests neither detach the child from the terminal nor parameterize the branch: test_remote_install_reports_no_terminal_and_passes_eof asserts returncode 0 from a fixture that exits 9 on a TTY stdin, and test_remote_install_forwards_termination_and_cleans_up additionally asserts 'no terminal' in stderr (tests/test_remote_installation.py:242-244, 302).
- Impact: The recorded '10 passed' evidence is valid only in terminal-free environments. Run from a developer terminal, the same command fails two tests (the fixture installer sees a TTY and exits 9; the signal test sees the TTY branch and no 'no terminal' message), which contradicts the scope requirement for hermetic focused regression tests and means the intended branch coverage silently depends on how the suite is invoked.
- Evidence: Supplemental runs of the test copies under identical interpreter and PATH: without a controlling terminal the two tests passed (2 passed); under a pty via script -qec the same two tests failed with 'assert 9 == 0' and "assert 'no terminal' in ''" (2 failed).
- References:
  - tests/test_remote_installation.py:228
  - tests/test_remote_installation.py:242
  - tests/test_remote_installation.py:302
  - remote-install.sh:149
  - .harpia/tasks/current.md:87
- Violated criterion: Scope item 'Add hermetic focused regression tests' and acceptance criterion 1 (focused tests cover the named no-terminal and interruption oracles); accepted finding QA-006-001 explicitly required hermetic subprocess cases.
- Detail: Both tests inherit the pytest process's controlling terminal through the subprocess, so the bootstrap's -c /dev/tty probe is environment-sensitive. In a terminal-free runner the else branch runs and the assertions hold; with a controlling terminal the TTY branch runs, stdin is a TTY, the fixture exits 9, and the signal test's message assertion fails. The failure mode is visible (the tests fail rather than silently pass), but the tests are not hermetic and the signal test conflates signal-forwarding coverage with the no-terminal branch by asserting the branch message. A reviewer or implementer cannot reproduce the recorded pass on demand without matching the terminal conditions of the original run.
- Potential solution: Run the bootstrap with start_new_session (or an equivalent detach) for the no-terminal cases so the child has no controlling terminal regardless of the runner, add a separate case that exercises the TTY branch deliberately, and drop or parameterize the 'no terminal' assertion in the signal test so signal forwarding is verified independently of terminal state.
- position: 3

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 219.79520399690955
- Token usage: input: 1846; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.52; probabilities: evidence_missing=0.18, reachable=0.7, unclear=0.06, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — r2c-005

- Level: Low
- Position: 4
- Summary: The duplicate-asset test's before-download assertion is vacuous and installer non-invocation is never asserted, so the fail-before-download criterion rests only on a stderr substring.
- Cause: tests/test_remote_installation.py:162 asserts not (tmp_path / 'duplicate').exists(), but that path is the fake curl's fixture source for the URL https://fixture/duplicate; no code path ever creates it, so the assertion is true in every world. The test sets no HARPIA_TEST_MARKER and therefore never observes whether the installer was invoked.
- Impact: The acceptance criterion that duplicate asset names fail before any asset download or installer invocation is only localized by the 'metadata' substring in stderr. The download-order and installer-non-invocation halves of the criterion are unasserted; a future change that detects duplicates after downloads or that reached the installer would not be distinguished by this oracle.
- Evidence: Static reading of the fixture: run_remote's fake curl copies from HARPIA_FAKE_CURL_ROOT/<name> (here tmp_path/'duplicate') to an output file inside the bootstrap's temp directory; nothing writes tmp_path/'duplicate', so its non-existence carries no information. A supplemental mutation analysis shows the current test still discriminates the old last-URL-wins behavior only incidentally, because the stale URL would make the fake download fail with a cp error lacking the word 'metadata'.
- References:
  - tests/test_remote_installation.py:153
  - tests/test_remote_installation.py:162
  - tests/test_remote_installation.py:39
  - remote-install.sh:64
- Violated criterion: Acceptance criterion 'Duplicate asset names fail before any asset download or installer invocation' (the installer-invocation and download-order halves) and acceptance criterion 1's coverage requirement for the duplicate-asset oracle.
- Detail: The parser's duplicate rejection at remote-install.sh:64-65 is correct and does fire before any download, and the 'metadata' stderr substring does localize the failure stage in the current arrangement. The defect is in the oracle: the named evidence line for 'before any download' cannot fail and the test never looks at the installer marker, so the criterion's strongest claims are unverified and would survive a regression that reordered the checks. The same test also does not isolate TMPDIR, so a future assertion about download artifacts has no test-owned directory to inspect.
- Potential solution: Give the duplicate URL a real sentinel source file in the fixture root and assert it was never copied into any output or temp location (point TMPDIR at a test-owned directory and assert it holds no downloaded artifact), and set HARPIA_TEST_MARKER to assert the installer was never invoked.
- position: 4

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 208.63696200103732
- Token usage: input: 1767; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.03, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.39; margin=0.05; probabilities: evidence_missing=0.23, reachable=0.39, unclear=0.04, unreachable=0.34
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — r2c-006

- Level: Low
- Position: 5
- Summary: The named no-terminal prompt oracle is missing: no test uses a prompt-attempting installer under EOF stdin, which accepted finding QA-006-001 explicitly required.
- Cause: The delivered no-terminal test (tests/test_remote_installation.py:228-244) uses a fixture installer that only checks '[ -t 0 ]' and never attempts a prompt; the scope named 'no-terminal prompt behavior' and QA-006-001 demanded a no-TTY fake installer that attempts a prompt and asserts a clear nonzero result and cleanup.
- Impact: The declared behavior that prompt-dependent paths fail clearly rather than hang and that installer prompts receive EOF is unasserted. A regression that left prompt paths hanging or silently proceeding would keep all ten focused tests green.
- Evidence: Static reading of the fixture installer body: 'if [ -t 0 ]; then exit 9; fi; printf no-terminal > "$HARPIA_TEST_MARKER"' contains no read or other prompt attempt; no other test supplies a prompting installer.
- References:
  - tests/test_remote_installation.py:228
  - tests/test_remote_installation.py:231
  - remote-install.sh:161
  - .harpia/tasks/current.md:89
- Violated criterion: Acceptance criterion 1 'The focused tests cover every accepted ... no-terminal oracle named in this task' for the named 'no-terminal prompt behavior' oracle.
- Detail: The current test does verify two real properties (stdin is not a TTY and the clean message is emitted), but the named oracle is about what happens when a prompt is actually attempted with no terminal: the prompt must receive EOF and the path must fail clearly and cleanly rather than hang or mask the failure. That path goes through the installer's read on the /dev/null stdin provided at remote-install.sh:161 and through the status propagation at remote-install.sh:163-170, and neither is exercised. The behavior itself appears sound by construction (EOF stdin cannot hang a read), so this is a coverage gap against a named criterion rather than an observed defect.
- Potential solution: Add a fixture installer that attempts a read on stdin and exits nonzero when it receives EOF; assert a bounded nonzero exit, a clear diagnostic, and temporary-directory cleanup, while retaining the existing no-prompt success case.
- position: 5

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 190.57362499734154
- Token usage: input: 1713; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.03, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.49; probabilities: evidence_missing=0.21, reachable=0.7, unclear=0.02, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — r2c-007

- Level: Low
- Position: 6
- Summary: The malformed checksum manifest path has no test at all, dropping coverage named in accepted finding QA-006-001, and the manifest-to-artifact binding parser is unguarded by any oracle.
- Cause: The checksum tests cover only a digest mismatch against a well-formed SHA256SUMS (tests/test_remote_installation.py:105-122). QA-006-001's required 'malformed checksum manifests' cases were narrowed out of the corrective scope list, which names only 'checksum-failure cleanup', and no test exercises remote-install.sh:102-115.
- Impact: The parser at remote-install.sh:102-115 is the only guard binding SHA256SUMS to the expected artifact name and requiring exactly one manifest line. Regressions there (accepting extra lines, a wrong filename, or a malformed digest) would pass all ten focused tests while weakening the fail-closed checksum contract.
- Evidence: Static reading: the single manifest fixture used by the tests is '{digest}  {artifact.name}' with a deliberately wrong digest; no fixture covers zero lines, two lines, a mismatched filename, a non-hex digest, or non-ASCII content. The parser's own rejection paths (SystemExit 'SHA256SUMS must contain exactly one release artifact', 'SHA256SUMS does not bind the release artifact') are never asserted.
- References:
  - remote-install.sh:102
  - remote-install.sh:108
  - remote-install.sh:111
  - tests/test_remote_installation.py:105
  - .harpia/tasks/current.md:85
- Violated criterion: Acceptance criterion 1's coverage requirement for checksum oracles, and accepted finding QA-006-001 which named malformed checksum manifests among the required hermetic cases.
- Detail: The corrective scope's Included list restated the checksum requirement as 'checksum-failure cleanup', and that narrower reading is technically covered. However QA-006-001, which is the accepted finding the corrective exists to resolve, named malformed checksum manifests explicitly, and the current behavior of the parser is fail-closed only by code inspection. The digest-mismatch test cannot detect a regression in the line-count, name-binding, or digest-format checks because its manifest is well-formed in all three respects. A secondary observation from the same untested path: a non-ASCII manifest byte raises an uncaught UnicodeDecodeError whose traceback reaches stderr raw and exits via set -e, which is louder than the bounded diagnostics the task wants, though still fail-closed.
- Potential solution: Add hermetic manifest fixtures for zero lines, two lines, a filename that does not match the artifact, a non-hex or wrong-length digest, and non-ASCII content, asserting nonzero exit, no installer invocation, and cleanup; consider wrapping the manifest parser's stderr like the metadata parser's so a decode error cannot surface as a raw traceback.
- position: 6

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 181.28470900046523
- Token usage: input: 1886; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.82; margin=0.66; probabilities: conflict=0.16, outside=0.02, unclear=0.0, within=0.82
  - reachability: choice=reachable; dominant_probability=0.65; margin=0.37; probabilities: evidence_missing=0.28, reachable=0.65, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.91; margin=0.82; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.91, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.77; margin=0.64; probabilities: aligned=0.77, mismatch=0.13, missing=0.1, unclear=0.0

## Finding Low — r2c-008

- Level: Low
- Position: 7
- Summary: The release-workflow consistency test pins hardcoded literals and never parses the workflow or checks README tags against the version source, so the rewritten release.yml is unverified by any delivered oracle.
- Cause: tests/test_remote_installation.py:306-313 asserts substring presence of the pinned checkout SHA, the ancestry command fragment, the regex fragment, and the literal 'raw.githubusercontent.com/kerestes/Harpia/v0.1.2/remote-install.sh' in each README. R2-001's proposed consistency oracle (README tag equals v + harpia.__version__; release.yml parses and names harpia-framework-<tag>.tar.gz) was replaced by these literals.
- Impact: A version bump that updates the runtime source but not the READMEs keeps all ten tests green, and a future edit that breaks the workflow YAML or its artifact naming also passes, since the only verification of the rewritten workflow this cycle is string containment and the recorded evidence covers only the pytest run. Failures surface only at real tag-push time, which the task itself excludes from testing.
- Evidence: Static reading of the assertions; a supplemental YAML parse of the current release.yml succeeded (jobs.publish.steps[1].run parses with a cosmetic leading space on the if line), so this is an evidence and oracle gap rather than an observed defect. The git archive line naming harpia-framework-${RELEASE_TAG}.tar.gz is never asserted by any test.
- References:
  - tests/test_remote_installation.py:306
  - tests/test_remote_installation.py:308
  - tests/test_remote_installation.py:310
  - tests/test_remote_installation.py:313
  - .github/workflows/release.yml:18
  - .github/workflows/release.yml:38
- Violated criterion: Acceptance criterion 1's named 'strict release tag/version and README/workflow consistency where directly observable' oracle, and the verification requirement to record focused checks for the changed workflow.
- Detail: Hardcoding v0.1.2 makes the test a snapshot assertion: it fails on any intentional release bump until the test itself is edited, and it never proves the README tag matches the single version source, which is the drift the consistency oracle was meant to catch. The regex-fragment assertion would still pass if the workflow's tag check were later weakened around that fragment, and nothing asserts the workflow file is valid YAML even though this cycle rewrote it and ran no syntax check (the origin cycle's workflow parse evidence predates the corrective changes and is stale for this diff). The current file is valid per my supplemental parse, so the finding is about the missing oracle and the evidence gap, not current breakage.
- Potential solution: Assert README tags equal 'v' + harpia.__version__ (importing the version source instead of hardcoding), parse release.yml with a YAML loader in the test and assert the artifact name pattern harpia-framework-<tag>.tar.gz and the strict regex come from the parsed run steps, and record a workflow syntax check in the corrective verification.
- position: 7

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 208.11030099866912
- Token usage: input: 1870; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.85; margin=0.76; probabilities: aligned=0.85, inconsistent=0.05, insufficient=0.09, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.88; margin=0.81; probabilities: conflict=0.05, outside=0.07, unclear=0.0, within=0.88
  - reachability: choice=evidence_missing; dominant_probability=0.61; margin=0.32; probabilities: evidence_missing=0.61, reachable=0.29, unclear=0.05, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.71; margin=0.48; probabilities: defensive_only=0.01, overengineering=0.05, proportionate=0.71, scope_expansion=0.23, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.83; margin=0.71; probabilities: aligned=0.83, mismatch=0.12, missing=0.04, unclear=0.01

## Finding Low — r2c-009

- Level: Low
- Position: 8
- Summary: Metadata parser diagnostics are masked: the parser's stderr, including crash tracebacks, is redirected to a temp file that is never shown and is deleted at cleanup.
- Cause: remote-install.sh:34 redirects the parser's stderr to $tmp_dir/parser-error; on failure the bootstrap prints only its generic wrapper line at remote-install.sh:81 and the captured file is removed by the EXIT trap without ever being read or logged.
- Impact: The distinction between malformed metadata (the parser's one-line reason) and an unexpected parser crash (a traceback) is lost, and the wrapper misreports a crash as invalid metadata. This is the masking half of the acceptance requirement that parser failures produce bounded, clear diagnostics without masking errors, and it departs from R2-005's proposed remedy of aborting with the parser's message.
- Evidence: Supplemental probe with draft metadata on the copied script: stderr was exactly 'Harpia release metadata is invalid; refusing installation' and did not contain the parser's own reason line 'Release metadata is missing, malformed, or not a stable release.'; the parser message visible check evaluated False.
- References:
  - remote-install.sh:34
  - remote-install.sh:77
  - remote-install.sh:81
  - tests/test_remote_installation.py:190
- Violated criterion: Acceptance criterion 'Metadata parser failures and no-terminal fallback produce bounded, clear diagnostics without masking errors'; accepted finding R2-005 proposed aborting with the parser's message on failure.
- Detail: Fail-closed behavior and the unbound-variable noise from R2-005 are genuinely fixed: the parser status is captured via the if ! form, the array is populated only on success, and the six-line count check bounds the protocol. What remains is diagnostic quality: the parser writes a purposefully generic reason to stderr, which is captured to a file that no code path surfaces, so the user-visible message is the wrapper's own generic line and any unexpected interpreter failure is silently converted into 'metadata is invalid'. The delivered test asserts only that the wrapper's substring appears, so it cannot distinguish surfaced from masked parser diagnostics. Impact is diagnostic quality on a fail-closed path, consistent with Low severity.
- Potential solution: Echo the captured parser stderr to the bootstrap's stderr (it is already bounded to one line by design) before or instead of the wrapper message, or follow R2-005's remedy and abort with the parser's message; add a test asserting the parser's reason line is observable on malformed metadata and that a parser crash surfaces its error rather than the metadata wrapper.
- position: 8

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 194.43395599955693
- Token usage: input: 1761; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.84; probabilities: aligned=0.9, inconsistent=0.04, insufficient=0.06, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.62; margin=0.39; probabilities: evidence_missing=0.23, reachable=0.62, unclear=0.05, unreachable=0.1
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0
