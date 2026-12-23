---
participant_id: reviewer-2
task_id: HARPIA-REMOTE-INSTALL-PIPE-TTY-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: e898c1cb66a86c54de84289d301c12218fa9d087ed05a881b8db55194acea991
findings:
- id: R2-PIPE-TTY-001
  level: High
  position: 0
  summary: 'The reintroduced /dev/tty probe makes two unchanged no-terminal tests environment-dependent: they pass only when the test runner has no controlling terminal, and one of them hangs indefinitely otherwise.'
  cause: remote-install.sh:202 now takes the terminal branch whenever the process has a controlling terminal, regardless of stdin, whereas the previous branch at remote-install.sh:200 keyed solely on [[ -t 0 ]] and was therefore deterministic. tests/test_remote_installation.py:638 (test_remote_install_reports_no_terminal_and_passes_eof) and tests/test_remote_installation.py:659 (test_remote_install_prompt_receives_real_eof_without_installer_invocation) still launch through run_remote (tests/test_remote_installation.py:199-207), which uses subprocess.run without start_new_session and without a timeout, so the child inherits the pytest runner's controlling terminal and the tests' assertions still encode the old stdin-only branch selection.
  impact: The recorded 2254-passed suite is valid only in terminal-free environments. Run from a developer terminal (the documented implementer perimeter 'uv run pytest -q tests/test_remote_installation.py'), test_remote_install_reports_no_terminal_and_passes_eof fails because the fixture at tests/test_remote_installation.py:343-346 style sees a TTY stdin and exits 9 against the asserted returncode 0 and the asserted 'no terminal' message is never printed; test_remote_install_prompt_receives_real_eof_without_installer_invocation hangs indefinitely because its fixture 'read' blocks on the real terminal and subprocess.run has no timeout, and it may consume real terminal input from the developer. The regression tests for acceptance criteria 3 and 4 are not reproducible across environments.
  potential_solution: Launch the no-terminal cases detached from the controlling terminal (add start_new_session=True to run_remote or give these two tests a detached helper), and give any fixture that reads input a bounded read so it can never block on a real terminal; alternatively parameterize terminal state explicitly so each branch is exercised by construction. Then rerun the focused perimeter both terminal-free and under a pty to confirm identical results. No production-code change is strictly required for this finding.
  references:
  - remote-install.sh:200-207
  - remote-install.sh:202
  - tests/test_remote_installation.py:199-207
  - tests/test_remote_installation.py:638-656
  - tests/test_remote_installation.py:659-682
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - decider_unavailable
- id: R2-PIPE-TTY-002
  level: Informational
  position: 1
  summary: The reported RED evidence cannot be tied to the current parameterized test identifiers, so the RED-to-GREEN trail for the new piped cases is not traceable to the delivered tests.
  cause: The implementer reported RED then GREEN for 'the piped real-installer case', but the RED parameter identifier as reported differs from the current parametrization (piped,answer) added at tests/test_remote_installation.py:210; the task record itself discloses the mismatch at .harpia/tasks/current.md:96-99.
  impact: The acceptance-criterion-1 and criterion-4 evidence rests partly on an assertion whose recorded identifier does not match the delivered tests; a reader cannot confirm the RED run covered the piped acceptance and refusal cases now present. No behavioral defect is implied, and the GREEN runs (24 passed twice) do match the current test count.
  potential_solution: Re-run and record the RED phase against the current parameterized identifiers (for example by temporarily reverting only the remote-install.sh hunk), or amend the implementation-evidence section with the exact identifier mapping; no code change is required.
  references:
  - .harpia/tasks/current.md:96-99
  - tests/test_remote_installation.py:210
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - decider_unavailable
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-REMOTE-INSTALL-PIPE-TTY-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: e898c1cb66a86c54de84289d301c12218fa9d087ed05a881b8db55194acea991

## Finding High — R2-PIPE-TTY-001

- Level: High
- Position: 0
- Summary: The reintroduced /dev/tty probe makes two unchanged no-terminal tests environment-dependent: they pass only when the test runner has no controlling terminal, and one of them hangs indefinitely otherwise.
- Cause: remote-install.sh:202 now takes the terminal branch whenever the process has a controlling terminal, regardless of stdin, whereas the previous branch at remote-install.sh:200 keyed solely on [[ -t 0 ]] and was therefore deterministic. tests/test_remote_installation.py:638 (test_remote_install_reports_no_terminal_and_passes_eof) and tests/test_remote_installation.py:659 (test_remote_install_prompt_receives_real_eof_without_installer_invocation) still launch through run_remote (tests/test_remote_installation.py:199-207), which uses subprocess.run without start_new_session and without a timeout, so the child inherits the pytest runner's controlling terminal and the tests' assertions still encode the old stdin-only branch selection.
- Impact: The recorded 2254-passed suite is valid only in terminal-free environments. Run from a developer terminal (the documented implementer perimeter 'uv run pytest -q tests/test_remote_installation.py'), test_remote_install_reports_no_terminal_and_passes_eof fails because the fixture at tests/test_remote_installation.py:343-346 style sees a TTY stdin and exits 9 against the asserted returncode 0 and the asserted 'no terminal' message is never printed; test_remote_install_prompt_receives_real_eof_without_installer_invocation hangs indefinitely because its fixture 'read' blocks on the real terminal and subprocess.run has no timeout, and it may consume real terminal input from the developer. The regression tests for acceptance criteria 3 and 4 are not reproducible across environments.
- Evidence: Supplemental probe (synthetic launcher replicating remote-install.sh:200-208 verbatim plus the two tests' fixture bodies, run in /tmp/opencode/HARPIA-REMOTE-INSTALL-PIPE-TTY-001/reviewer-2/): detached with setsid and no controlling terminal both fixtures behave as asserted (rc=0, 'no-terminal'/'eof', 'No terminal is available; installer prompts will receive EOF'); attached to a real controlling PTY via setsid+TIOCSCTTY with stdin=/dev/dev/null, the launcher selects installer_input=/dev/fd/11 instead of /dev/null, the exit-9-on-tty fixture returns rc=9 with no 'no terminal' message, and the read fixture hangs (killed after 3 seconds). Limits: synthetic copy, not the repository suite, and the architect's harness run is consistent with a terminal-free environment.
- References:
  - remote-install.sh:200-207
  - remote-install.sh:202
  - tests/test_remote_installation.py:199-207
  - tests/test_remote_installation.py:638-656
  - tests/test_remote_installation.py:659-682
- Violated criterion: Acceptance criteria 3 and 4: no-terminal and inaccessible-terminal behavior must be covered by regression tests that verify the behavior itself and isolate the run, not tests whose pass/fail depends on whether the test runner happens to hold a controlling terminal.
- Detail: The change itself is sound: with a pipe on stdin and an accessible controlling terminal the installer now gets /dev/fd/N on that terminal, and with no controlling terminal the { exec {terminal_fd}</dev/tty; } probe fails and the else branch hands the installer /dev/null, so EOF still declines and nothing treats EOF as approval. The defect is in the regression blast radius on the test side. Before the change, the branch was 'if [[ -t 0 ]]; then /dev/stdin else /dev/null', so any non-tty stdin deterministically produced the no-terminal message and EOF, and the two run_remote-based tests asserted exactly that in every environment. After the change, a non-tty stdin with an accessible controlling terminal produces the terminal branch instead, and those two tests neither detach the child from the controlling terminal nor parameterize the branch, so their assertions hold only when the runner is terminal-free. The architect's full-suite run and the implementer's focused runs were produced in such a terminal-free environment, which is why 2254 passed; the same evidence is not reproducible from a developer terminal. Note the repository history already carried this precise defect shape for an earlier /dev/tty probe iteration (recorded in .harpia/tasks/past/findings/HARPIA-INSTALL-REMOTE-PINNED-006-CORR-001 and CORR-002), and the fix then in play was to detach the no-terminal cases; the current change reintroduces the probe without carrying that test-side remediation. The two other no-terminal-relevant tests are safe: test_remote_real_install_eof_declines_with_failure uses start_new_session=True, as do the owned_process-based signal tests. Verified: the branch-selection difference, the exit-9 fixture outcome, and the hang, via the synthetic probe. Not verified: running the repository tests themselves under a terminal (not authorized for this review), so the exact pytest failure text is inferred from the fixture bodies and the probe.
- Potential solution: Launch the no-terminal cases detached from the controlling terminal (add start_new_session=True to run_remote or give these two tests a detached helper), and give any fixture that reads input a bounded read so it can never block on a real terminal; alternatively parameterize terminal state explicitly so each branch is exercised by construction. Then rerun the focused perimeter both terminal-free and under a pty to confirm identical results. No production-code change is strictly required for this finding.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: decider_unavailable
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Informational — R2-PIPE-TTY-002

- Level: Informational
- Position: 1
- Summary: The reported RED evidence cannot be tied to the current parameterized test identifiers, so the RED-to-GREEN trail for the new piped cases is not traceable to the delivered tests.
- Cause: The implementer reported RED then GREEN for 'the piped real-installer case', but the RED parameter identifier as reported differs from the current parametrization (piped,answer) added at tests/test_remote_installation.py:210; the task record itself discloses the mismatch at .harpia/tasks/current.md:96-99.
- Impact: The acceptance-criterion-1 and criterion-4 evidence rests partly on an assertion whose recorded identifier does not match the delivered tests; a reader cannot confirm the RED run covered the piped acceptance and refusal cases now present. No behavioral defect is implied, and the GREEN runs (24 passed twice) do match the current test count.
- Evidence: Task record .harpia/tasks/current.md:96-99 states the RED parameter identifier as reported differs from the current parameterized test identifiers; the current parametrization at tests/test_remote_installation.py:210 covers (False,'y'), (True,'y'), (True,'n') with 24 tests in the focused file, consistent with the recorded GREEN counts.
- References:
  - .harpia/tasks/current.md:96-99
  - tests/test_remote_installation.py:210
- Violated criterion: AGENTS.md completion-report rule that validation evidence must match what actually ran: a RED claim must correspond to the delivered regression tests, or the mapping must be recorded.
- Detail: This is an evidence-bookkeeping gap the architect already disclosed rather than a hidden defect. TDD provenance matters here because acceptance criterion 4 names specific regression cases (real controlling PTY with piped input, no-terminal, refusal, direct input) and the RED run is the only evidence that those cases fail without the fix. Because the identifier mismatch is disclosed and the GREEN runs align with the current 24 tests, the residual risk is limited to unverifiable RED provenance. A re-recorded RED run against the current identifiers, or an explicit mapping from the reported identifier to the current parameterization in the task record, would close it.
- Potential solution: Re-run and record the RED phase against the current parameterized identifiers (for example by temporarily reverting only the remote-install.sh hunk), or amend the implementation-evidence section with the exact identifier mapping; no code change is required.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: decider_unavailable
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none
