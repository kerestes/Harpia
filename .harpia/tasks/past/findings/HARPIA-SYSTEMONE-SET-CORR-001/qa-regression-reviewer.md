---
participant_id: qa-regression-reviewer
task_id: HARPIA-SYSTEMONE-SET-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 78454aa85f77555d7865de07061e42acd3f070ade642fa61d177b9a19ea43cd4
findings:
- id: QA-CORR-001
  level: High
  position: 0
  summary: Interrupting credential publication can leave changed configuration while reporting cancellation
  cause: The compensation handler catches Exception but not KeyboardInterrupt after the configuration has already been saved.
  impact: A Ctrl-C during credential publication can leave the global configuration pointing to Jev with an old or missing credential, while the CLI incorrectly says no configuration was saved.
  potential_solution: Handle interactive interruption during the commit/compensation window with appropriate best-effort rollback and a truthful incomplete-recovery diagnostic when restoration fails; add deterministic synthetic tests interrupting before and after credential publication and checking both stores and CLI output.
  references:
  - src/harpia/engine/use_cases/set_system_one.py:727
  - src/harpia/engine/use_cases/set_system_one.py:738
  - src/harpia/engine/use_cases/set_system_one.py:1107
  - src/harpia/secret_store.py:51
  - tests/test_system_one_set.py:592
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-SYSTEMONE-SET-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 78454aa85f77555d7865de07061e42acd3f070ade642fa61d177b9a19ea43cd4

## Finding High — QA-CORR-001

- Level: High
- Position: 0
- Summary: Interrupting credential publication can leave changed configuration while reporting cancellation
- Cause: The compensation handler catches Exception but not KeyboardInterrupt after the configuration has already been saved.
- Impact: A Ctrl-C during credential publication can leave the global configuration pointing to Jev with an old or missing credential, while the CLI incorrectly says no configuration was saved.
- Evidence: The config is saved at set_system_one.py:727-730 before commit.commit() at 738-740; the recovery handler at 741 catches only Exception. KeyboardInterrupt instead reaches the cancellation handler at 1107-1108. SecretCommit sets its published flag before writing at secret_store.py:51-55. The recovery tests inject RuntimeError only at test_system_one_set.py:185-189, 592-636.
- References:
  - src/harpia/engine/use_cases/set_system_one.py:727
  - src/harpia/engine/use_cases/set_system_one.py:738
  - src/harpia/engine/use_cases/set_system_one.py:1107
  - src/harpia/secret_store.py:51
  - tests/test_system_one_set.py:592
- Violated criterion: No unintended credential, config, or external effects on failed operations; explicitly reported incomplete rollback and recovery.
- Detail: For a provider switch requiring new credentials, the configuration is replaced before the deferred secret commit. A KeyboardInterrupt in commit.commit(), including while the real store writes or replaces the credential, bypasses the Exception-only compensation block. The outer handler converts it to the fixed cancellation message asserting no configuration was saved; depending on interruption timing, the credential may remain old, missing, or newly published. Neither config nor secret rollback is attempted and the user is not warned of incomplete recovery. Existing injected commit and rollback tests use RuntimeError and cannot exercise this interruption path. This is a caught interactive interruption, not a claim of durable recovery from process kill or power loss.
- Potential solution: Handle interactive interruption during the commit/compensation window with appropriate best-effort rollback and a truthful incomplete-recovery diagnostic when restoration fails; add deterministic synthetic tests interrupting before and after credential publication and checking both stores and CLI output.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 215.20239900564775
- Token usage: input: 1806; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.86; probabilities: aligned=0.92, inconsistent=0.01, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.74; probabilities: evidence_missing=0.12, reachable=0.86, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0
