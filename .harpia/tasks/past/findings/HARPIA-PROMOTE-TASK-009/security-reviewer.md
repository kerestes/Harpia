---
participant_id: security-reviewer
task_id: HARPIA-PROMOTE-TASK-009
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_dc037e2ed67d43fbb84b26efea080402
submission_sha256: b8f81fadd21bb0b0479f786ff9ae44ca2d11d8c8a94bf7c848b9b4581540473f
findings:
- id: HARPIA-PROMOTE-TASK-009-SEC-001
  level: Low
  position: 0
  summary: Promotion unlinks sources without re-checking they still match the archived snapshot
  cause: The current task and bundle are read into memory once, destinations are verified against that snapshot, and source removal only lstat-checks regular/non-symlink type before unlinking, with no content, hash, size, or inode comparison to the snapshot.
  impact: A same-user concurrent edit that replaces a source with a regular file after the snapshot but before removal is silently deleted while promotion returns success; the archive retains only the older snapshot and the in-window edit is lost.
  potential_solution: Immediately before each source unlink, re-read the source and compare it (hash or bytes) with the snapshot that was archived and verified; on mismatch, abort as a resumable partial failure reporting surviving paths and leave the changed source intact for operator decision. A residual micro-race between re-check and unlink would remain, but the long inventory-to-removal window would be closed. If the operator instead accepts a strict single-writer assumption for promotion, record that assumption explicitly in the task/module contract.
  references:
  - src/harpia/tasks/promotion.py:504
  - src/harpia/tasks/promotion.py:534
  - src/harpia/tasks/promotion.py:372-379
  - src/harpia/tasks/promotion.py:614-618
  - .harpia/tasks/current.md:189-193
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-PROMOTE-TASK-009
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_dc037e2ed67d43fbb84b26efea080402
- Submission SHA-256: b8f81fadd21bb0b0479f786ff9ae44ca2d11d8c8a94bf7c848b9b4581540473f

## Finding HARPIA-PROMOTE-TASK-009-SEC-001

- Level: Low
- Position: 0
- Summary: Promotion unlinks sources without re-checking they still match the archived snapshot
- Cause: The current task and bundle are read into memory once, destinations are verified against that snapshot, and source removal only lstat-checks regular/non-symlink type before unlinking, with no content, hash, size, or inode comparison to the snapshot.
- Impact: A same-user concurrent edit that replaces a source with a regular file after the snapshot but before removal is silently deleted while promotion returns success; the archive retains only the older snapshot and the in-window edit is lost.
- Evidence: promotion.py reads current at line 504 and inventories the bundle at line 534, verifies destinations against those snapshot bytes, then removes bundle files and current at lines 614-618 via _remove_regular_file (lines 372-379), which checks only lstat type. Supplemental isolated /tmp probe: after the first destination write, the current body and a bundle report were edited; promote_task returned outcome created, the archived task lacked the post-snapshot edit, the destination report held the pre-edit bytes, and both sources were deleted.
- References:
  - src/harpia/tasks/promotion.py:504
  - src/harpia/tasks/promotion.py:534
  - src/harpia/tasks/promotion.py:372-379
  - src/harpia/tasks/promotion.py:614-618
  - .harpia/tasks/current.md:189-193
- Violated criterion: Acceptance criterion that sources are removed only after verified copies exist and that partial-move retries converge without deleting evidence (.harpia/tasks/current.md:189-193): the verified copy is of the earlier snapshot, not necessarily of the source at unlink time.
- Detail: archive_current_task materializes the signed current task (raw/body, promotion.py:504-505) and the findings bundle (source_files snapshot, promotion.py:534) before any destination write. It then writes and verifies the archived task and each bundle destination against those in-memory snapshot bytes (promotion.py:595-613). Only after that long copy window does it unlink each source bundle file, rmdir the bundle, and unlink current.md (promotion.py:614-618). _remove_regular_file (promotion.py:372-379) re-checks only that the path is currently a non-symlink regular file; a concurrent same-user writer that edited or replaced the file with another regular file in the window passes that check, so unlink deletes the newer content and the tool still returns a successful created/identical receipt. Replacement by a symlink or non-regular file does fail closed in _remove_regular_file, and the pre-edit snapshot is preserved in past/, so the loss is limited to edits made during the window. Severity is Low: the intended workflow is sequential and single-writer local, the actor must be a concurrent same-user writer during the copy, and no confinement, confidentiality, or overwrite boundary is crossed; the original snapshot content is not lost, only post-snapshot in-window modifications.
- Potential solution: Immediately before each source unlink, re-read the source and compare it (hash or bytes) with the snapshot that was archived and verified; on mismatch, abort as a resumable partial failure reporting surviving paths and leave the changed source intact for operator decision. A residual micro-race between re-check and unlink would remain, but the long inventory-to-removal window would be closed. If the operator instead accepts a strict single-writer assumption for promotion, record that assumption explicitly in the task/module contract.
- System One status: no_suspicion_detected
- System One disposition: consistent
- System One triage: none
- System One alerts:
  - none
- System One diagnostics: none
- Model: jev-1.14.0
- Latency ms: 457.3413210018771
- Token usage: {"input": 2409, "output": 269}
- Timings: none
- Dimensions:
  - evidence_relation: {"choice": "aligned", "dominant_probability": 0.89, "margin": 0.82, "probabilities": {"aligned": 0.89, "inconsistent": 0.03, "insufficient": 0.07, "unclear": 0.01}}
  - scope_relation: {"choice": "within", "dominant_probability": 0.95, "margin": 0.92, "probabilities": {"conflict": 0.02, "outside": 0.03, "unclear": 0.0, "within": 0.95}}
  - reachability: {"choice": "reachable", "dominant_probability": 0.84, "margin": 0.77, "probabilities": {"evidence_missing": 0.07, "reachable": 0.84, "unclear": 0.03, "unreachable": 0.06}}
  - solution_proportionality: {"choice": "proportionate", "dominant_probability": 0.89, "margin": 0.81, "probabilities": {"defensive_only": 0.08, "overengineering": 0.01, "proportionate": 0.89, "scope_expansion": 0.02, "unclear": 0.0}}
  - criterion_relation: {"choice": "aligned", "dominant_probability": 0.87, "margin": 0.75, "probabilities": {"aligned": 0.87, "mismatch": 0.12, "missing": 0.01, "unclear": 0.0}}
