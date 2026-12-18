---
participant_id: reviewer-2
task_id: HARPIA-INSTALL-HARNESS-003-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: f6b5a2ba1a297d893a9a8e6bf0cfc299f76c1b6360a072925ef1668a267abcd4
findings:
- id: r2-corr-symlink-rollback-001
  level: High
  position: 0
  summary: Rollback can write through a pre-existing symlinked configuration parent
  cause: The per-harness guard rejects symlinked target parents, but register_installation snapshots all supported adapter targets before registration with only a final-target symlink check. When a selected target is under a symlinked parent, the outer no-success rollback calls _restore_targets on the snapshot and uses target.write_bytes() after following that parent. Thus the rejection is followed by a path-based rollback write to the symlink destination.
  impact: An installer run with an unsafe pre-existing harness configuration parent can mutate an external file outside the intended configuration tree during rollback, despite the accepted non-race safety requirement. This can overwrite attacker-controlled or unrelated user data and makes the reported failed registration inaccurate with respect to the untouched target.
  potential_solution: Make snapshot/restore share the same no-follow path validation and never retain snapshots for unsafe targets; preferably snapshot only the requested adapters after validating the complete target chain. Before every restore, revalidate the lexical chain and final descriptor, and skip/report unsafe restoration rather than following it. Preserve an explicit incomplete-recovery diagnostic when a safe restoration cannot be performed.
  references:
  - src/harpia/install/registration.py:41
  - src/harpia/install/registration.py:111
  - src/harpia/install/registration.py:168
  - src/harpia/install/registration.py:218
  - src/harpia/install/registration.py:251
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: r2-corr-operational-exception-002
  level: Medium
  position: 1
  summary: Non-OS operational adapter exceptions still abort later harness registration
  cause: register_harnesses sanitizes only OSError and subprocess.SubprocessError from adapter.register. ValueError, UnicodeError, and other defined operational parsing/write failures escape the per-adapter loop; the outer register_installation rollback then aborts the whole operation instead of recording a failed result and continuing.
  impact: A malformed or otherwise operationally unusable configuration in one compatible harness can prevent subsequent compatible harnesses from being attempted, violating partial-success behavior. It also exposes a raw exception through the continuation's broad RuntimeError presentation path rather than the required fixed/sanitized per-registration diagnostic.
  potential_solution: Define a narrow shared operational exception (or adapter method contract) for expected parse/configuration failures, catch only that category alongside OSError/SubprocessError, sanitize its message, restore the current adapter snapshot, append a failed RegistrationResult, and continue. Keep arbitrary Exception outside the handler. Add tests for a raising first adapter followed by observable later success and for incomplete recovery.
  references:
  - src/harpia/install/registration.py:61
  - src/harpia/install/registration.py:73
  - src/harpia/adapters/harness/opencode.py:266
  - src/harpia/adapters/harness/opencode.py:781
  - src/harpia/adapters/harness/codex.py:326
  - tests/test_harness_detection_install.py:40
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-INSTALL-HARNESS-003-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: f6b5a2ba1a297d893a9a8e6bf0cfc299f76c1b6360a072925ef1668a267abcd4

## Finding High — r2-corr-symlink-rollback-001

- Level: High
- Position: 0
- Summary: Rollback can write through a pre-existing symlinked configuration parent
- Cause: The per-harness guard rejects symlinked target parents, but register_installation snapshots all supported adapter targets before registration with only a final-target symlink check. When a selected target is under a symlinked parent, the outer no-success rollback calls _restore_targets on the snapshot and uses target.write_bytes() after following that parent. Thus the rejection is followed by a path-based rollback write to the symlink destination.
- Impact: An installer run with an unsafe pre-existing harness configuration parent can mutate an external file outside the intended configuration tree during rollback, despite the accepted non-race safety requirement. This can overwrite attacker-controlled or unrelated user data and makes the reported failed registration inaccurate with respect to the untouched target.
- Evidence: register_harnesses checks every target and parent with is_symlink() and returns a failed result before adapter.register. However, register_installation first invokes _snapshot_targets for every supported adapter; that helper only checks target.is_symlink() and reads target.read_bytes(), which follows a symlinked parent. When no registration succeeds, the outer exception path invokes _restore_targets, whose nonempty-snapshot branch calls target.parent.mkdir(...) and target.write_bytes(content) without rechecking parents or using no-follow descriptor-relative operations.
- References:
  - src/harpia/install/registration.py:41
  - src/harpia/install/registration.py:111
  - src/harpia/install/registration.py:168
  - src/harpia/install/registration.py:218
  - src/harpia/install/registration.py:251
- Violated criterion: A pre-existing symlinked configuration parent rejected before adapter mutation is not written by the per-harness rollback; the isolated regression must observe the target and report the outcome accurately.
- Detail: This is reachable without a concurrent swap: place a regular configuration file at an outside location, make a harness configuration parent a symlink to that location, and invoke the integrated registration path with no other compatible registration succeeding. The inner guard correctly classifies the target as unsafe, but the earlier global snapshot has captured bytes through the symlink. The outer rollback then restores those bytes through the same symlink. The problem also affects unselected adapters because _snapshot_targets traverses every supported adapter while register_harnesses only processes the requested tuple. Therefore merely rejecting the selected adapter is insufficient; rollback itself remains a write capability against unsafe paths. The current focused fake tests exercise register_harnesses in isolation and do not establish the integrated _snapshot_targets -> no-success -> _restore_targets path.
- Potential solution: Make snapshot/restore share the same no-follow path validation and never retain snapshots for unsafe targets; preferably snapshot only the requested adapters after validating the complete target chain. Before every restore, revalidate the lexical chain and final descriptor, and skip/report unsafe restoration rather than following it. Preserve an explicit incomplete-recovery diagnostic when a safe restoration cannot be performed.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 246.70546600100351
- Token usage: input: 1946; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.77; probabilities: evidence_missing=0.09, reachable=0.86, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.87; probabilities: defensive_only=0.02, overengineering=0.01, proportionate=0.92, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Medium — r2-corr-operational-exception-002

- Level: Medium
- Position: 1
- Summary: Non-OS operational adapter exceptions still abort later harness registration
- Cause: register_harnesses sanitizes only OSError and subprocess.SubprocessError from adapter.register. ValueError, UnicodeError, and other defined operational parsing/write failures escape the per-adapter loop; the outer register_installation rollback then aborts the whole operation instead of recording a failed result and continuing.
- Impact: A malformed or otherwise operationally unusable configuration in one compatible harness can prevent subsequent compatible harnesses from being attempted, violating partial-success behavior. It also exposes a raw exception through the continuation's broad RuntimeError presentation path rather than the required fixed/sanitized per-registration diagnostic.
- Evidence: The per-adapter exception clauses at registration.py:62-75 have no ValueError/UnicodeError or adapter operational-error category. The adapters contain operational parser failures that raise ValueError, including OpenCode duplicate-key and JSONC parsing paths and Codex ownership-table parsing. The only test for continuation after an exception uses a fake adapter returning a failed RegistrationResult, not an adapter raising a non-OS operational exception; no test proves later success after recovery from such an exception.
- References:
  - src/harpia/install/registration.py:61
  - src/harpia/install/registration.py:73
  - src/harpia/adapters/harness/opencode.py:266
  - src/harpia/adapters/harness/opencode.py:781
  - src/harpia/adapters/harness/codex.py:326
  - tests/test_harness_detection_install.py:40
- Violated criterion: A defined recoverable non-OS operational adapter failure is sanitized and does not prevent attempts for other compatible harnesses after successful recovery; unexpected programming errors remain explicit.
- Detail: The implementation currently has no typed distinction between an expected adapter operational exception and an unexpected programming exception. Consequently it cannot satisfy the criterion's required boundary by merely catching a broad exception: either expected ValueError-like failures abort, or a broad catch would risk swallowing bugs. The adapter-specific code demonstrates that ValueError is already used for malformed user configuration/ownership state, while register_harnesses treats all non-OSError exceptions as unexpected. The integrated path therefore fails the intended case before the later adapter is called, even if restoration of the first adapter's snapshot would be possible. The task's explicit requirement to test incomplete recovery separately is not met by the shown test: it covers returned statuses, not raised non-OS operational failures or recovery failure reporting.
- Potential solution: Define a narrow shared operational exception (or adapter method contract) for expected parse/configuration failures, catch only that category alongside OSError/SubprocessError, sanitize its message, restore the current adapter snapshot, append a failed RegistrationResult, and continue. Keep arbitrary Exception outside the handler. Add tests for a raising first adapter followed by observable later success and for incomplete recovery.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 175.06768600287614
- Token usage: input: 1945; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.7; probabilities: evidence_missing=0.11, reachable=0.81, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0
