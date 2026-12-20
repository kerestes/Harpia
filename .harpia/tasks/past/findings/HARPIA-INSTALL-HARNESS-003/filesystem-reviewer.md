---
participant_id: filesystem-reviewer
task_id: HARPIA-INSTALL-HARNESS-003
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 2c874eb523589198391048b1c5a4d8449eb1052b28d573be1880fd4c44437a57
findings:
- id: FS-INSTALL-003-001
  level: High
  position: 0
  summary: Failed registration rollback overwrites changes that the adapter deliberately preserved
  cause: The new per-harness rollback unconditionally writes the initial snapshot on every non-owned or unsuccessful result, including a detected concurrent modification before the adapter has written anything.
  impact: A user's concurrent harness configuration update can be silently erased even when the adapter explicitly reported that it preserved the changed file.
  potential_solution: Track actual changes or validated post-write state per adapter and restore only mutations owned by the current attempt; treat changed or unprovable targets as conflicts with explicit recovery reporting rather than replacing them.
  references:
  - src/harpia/install/registration.py:38
  - src/harpia/install/registration.py:73
  - src/harpia/install/registration.py:248
  - src/harpia/adapters/harness/codex.py:150
  - tests/test_harness_detection_install.py:274
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: FS-INSTALL-003-002
  level: Medium
  position: 1
  summary: Rollback writes through a symlinked harness configuration parent rejected by the adapter
  cause: The new per-harness snapshot checks only the final path for symlinks, then restores existing bytes with path.write_bytes even when the adapter rejected a symlinked ancestor.
  impact: An installation can truncate and rewrite a file outside the intended harness directory even though registration returned an unsafe-path outcome; a write failure can leave that unrelated file damaged.
  potential_solution: Apply the same lexical parent and regular-file safety checks before snapshot and restoration, and avoid any restoration when the adapter made no owned mutation; use appropriately bounded no-follow and recoverable replacement mechanisms.
  references:
  - src/harpia/install/registration.py:39
  - src/harpia/install/registration.py:73
  - src/harpia/install/registration.py:248
  - src/harpia/adapters/harness/base.py:58
  - src/harpia/adapters/harness/codex.py:93
  - tests/test_harness_detection_install.py:407
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-INSTALL-HARNESS-003
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 2c874eb523589198391048b1c5a4d8449eb1052b28d573be1880fd4c44437a57

## Finding High — FS-INSTALL-003-001

- Level: High
- Position: 0
- Summary: Failed registration rollback overwrites changes that the adapter deliberately preserved
- Cause: The new per-harness rollback unconditionally writes the initial snapshot on every non-owned or unsuccessful result, including a detected concurrent modification before the adapter has written anything.
- Impact: A user's concurrent harness configuration update can be silently erased even when the adapter explicitly reported that it preserved the changed file.
- Evidence: Codex register rereads the file and returns status preserved on changed content without writing (codex.py:150-158); register_harnesses then calls _restore_targets for that result (registration.py:73-75), which truncates and writes the earlier bytes (registration.py:248-250). The new test at test_harness_detection_install.py:274-296 covers an adapter that actually wrote partial data, not a preserved concurrent change.
- References:
  - src/harpia/install/registration.py:38
  - src/harpia/install/registration.py:73
  - src/harpia/install/registration.py:248
  - src/harpia/adapters/harness/codex.py:150
  - tests/test_harness_detection_install.py:274
- Violated criterion: Retain safe rollback and preserve unowned or changed configuration; do not silently clobber files.
- Detail: If Codex config is changed between its first and second reads, its existing guard intentionally returns preserved. The new coordinator treats this no-write result exactly like a partial write and overwrites the newer config with its own earlier snapshot. This is a deterministic response to the adapter's detected conflict, not merely the already documented narrow compare-and-swap race. The same unconditional restore can overwrite updates after other preserved or failed outcomes; partial success may then be reported for a different harness.
- Potential solution: Track actual changes or validated post-write state per adapter and restore only mutations owned by the current attempt; treat changed or unprovable targets as conflicts with explicit recovery reporting rather than replacing them.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 172.2597730004054
- Token usage: input: 1619; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.86; probabilities: conflict=0.06, outside=0.02, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.89; margin=0.82; probabilities: evidence_missing=0.07, reachable=0.89, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.7; probabilities: defensive_only=0.07, overengineering=0.01, proportionate=0.81, scope_expansion=0.11, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.83; margin=0.75; probabilities: aligned=0.83, mismatch=0.08, missing=0.08, unclear=0.01

## Finding Medium — FS-INSTALL-003-002

- Level: Medium
- Position: 1
- Summary: Rollback writes through a symlinked harness configuration parent rejected by the adapter
- Cause: The new per-harness snapshot checks only the final path for symlinks, then restores existing bytes with path.write_bytes even when the adapter rejected a symlinked ancestor.
- Impact: An installation can truncate and rewrite a file outside the intended harness directory even though registration returned an unsafe-path outcome; a write failure can leave that unrelated file damaged.
- Evidence: register_harnesses checks target.is_symlink() only and reads through its parents (registration.py:39-43). Codex _target_safe rejects symlinks in any path component (base.py:58-71) and returns preserved/failed before mutation (codex.py:93-104). Nevertheless the caller invokes _restore_targets on that result, whose write_bytes follows the symlinked ancestor and opens the destination for truncating write (registration.py:73-75, 248-250). Existing unsafe-target test uses a final directory, not an ancestor symlink (test_harness_detection_install.py:407-443).
- References:
  - src/harpia/install/registration.py:39
  - src/harpia/install/registration.py:73
  - src/harpia/install/registration.py:248
  - src/harpia/adapters/harness/base.py:58
  - src/harpia/adapters/harness/codex.py:93
  - tests/test_harness_detection_install.py:407
- Violated criterion: Safe rollback must reject symlink components and avoid modifying targets outside the intended harness directory.
- Detail: For example, with ~/.codex a symlink to another directory containing config.toml, the snapshot follows that parent, the Codex adapter refuses the path, and the coordinator still rewrites the linked-to config. This requires no parent swap or concurrent attacker: the rejected pre-existing symlink suffices. Although bytes may be identical on success, the operation truncates and rewrites an explicitly unsafe external file, with partial corruption possible if the restoration write fails.
- Potential solution: Apply the same lexical parent and regular-file safety checks before snapshot and restoration, and avoid any restoration when the adapter made no owned mutation; use appropriately bounded no-follow and recoverable replacement mechanisms.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 188.84186200011754
- Token usage: input: 1694; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.89; probabilities: conflict=0.01, outside=0.05, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.93; margin=0.89; probabilities: evidence_missing=0.04, reachable=0.93, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.75; margin=0.58; probabilities: defensive_only=0.17, overengineering=0.01, proportionate=0.75, scope_expansion=0.07, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.85; margin=0.78; probabilities: aligned=0.85, mismatch=0.07, missing=0.07, unclear=0.01
