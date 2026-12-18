---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-HARNESS-003
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 690e1d8947a5e180c785f81a4a0eed986f0b173fc0c17ea2ad15bff9da74d707
findings:
- id: HARPIA-INSTALL-HARNESS-003-SEC-001
  level: Medium
  position: 0
  summary: Per-harness failure rollback can overwrite unrelated concurrent changes or follow a substituted symlink
  cause: The new partial-failure path unconditionally restores a byte snapshot without checking whether the adapter actually wrote the target or whether its identity and contents still match what it wrote.
  impact: A conflicting or failed registration can discard another process's legitimate harness configuration update; if the target is replaced by a symlink during the registration window, rollback can overwrite the symlink destination with the captured configuration bytes.
  potential_solution: Only roll back writes actually made by the operation, use identity and expected-content checks with no-follow safe filesystem operations, preserve concurrent changes and explicitly report incomplete recovery rather than overwriting them.
  references:
  - src/harpia/install/registration.py:38
  - src/harpia/install/registration.py:57
  - src/harpia/install/registration.py:73
  - src/harpia/install/registration.py:248
  - tests/test_harness_detection_install.py:274
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-HARNESS-003
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 690e1d8947a5e180c785f81a4a0eed986f0b173fc0c17ea2ad15bff9da74d707

## Finding Medium — HARPIA-INSTALL-HARNESS-003-SEC-001

- Level: Medium
- Position: 0
- Summary: Per-harness failure rollback can overwrite unrelated concurrent changes or follow a substituted symlink
- Cause: The new partial-failure path unconditionally restores a byte snapshot without checking whether the adapter actually wrote the target or whether its identity and contents still match what it wrote.
- Impact: A conflicting or failed registration can discard another process's legitimate harness configuration update; if the target is replaced by a symlink during the registration window, rollback can overwrite the symlink destination with the captured configuration bytes.
- Evidence: register_harnesses snapshots targets at lines 38–43 and invokes _restore_targets for every unsuccessful or unowned result at lines 73–75, including a failure that performed no write. _restore_targets uses target.write_bytes(content) at lines 248–250 without rechecking the target for symlinks or concurrent edits. The symlink check at line 41 occurs before adapter.register and does not protect the subsequent restoration.
- References:
  - src/harpia/install/registration.py:38
  - src/harpia/install/registration.py:57
  - src/harpia/install/registration.py:73
  - src/harpia/install/registration.py:248
  - tests/test_harness_detection_install.py:274
- Violated criterion: Focused tests use fakes to cover detection, compatibility, partial success, failure and relevant side effects; safe rollback and incomplete recovery are reported.
- Detail: A harness adapter can return a failure or unowned conflict without modifying its existing configuration, yet the new coordinator rewrites the earlier snapshot anyway. A separate local process modifying or replacing that config between the snapshot and restoration has its changes overwritten; a replacement final-component symlink is followed by Path.write_bytes before subsequent verification detects a mismatch. This is a local concurrent-filesystem scenario, not a claim of remote access or privilege escalation. The test for rollback at tests/test_harness_detection_install.py:274 only simulates the adapter itself writing a regular file and does not exercise concurrent edits or target replacement.
- Potential solution: Only roll back writes actually made by the operation, use identity and expected-content checks with no-follow safe filesystem operations, preserve concurrent changes and explicitly report incomplete recovery rather than overwriting them.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 195.4608140003984
- Token usage: input: 1711; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.89; margin=0.83; probabilities: evidence_missing=0.06, reachable=0.89, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.87; margin=0.81; probabilities: defensive_only=0.06, overengineering=0.01, proportionate=0.87, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, mismatch=0.05, missing=0.04, unclear=0.0
