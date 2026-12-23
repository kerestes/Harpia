---
participant_id: qa-regression-reviewer
task_id: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: fad053d7988c21e76f1b842321133a1b8f6573820183601854d6fa3191f615f4
findings:
- id: QA-BANNER-001
  level: Medium
  position: 0
  summary: Remote integration never reaches or verifies installation activity.
  cause: The only new remote integration supplies EOF on stdin and expects a failing process, then checks only for the banner.
  impact: A regression that prevents activity from appearing during remote install apply can pass the required focused and complete suites.
  potential_solution: Add a simulated remote integration with isolated HOME/XDG, a TTY-backed authorization response, and controlled disposable staging dependencies; observe a real activity stage and its termination without live network or host installation.
  references:
  - tests/test_remote_installation.py:195
  - tests/test_remote_installation.py:206
  - tests/test_remote_installation.py:244
  - src/harpia/install/installer.py:1004
  - src/harpia/install/installer.py:1028
  - .harpia/tasks/current.md:51
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-BANNER-002
  level: Medium
  position: 1
  summary: Interruption cleanup is tested only on the presentation helper, not the installer or updater lifecycle.
  cause: The added interruption test directly raises KeyboardInterrupt inside TerminalProgress after a synthetic stage; it does not interrupt a real apply/update operation after the activity thread is running.
  impact: It cannot detect wiring failures that bypass cleanup or break rollback, exit behavior, and diagnostic presentation when actual work is interrupted with activity enabled.
  potential_solution: Exercise an actual installer and updater entrypoint with TTY output, isolated fake staging dependencies and a controlled interruption after a real stage starts; assert termination, observable error/exit behavior, no subsequent activity, and preservation or rollback of the synthetic prior installation.
  references:
  - tests/test_install_terminal_progress.py:19
  - tests/test_install_terminal_progress.py:32
  - tests/test_install_lifecycle_stage1_stage2.py:200
  - tests/test_install_update.py:130
  - .harpia/tasks/current.md:92
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: QA-BANNER-003
  level: Low
  position: 2
  summary: Periodic activity test depends on a 200 ms scheduling margin.
  cause: The test waits 2.2 seconds for a background thread scheduled on a two-second timer and immediately requires the second frame.
  impact: A loaded or paused test worker can fail the suite despite correct behavior, reducing repeatability of the architect's hard gate.
  potential_solution: Use a test-owned signaling stream or controlled timing seam to synchronize on the observed second frame with a generous bounded timeout, then assert no output after shutdown without relying on a narrow sleep margin.
  references:
  - src/harpia/install/terminal_progress.py:53
  - tests/test_install_terminal_progress.py:55
  - tests/test_install_terminal_progress.py:62
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-CLI-BANNER-INSTALL-UPDATE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: fad053d7988c21e76f1b842321133a1b8f6573820183601854d6fa3191f615f4

## Finding Medium — QA-BANNER-001

- Level: Medium
- Position: 0
- Summary: Remote integration never reaches or verifies installation activity.
- Cause: The only new remote integration supplies EOF on stdin and expects a failing process, then checks only for the banner.
- Impact: A regression that prevents activity from appearing during remote install apply can pass the required focused and complete suites.
- Evidence: The remote test passes stdout=slave but leaves stdin at its default, so run_remote uses subprocess.DEVNULL; it asserts a nonzero exit and only the banner. Installer.install requests authorization before constructing StagingLifecycle, the first consumer of the activity callback.
- References:
  - tests/test_remote_installation.py:195
  - tests/test_remote_installation.py:206
  - tests/test_remote_installation.py:244
  - src/harpia/install/installer.py:1004
  - src/harpia/install/installer.py:1028
  - .harpia/tasks/current.md:51
- Violated criterion: Remote bootstrap invocation of install apply reaches the same activity behavior; focused behavioral tests include remote-invocation integration without live network or host installation.
- Detail: The test does exercise the extracted real installer through the remote bootstrap and observes a TTY banner, but it does not authorize the install, observe a staging label, or verify periodic activity and shutdown on that route. Its nonzero assertion makes the pre-staging failure expected. Local in-process installer activity tests do not exercise the remote bootstrap/TTY inheritance boundary. The architect explicitly recorded this gap; it is not evidence that the remote implementation itself is broken.
- Potential solution: Add a simulated remote integration with isolated HOME/XDG, a TTY-backed authorization response, and controlled disposable staging dependencies; observe a real activity stage and its termination without live network or host installation.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 1811.09283099795
- Token usage: input: 1556; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.04, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.44; margin=0.12; probabilities: evidence_missing=0.44, reachable=0.21, unclear=0.03, unreachable=0.32
  - solution_proportionality: choice=proportionate; dominant_probability=0.93; margin=0.87; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.93, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, mismatch=0.04, missing=0.02, unclear=0.0

## Finding Medium — QA-BANNER-002

- Level: Medium
- Position: 1
- Summary: Interruption cleanup is tested only on the presentation helper, not the installer or updater lifecycle.
- Cause: The added interruption test directly raises KeyboardInterrupt inside TerminalProgress after a synthetic stage; it does not interrupt a real apply/update operation after the activity thread is running.
- Impact: It cannot detect wiring failures that bypass cleanup or break rollback, exit behavior, and diagnostic presentation when actual work is interrupted with activity enabled.
- Evidence: The sole added interruption test constructs TerminalProgress directly and raises KeyboardInterrupt in its with block. The TTY installer and updater tests cover successful in-process lifecycles, while the updater failure test uses a stub that fails before starting real updater stages. The task record also acknowledges helper-boundary interruption coverage only.
- References:
  - tests/test_install_terminal_progress.py:19
  - tests/test_install_terminal_progress.py:32
  - tests/test_install_lifecycle_stage1_stage2.py:200
  - tests/test_install_update.py:130
  - .harpia/tasks/current.md:92
- Violated criterion: TTY activity is stopped on interruption, installer/updater recovery and exit statuses remain unchanged, and focused behavioral tests cover errors and interruption through observable behavior.
- Detail: The helper test establishes cleanup for a synchronous exception at that helper boundary, not the integration of actual lifecycle work, subprocess interruption, rollback, and terminal activity. Existing lifecycle tests that do not enable TTY activity cannot alone establish their interaction with the new thread. This is a coverage gap, not an assertion that rollback currently fails.
- Potential solution: Exercise an actual installer and updater entrypoint with TTY output, isolated fake staging dependencies and a controlled interruption after a real stage starts; assert termination, observable error/exit behavior, no subsequent activity, and preservation or rollback of the synthetic prior installation.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 1138.7217110022902
- Token usage: input: 1545; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, inconsistent=0.0, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=evidence_missing; dominant_probability=0.69; margin=0.5; probabilities: evidence_missing=0.69, reachable=0.19, unclear=0.05, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.88; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.94, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — QA-BANNER-003

- Level: Low
- Position: 2
- Summary: Periodic activity test depends on a 200 ms scheduling margin.
- Cause: The test waits 2.2 seconds for a background thread scheduled on a two-second timer and immediately requires the second frame.
- Impact: A loaded or paused test worker can fail the suite despite correct behavior, reducing repeatability of the architect's hard gate.
- Evidence: The worker waits two seconds before rendering, while test_activity_advances_and_stops waits only 2.2 seconds before leaving the context; leaving sets the stop event and joins, so a delayed worker never emits the expected slash frame.
- References:
  - src/harpia/install/terminal_progress.py:53
  - tests/test_install_terminal_progress.py:55
  - tests/test_install_terminal_progress.py:62
- Violated criterion: Focused behavioral tests must provide repeatable evidence of stage activity and cessation.
- Detail: If scheduling delays the worker beyond the narrow 0.2-second margin, the main thread exits the context and sets the stop event; the worker then exits without rendering its second frame, and the assertion fails. The later fixed 2.2-second sleep also adds unnecessary wall-clock cost and only samples absence over that interval.
- Potential solution: Use a test-owned signaling stream or controlled timing seam to synchronize on the observed second frame with a generous bounded timeout, then assert no output after shutdown without relying on a narrow sleep margin.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 4117.646480000985
- Token usage: input: 1459; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.92; probabilities: conflict=0.0, outside=0.04, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.51; probabilities: evidence_missing=0.19, reachable=0.7, unclear=0.06, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.91; probabilities: defensive_only=0.01, overengineering=0.02, proportionate=0.94, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0
