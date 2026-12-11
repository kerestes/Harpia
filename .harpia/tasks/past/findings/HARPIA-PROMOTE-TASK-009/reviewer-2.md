---
participant_id: reviewer-2
task_id: HARPIA-PROMOTE-TASK-009
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_dc037e2ed67d43fbb84b26efea080402
submission_sha256: 8260c430bf03908e2a419c0bdfb38c48cedd4cc16a419feb7c8db78bae2ae980
findings:
- id: HARPIA-PROMOTE-REVIEW2-001
  level: Medium
  position: 0
  summary: Partial-move retry loses already archived participants in its receipt echo
  cause: When a findings source directory remains after a removal failure, archive_current_task inventories only the files still present in the source and computes participants from that reduced list; it does not union those names with already copied destination files.
  impact: A resumable retry can complete the archive but return a participant echo that omits reports already moved during the failed attempt. This makes the receipt's present-only informational evidence inaccurate and can mislead the architect about which participant reports are actually archived.
  potential_solution: During retries with an existing destination bundle, derive the echo from the complete verified destination bundle after copy (or union verified destination and source names), and add an assertion to the partial-removal retry test.
  references:
  - src/harpia/tasks/promotion.py:534-535
  - src/harpia/tasks/promotion.py:577-580
  - src/harpia/tasks/promotion.py:600-617
  - tests/test_task_archive.py:375-415
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: HARPIA-PROMOTE-REVIEW2-002
  level: Medium
  position: 1
  summary: Post-success task_id lookup does not strictly validate the archived findings bundle
  cause: _lookup_receipt verifies the archived task header and bundle directory type but _bundle_participants silently skips symlinked, non-regular, and nested entries instead of rejecting an unsafe archived destination.
  impact: A recovery call after current.md is absent can return outcome=identical and a promoted receipt for an archive whose findings destination has been tampered with or contains unsafe entries. This violates the fail-closed unsafe-target boundary and can conceal missing or redirected review evidence during receipt recovery.
  potential_solution: 'Use a strict destination-bundle inventory during lookup: reject symlinked/non-regular/nested entries (and unsafe chain components), or otherwise validate the exact archive shape before returning an identical receipt. Add a recovery test with a symlink/non-regular bundle entry.'
  references:
  - src/harpia/tasks/promotion.py:449-458
  - src/harpia/tasks/promotion.py:305-318
  - src/harpia/tasks/promotion.py:441-468
  - .harpia/tasks/current.md:108-110
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-PROMOTE-TASK-009
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_dc037e2ed67d43fbb84b26efea080402
- Submission SHA-256: 8260c430bf03908e2a419c0bdfb38c48cedd4cc16a419feb7c8db78bae2ae980

## Finding HARPIA-PROMOTE-REVIEW2-001

- Level: Medium
- Position: 0
- Summary: Partial-move retry loses already archived participants in its receipt echo
- Cause: When a findings source directory remains after a removal failure, archive_current_task inventories only the files still present in the source and computes participants from that reduced list; it does not union those names with already copied destination files.
- Impact: A resumable retry can complete the archive but return a participant echo that omits reports already moved during the failed attempt. This makes the receipt's present-only informational evidence inaccurate and can mislead the architect about which participant reports are actually archived.
- Evidence: The first pass copies each source file and removes source files sequentially. On a failure, a later call sees source_present and sets participants from source_files (the remaining source entries only), even though destination files from the earlier pass remain. The test simulates this failure but asserts only file completion, not the final participants.
- References:
  - src/harpia/tasks/promotion.py:534-535
  - src/harpia/tasks/promotion.py:577-580
  - src/harpia/tasks/promotion.py:600-617
  - tests/test_task_archive.py:375-415
- Violated criterion: Partial-move failure reports surviving paths and resumable state, and a retry with the source present completes or verifies idempotently; the receipt echo must list participants actually present.
- Detail: For example, with qa-engineer.md and reviewer.md in the source, if qa-engineer.md is removed successfully and reviewer.md removal raises, the destination contains qa-engineer.md while the source still contains reviewer.md. The retry inventories only reviewer.md and returns participants=("reviewer",), although both reports are present in past/findings/TASK-1. The source removal retry does converge, but the resulting receipt is not a faithful informational echo of the archived bundle. The existing focused test creates exactly this partial state yet never checks result.participants.
- Potential solution: During retries with an existing destination bundle, derive the echo from the complete verified destination bundle after copy (or union verified destination and source names), and add an assertion to the partial-removal retry test.
- System One status: no_suspicion_detected
- System One disposition: consistent
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: none
- Model: jev-1.14.0
- Latency ms: 830.8445719958399
- Token usage: {"input": 1921, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.91, "margin": 0.86, "probabilities": {"aligned": 0.91, "inconsistent": 0.03, "insufficient": 0.05, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.98, "margin": 0.97, "probabilities": {"conflict": 0.01, "outside": 0.01, "unclear": 0.0, "within": 0.98}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.85, "margin": 0.78, "probabilities": {"evidence_missing": 0.07, "reachable": 0.85, "unclear": 0.03, "unreachable": 0.05}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.97, "margin": 0.95, "probabilities": {"defensive_only": 0.01, "overengineering": 0.0, "proportionate": 0.97, "scope_expansion": 0.02, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.99, "margin": 0.98, "probabilities": {"aligned": 0.99, "mismatch": 0.01, "missing": 0.0, "unclear": 0.0}}

## Finding HARPIA-PROMOTE-REVIEW2-002

- Level: Medium
- Position: 1
- Summary: Post-success task_id lookup does not strictly validate the archived findings bundle
- Cause: _lookup_receipt verifies the archived task header and bundle directory type but _bundle_participants silently skips symlinked, non-regular, and nested entries instead of rejecting an unsafe archived destination.
- Impact: A recovery call after current.md is absent can return outcome=identical and a promoted receipt for an archive whose findings destination has been tampered with or contains unsafe entries. This violates the fail-closed unsafe-target boundary and can conceal missing or redirected review evidence during receipt recovery.
- Evidence: _lookup_receipt accepts any directory at past/findings/<task_id>, then calls _bundle_participants; that helper appends only regular non-symlink entries and ignores all other entries. No complete destination inventory or chain/entry safety validation is performed on lookup.
- References:
  - src/harpia/tasks/promotion.py:449-458
  - src/harpia/tasks/promotion.py:305-318
  - src/harpia/tasks/promotion.py:441-468
  - .harpia/tasks/current.md:108-110
- Violated criterion: Validation before any write must refuse unsafe targets (symlinked chain/target, non-regular files), and post-success task_id lookup must locate the archived header and verify it strictly.
- Detail: After a successful promotion, adding a symlink or subdirectory beneath past/findings/TASK-1 does not change the bundle directory's kind. A lookup with task_id then reads the task header and returns identical, while _bundle_participants omits the unsafe entry. The normal source inventory is stricter, but recovery uses a different, permissive path. This is especially relevant because the architect playbook directs recovery through the lookup and treats its receipt as proof.
- Potential solution: Use a strict destination-bundle inventory during lookup: reject symlinked/non-regular/nested entries (and unsafe chain components), or otherwise validate the exact archive shape before returning an identical receipt. Add a recovery test with a symlink/non-regular bundle entry.
- System One status: no_suspicion_detected
- System One disposition: consistent
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: none
- Model: jev-1.14.0
- Latency ms: 356.51495599449845
- Token usage: {"input": 1893, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.89, "margin": 0.81, "probabilities": {"aligned": 0.89, "inconsistent": 0.02, "insufficient": 0.08, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.96, "margin": 0.93, "probabilities": {"conflict": 0.01, "outside": 0.03, "unclear": 0.0, "within": 0.96}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.77, "margin": 0.64, "probabilities": {"evidence_missing": 0.13, "reachable": 0.77, "unclear": 0.05, "unreachable": 0.05}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.81, "margin": 0.7, "probabilities": {"defensive_only": 0.08, "overengineering": 0.0, "proportionate": 0.81, "scope_expansion": 0.11, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.81, "margin": 0.67, "probabilities": {"aligned": 0.81, "mismatch": 0.14, "missing": 0.04, "unclear": 0.01}}
