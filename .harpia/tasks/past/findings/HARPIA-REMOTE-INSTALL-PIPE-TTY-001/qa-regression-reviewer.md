---
participant_id: qa-regression-reviewer
task_id: HARPIA-REMOTE-INSTALL-PIPE-TTY-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: cadbf1aac876ede25f6f96c2db25116e0fba0bec45115a6328cbb8ddaa2302a2
findings:
- id: QA-TTY-SIGNAL-001
  level: Low
  position: 0
  summary: Interruption during the new controlling-terminal flow lacks regression evidence
  cause: The signal regression uses only a detached, no-terminal execution; the new real controlling-PTY cases never interrupt the installer.
  impact: The suite does not establish that interruption of the newly introduced piped interactive path forwards the signal and cleans up without leaving an active child or temporary checkout.
  potential_solution: Add a bounded synthetic-release test with piped bootstrap input and a foreground controlling PTY, interrupt while the child is active at the prompt, and assert non-success, child termination and temporary-directory cleanup without modifying a real home or using network.
  references:
  - tests/test_remote_installation.py:210
  - tests/test_remote_installation.py:278
  - tests/test_remote_installation.py:301
  - tests/test_remote_installation.py:30
  - tests/test_remote_installation.py:756
  - tests/test_remote_installation.py:814
  - remote-install.sh:202
  - .harpia/tasks/current.md:100
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - decider_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-REMOTE-INSTALL-PIPE-TTY-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: cadbf1aac876ede25f6f96c2db25116e0fba0bec45115a6328cbb8ddaa2302a2

## Finding Low — QA-TTY-SIGNAL-001

- Level: Low
- Position: 0
- Summary: Interruption during the new controlling-terminal flow lacks regression evidence
- Cause: The signal regression uses only a detached, no-terminal execution; the new real controlling-PTY cases never interrupt the installer.
- Impact: The suite does not establish that interruption of the newly introduced piped interactive path forwards the signal and cleans up without leaving an active child or temporary checkout.
- Evidence: The PTY test answers y or n and waits for normal failure; the termination test uses owned_process, whose stdin is DEVNULL and start_new_session=True, and asserts the no-terminal diagnostic. The task explicitly records signal modes as not all verified.
- References:
  - tests/test_remote_installation.py:210
  - tests/test_remote_installation.py:278
  - tests/test_remote_installation.py:301
  - tests/test_remote_installation.py:30
  - tests/test_remote_installation.py:756
  - tests/test_remote_installation.py:814
  - remote-install.sh:202
  - .harpia/tasks/current.md:100
- Violated criterion: Acceptance criterion 3: cleanup and interruption behavior remain intact.
- Detail: The modified launch path now opens a controlling terminal and redirects it to a background installer; process-group and terminal interactions are a stated task risk. Existing SIGTERM coverage exercises only an artificial installer in a session without a controlling terminal, while the real controlling-PTY cases complete via an answer. Neither independently observes an interruption with piped script input and a controlling terminal, so the existing regression evidence cannot distinguish correct behavior from a signal or cleanup regression specific to the changed path. This is an evidence gap, not a confirmed product malfunction.
- Potential solution: Add a bounded synthetic-release test with piped bootstrap input and a foreground controlling PTY, interrupt while the child is active at the prompt, and assert non-success, child termination and temporary-directory cleanup without modifying a real home or using network.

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
