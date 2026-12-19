---
participant_id: reviewer
task_id: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 3d97a9b9a67df3f7e22ac17bb66def5d1fc8761d2ee87653eb8f7afb392633ae
findings:
- id: reviewer-corr002-no-terminal-not-hermetic
  level: Medium
  position: 0
  summary: No-terminal and EOF tests inherit the reviewer's stdin
  cause: run_remote passes stdin=None through to subprocess.run, so the no-terminal and prompt tests do not supply a controlled closed descriptor.
  impact: The tests can block or take the terminal branch on an interactive runner and therefore do not establish the required hermetic no-terminal/actual-EOF behavior.
  potential_solution: Make the helper use an explicitly closed pipe or subprocess.DEVNULL for non-terminal cases, and provide a separate explicit PTY only for the terminal case; ensure the prompt test's read observes that controlled EOF.
  references:
  - tests/test_remote_installation.py:39-86
  - tests/test_remote_installation.py:301-345
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: reviewer-corr002-signal-oracle-does-not-prove-child-phase
  level: Low
  position: 1
  summary: Installer-signal test does not prove the child started
  cause: The signal test polls for the marker but never asserts that it exists before sending SIGTERM.
  impact: A regression that terminates during download or before installer invocation can satisfy the test without exercising signal forwarding to, or reaping of, an installer child.
  potential_solution: Require the marker to exist and contain the start sentinel before sending SIGTERM, then add a child-liveness/reaping oracle that remains disposable and does not rely solely on temporary-directory deletion.
  references:
  - tests/test_remote_installation.py:466-482
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: reviewer-corr002-archive-absolute-oracle-incomplete
  level: Low
  position: 2
  summary: Archive safety test omits an absolute-path escape oracle
  cause: The unsafe archive test checks only relative outside paths and source-root paths after the process exits; it does not assert that the absolute member cannot create its absolute target.
  impact: A regression that extracted an absolute archive member could write outside the extraction root while all current assertions still pass, so the required absolute-member and pre-extraction safety evidence is incomplete.
  potential_solution: Use a disposable absolute sentinel under the approved temporary review area or an extraction helper fixture whose attempted writes are observable, and assert it remains absent while each unsafe member is rejected before extraction.
  references:
  - tests/test_remote_installation.py:211-249
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: reviewer-corr002-workflow-test-does-not-assert-strict-tag-check
  level: Low
  position: 3
  summary: Workflow consistency test does not verify the strict tag regex
  cause: The test checks for generic tag-related substrings but never asserts the workflow's strict vMAJOR.MINOR.PATCH regular expression or tag trigger.
  impact: The workflow could lose the strict stable-tag validation while retaining RELEASE_TAG, v$version, and merge-base text and still pass the focused oracle.
  potential_solution: Parse the workflow fields and assert the exact tag trigger plus a meaningful strict-regex pattern (or execute the validation fragment against valid and invalid synthetic tag values without contacting GitHub).
  references:
  - tests/test_remote_installation.py:485-518
  - .github/workflows/release.yml:3-6
  - .github/workflows/release.yml:23-27
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-INSTALL-REMOTE-PINNED-006-CORR-002
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 3d97a9b9a67df3f7e22ac17bb66def5d1fc8761d2ee87653eb8f7afb392633ae

## Finding Medium — reviewer-corr002-no-terminal-not-hermetic

- Level: Medium
- Position: 0
- Summary: No-terminal and EOF tests inherit the reviewer's stdin
- Cause: run_remote passes stdin=None through to subprocess.run, so the no-terminal and prompt tests do not supply a controlled closed descriptor.
- Impact: The tests can block or take the terminal branch on an interactive runner and therefore do not establish the required hermetic no-terminal/actual-EOF behavior.
- Evidence: The helper forwards its stdin argument unchanged and defaults it to None; both no-terminal tests call it without stdin. The prompt fixture performs a real read, but the test does not close or replace the inherited descriptor.
- References:
  - tests/test_remote_installation.py:39-86
  - tests/test_remote_installation.py:301-345
- Violated criterion: No-terminal fallback emits only bounded intentional diagnostics; terminal-dependent tests are hermetic in both interactive and non-interactive runners, and prompt-dependent no-terminal behavior is tested with an actual stdin read receiving EOF.
- Detail: run_remote declares stdin: int | None and passes stdin=stdin to subprocess.run. With the default None, the child inherits the pytest process descriptor rather than receiving a test-controlled EOF. test_remote_install_reports_no_terminal_and_passes_eof and test_remote_install_prompt_receives_real_eof_without_installer_invocation both omit stdin. Consequently an interactive invocation can enter the terminal branch, and a prompt read can wait for external input; the focused pass recorded in the usual noninteractive environment does not prove the acceptance criterion across both runner modes. The shell's explicit </dev/null branch is correct, but this test boundary does not exercise it hermetically.
- Potential solution: Make the helper use an explicitly closed pipe or subprocess.DEVNULL for non-terminal cases, and provide a separate explicit PTY only for the terminal case; ensure the prompt test's read observes that controlled EOF.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 234.940212998481
- Token usage: input: 1689; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, inconsistent=0.01, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.66; margin=0.4; probabilities: evidence_missing=0.26, reachable=0.66, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.0, overengineering=0.02, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

## Finding Low — reviewer-corr002-signal-oracle-does-not-prove-child-phase

- Level: Low
- Position: 1
- Summary: Installer-signal test does not prove the child started
- Cause: The signal test polls for the marker but never asserts that it exists before sending SIGTERM.
- Impact: A regression that terminates during download or before installer invocation can satisfy the test without exercising signal forwarding to, or reaping of, an installer child.
- Evidence: The test breaks out of its polling loop when the marker appears, but then unconditionally sends SIGTERM and only asserts nonzero status, diagnostic text, and temporary-root cleanup.
- References:
  - tests/test_remote_installation.py:466-482
- Violated criterion: Signals during installer execution are forwarded, the child is reaped, and cleanup does not race a live child.
- Detail: The fixture writes 'started' when the installer begins, but after up to 50 polling iterations the test does not assert marker.exists() or its contents. It sends SIGTERM regardless. Thus the test can pass if the bootstrap is still in download/extraction, or if installer invocation is removed, and it has no oracle that termination occurred during installer execution. The implementation visibly forwards to active_pid and waits, but this focused regression test does not establish that path or child reaping.
- Potential solution: Require the marker to exist and contain the start sentinel before sending SIGTERM, then add a child-liveness/reaping oracle that remains disposable and does not rely solely on temporary-directory deletion.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 185.46994600183098
- Token usage: input: 1576; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.82; margin=0.72; probabilities: aligned=0.82, inconsistent=0.1, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.65; margin=0.37; probabilities: evidence_missing=0.28, reachable=0.65, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — reviewer-corr002-archive-absolute-oracle-incomplete

- Level: Low
- Position: 2
- Summary: Archive safety test omits an absolute-path escape oracle
- Cause: The unsafe archive test checks only relative outside paths and source-root paths after the process exits; it does not assert that the absolute member cannot create its absolute target.
- Impact: A regression that extracted an absolute archive member could write outside the extraction root while all current assertions still pass, so the required absolute-member and pre-extraction safety evidence is incomplete.
- Evidence: _unsafe_artifact creates /absolute.txt for the absolute case, but the test only checks tmp_path/outside.txt and tmp_path/source/outside.txt for every case.
- References:
  - tests/test_remote_installation.py:211-249
- Violated criterion: Archive tests prove traversal, absolute, symlink, and hardlink members are rejected before extraction and cannot create paths outside the extraction root.
- Detail: The implementation performs a complete member pre-scan before extractall, which is the intended behavior. However, the test's absolute case uses the member name /absolute.txt and never checks that path (or a controlled absolute sentinel) remains absent. Its generic assertions therefore do not distinguish a faulty extractor that writes the absolute target from the corrected implementation. The test also infers pre-extraction rejection indirectly rather than recording an extraction-root/escape oracle for each member kind.
- Potential solution: Use a disposable absolute sentinel under the approved temporary review area or an extraction helper fixture whose attempted writes are observable, and assert it remains absent while each unsafe member is rejected before extraction.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 176.7432210035622
- Token usage: input: 1590; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.48; margin=0.05; probabilities: evidence_missing=0.43, reachable=0.48, unclear=0.05, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.94; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.96, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — reviewer-corr002-workflow-test-does-not-assert-strict-tag-check

- Level: Low
- Position: 3
- Summary: Workflow consistency test does not verify the strict tag regex
- Cause: The test checks for generic tag-related substrings but never asserts the workflow's strict vMAJOR.MINOR.PATCH regular expression or tag trigger.
- Impact: The workflow could lose the strict stable-tag validation while retaining RELEASE_TAG, v$version, and merge-base text and still pass the focused oracle.
- Evidence: The workflow contains the strict regex, but the test only asserts that the validation script contains git merge-base, RELEASE_TAG, and v$version; it does not inspect the regex or the on.push.tags rule.
- References:
  - tests/test_remote_installation.py:485-518
  - .github/workflows/release.yml:3-6
  - .github/workflows/release.yml:23-27
- Violated criterion: Workflow tests derive README expectations from harpia.__version__, parse the workflow YAML, and verify artifact naming and strict tag/ancestry checks.
- Detail: The test does parse the YAML, derives README references from harpia.__version__, and checks artifact naming and ancestry text. It does not verify the strict tag syntax requirement, however: a broad or absent regex could pass these substring assertions. It also does not verify the tag-trigger configuration. Since the task explicitly names strict tag checks as an acceptance item, the current oracle is incomplete even though the current workflow implementation has the desired regex.
- Potential solution: Parse the workflow fields and assert the exact tag trigger plus a meaningful strict-regex pattern (or execute the validation fragment against valid and invalid synthetic tag values without contacting GitHub).

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 200.3696349929669
- Token usage: input: 1598; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.73; margin=0.5; probabilities: aligned=0.73, inconsistent=0.02, insufficient=0.23, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.55; margin=0.16; probabilities: evidence_missing=0.39, reachable=0.55, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0
