---
participant_id: reviewer-2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 65d5e265e605aa9c2ff99d95115095226a960ca94ada5d89b91bbd2e7b6e872d
findings:
- id: R2-006-GLOBAL-PARENT-RACE-001
  level: Medium
  position: 0
  summary: Atomic global save is redirectable if its parent is swapped after validation
  cause: save_global_config checks parent directories with lstat, then later passes the path string to tempfile.mkstemp and os.replace without holding a descriptor or using descriptor-relative no-follow operations.
  impact: A concurrent local filesystem actor can replace the checked configuration directory with a symlink after the checks. The temporary replacement and final os.replace can then target a different directory, violating the promised unsafe-filesystem failure safety and potentially overwriting an attacker-selected path.
  potential_solution: Open and retain the parent directory with O_DIRECTORY|O_NOFOLLOW, perform temporary creation and replacement relative to that descriptor (or revalidate the directory identity immediately before each operation and fail closed). Ensure cleanup is also descriptor-relative.
  references:
  - src/harpia/config/global_config.py:165
  - src/harpia/config/global_config.py:179
  - src/harpia/config/global_config.py:201
  - .harpia/tasks/current.md:53
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 65d5e265e605aa9c2ff99d95115095226a960ca94ada5d89b91bbd2e7b6e872d

## Finding Medium — R2-006-GLOBAL-PARENT-RACE-001

- Level: Medium
- Position: 0
- Summary: Atomic global save is redirectable if its parent is swapped after validation
- Cause: save_global_config checks parent directories with lstat, then later passes the path string to tempfile.mkstemp and os.replace without holding a descriptor or using descriptor-relative no-follow operations.
- Impact: A concurrent local filesystem actor can replace the checked configuration directory with a symlink after the checks. The temporary replacement and final os.replace can then target a different directory, violating the promised unsafe-filesystem failure safety and potentially overwriting an attacker-selected path.
- Evidence: The implementation validates parent components at lines 165-168, creates the temporary file using dir=parent at line 179, and replaces the path at line 201. No directory descriptor, inode revalidation, or no-follow directory open spans those operations.
- References:
  - src/harpia/config/global_config.py:165
  - src/harpia/config/global_config.py:179
  - src/harpia/config/global_config.py:201
  - .harpia/tasks/current.md:53
- Violated criterion: Acceptance criterion: global set must use a validated atomic save and invalid input/unsafe filesystem conditions must fail without unintended writes; the task explicitly requires addressing symlinks.
- Detail: The regular-file target is checked both before and, in some modes, immediately before replacement, but the parent directory is only lexically inspected before the temporary file is created. tempfile.mkstemp(dir=parent) resolves the parent by pathname and follows a newly introduced symlink. Thus an attacker who can mutate the config directory between the lstat loop and mkstemp can redirect the temporary file; if the directory is changed after mkstemp, os.replace(target) also resolves the changed parent pathname. The operation can therefore report success while writing outside the originally validated configuration directory. This is distinct from the existing target symlink check because the target itself can remain a regular file in the replacement directory while the parent path has been redirected.
- Potential solution: Open and retain the parent directory with O_DIRECTORY|O_NOFOLLOW, perform temporary creation and replacement relative to that descriptor (or revalidate the directory identity immediately before each operation and fail closed). Ensure cleanup is also descriptor-relative.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 227.66695599420927
- Token usage: input: 1810; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.87; margin=0.76; probabilities: aligned=0.87, inconsistent=0.01, insufficient=0.11, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.66; probabilities: evidence_missing=0.14, reachable=0.8, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.87; margin=0.79; probabilities: defensive_only=0.08, overengineering=0.01, proportionate=0.87, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
