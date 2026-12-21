---
participant_id: filesystem-reviewer
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: c85dfae73926cd7717636564d3231827c7508e2411167c035d00863ce69979fa
findings:
- id: FS-PRE012-IDENTITY-NOFOLLOW-001
  level: Medium
  position: 0
  summary: Automatic worktree preparation follows an existing destination identity symlink before the bounded writer rejects it.
  cause: Automatic inheritance permits any existing destination .harpia/project.yml, then reads it with Path.read_bytes() to build expected_bytes. That read follows a final symlink and any symlinked .harpia parent, while the no-follow regular-file checks occur only later inside the writer.
  impact: A Git-materialized symlink can redirect the preparation process outside the destination root and expose bytes to the process; a link to a FIFO or device can block the worktree operation. The later writer rejection does not prevent this pre-write read, so the declared symlink/special-file safety boundary is bypassed and a malicious repository can cause denial of service.
  potential_solution: 'Move expected-byte acquisition into a shared descriptor-relative no-follow helper: validate every lexical parent, open the final component with O_NOFOLLOW|O_NONBLOCK, fstat that it is a regular file, read from the descriptor, and compare the descriptor identity before use. Reject symlinked parents, final symlinks, FIFOs, devices, and disappearing targets before any content read; do not rely on the later writer validation alone.'
  references:
  - src/harpia/engine/use_cases/create_worktree.py:512-520
  - src/harpia/engine/use_cases/create_worktree.py:581-599
  - src/harpia/scaffolding/writer.py:249-259
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: FS-PRE012-HARNESS-READ-TOCTOU-002
  level: Low
  position: 1
  summary: Native harness inheritance checks source files by path and then reopens them without no-follow protection.
  cause: _copy_native_harness() checks path.is_symlink() and lstat().st_mode, but subsequently calls path.read_bytes() by pathname. There is no descriptor-relative O_NOFOLLOW read or identity revalidation spanning the check and the read.
  impact: A concurrent replacement of a checked regular harness file with a symlink can make automatic inheritance read bytes from outside the source harness and write those bytes into the destination through the bounded writer. This is a residual path-containment and source-provenance race, especially for shared or concurrently modified repositories.
  potential_solution: Open each source file once with O_RDONLY|O_NOFOLLOW|O_NONBLOCK relative to a validated source-root descriptor, fstat the opened descriptor as regular, optionally verify the inode against the enumerated entry, and copy bytes from that descriptor. Revalidate or reject changed directory/file identities and report the source path without exposing contents.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:456-494
  - src/harpia/scaffolding/writer.py:229-247
  - src/harpia/engine/use_cases/create_worktree.py:492-493
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: c85dfae73926cd7717636564d3231827c7508e2411167c035d00863ce69979fa

## Finding Medium — FS-PRE012-IDENTITY-NOFOLLOW-001

- Level: Medium
- Position: 0
- Summary: Automatic worktree preparation follows an existing destination identity symlink before the bounded writer rejects it.
- Cause: Automatic inheritance permits any existing destination .harpia/project.yml, then reads it with Path.read_bytes() to build expected_bytes. That read follows a final symlink and any symlinked .harpia parent, while the no-follow regular-file checks occur only later inside the writer.
- Impact: A Git-materialized symlink can redirect the preparation process outside the destination root and expose bytes to the process; a link to a FIFO or device can block the worktree operation. The later writer rejection does not prevent this pre-write read, so the declared symlink/special-file safety boundary is bypassed and a malicious repository can cause denial of service.
- Evidence: The isolated supplemental check created a valid synthetic Harpia source whose tracked .harpia/project.yml was a symlink to an external valid config. Automatic create_worktree invoked Path.read_bytes() on the destination symlink once, then failed only with the writer's later 'Replacement target is not a regular file' error. No repository files were changed by this check.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:512-520
  - src/harpia/engine/use_cases/create_worktree.py:581-599
  - src/harpia/scaffolding/writer.py:249-259
- Violated criterion: OBJ-003 and Included work: identity must be written through the bounded write boundary with symlink/special-file safety.
- Detail: The automatic_inheritance exception is necessary for the approved destination-presence semantics, but it also changes the existing project.yml conflict path from an immediate rejection to a replacement path. Before write_project_files() performs its lexical-parent and lstat checks, _prepare_destination calls conflicting.read_bytes(). Because this is a path-based read, an existing final symlink or a symlinked .harpia component is followed. The writer eventually rejects the replacement target, but only after the unsafe read (and it cannot protect against blocking special files during the earlier read). The same issue is reachable when Git materializes a symlinked project marker in a newly created destination.
- Potential solution: Move expected-byte acquisition into a shared descriptor-relative no-follow helper: validate every lexical parent, open the final component with O_NOFOLLOW|O_NONBLOCK, fstat that it is a regular file, read from the descriptor, and compare the descriptor identity before use. Reject symlinked parents, final symlinks, FIFOs, devices, and disappearing targets before any content read; do not rely on the later writer validation alone.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 290.6320299953222
- Token usage: input: 1903; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.04, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.9; margin=0.82; probabilities: conflict=0.02, outside=0.08, unclear=0.0, within=0.9
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.87; probabilities: evidence_missing=0.05, reachable=0.92, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.67; margin=0.49; probabilities: defensive_only=0.18, overengineering=0.02, proportionate=0.67, scope_expansion=0.12, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.57; margin=0.34; probabilities: aligned=0.57, mismatch=0.23, missing=0.17, unclear=0.03

## Finding Low — FS-PRE012-HARNESS-READ-TOCTOU-002

- Level: Low
- Position: 1
- Summary: Native harness inheritance checks source files by path and then reopens them without no-follow protection.
- Cause: _copy_native_harness() checks path.is_symlink() and lstat().st_mode, but subsequently calls path.read_bytes() by pathname. There is no descriptor-relative O_NOFOLLOW read or identity revalidation spanning the check and the read.
- Impact: A concurrent replacement of a checked regular harness file with a symlink can make automatic inheritance read bytes from outside the source harness and write those bytes into the destination through the bounded writer. This is a residual path-containment and source-provenance race, especially for shared or concurrently modified repositories.
- Evidence: The final diff shows a check-then-use sequence: symlink check at line 473, regular-file lstat at lines 481-483, and path-based read at line 484. The supplemental isolated check confirmed the non-racy cases: arbitrary binary bytes are retained as ProjectBinaryFile content and a present symlink is rejected; it does not establish safety against a concurrent swap.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:456-494
  - src/harpia/scaffolding/writer.py:229-247
  - src/harpia/engine/use_cases/create_worktree.py:492-493
- Violated criterion: Included work: binary harness copying must remain within the parent harness root, with symlink components detected before following and race windows mitigated proportionally.
- Detail: The static checks correctly reject a symlink observed at enumeration time and reject non-regular files observed at lstat time. They do not bind the subsequent read to the checked inode. If another writer swaps the file after lstat and before read_bytes, pathlib follows the replacement symlink. The destination writer's containment checks protect only the destination path; they cannot undo an out-of-root source read or distinguish its bytes from legitimate harness content.
- Potential solution: Open each source file once with O_RDONLY|O_NOFOLLOW|O_NONBLOCK relative to a validated source-root descriptor, fstat the opened descriptor as regular, optionally verify the inode against the enumerated entry, and copy bytes from that descriptor. Revalidate or reject changed directory/file identities and report the source path without exposing contents.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 287.2463269959553
- Token usage: input: 1791; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.88; probabilities: conflict=0.0, outside=0.06, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.69; probabilities: evidence_missing=0.12, reachable=0.81, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.82; margin=0.74; probabilities: defensive_only=0.07, overengineering=0.03, proportionate=0.82, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.7; margin=0.53; probabilities: aligned=0.7, mismatch=0.17, missing=0.11, unclear=0.02
