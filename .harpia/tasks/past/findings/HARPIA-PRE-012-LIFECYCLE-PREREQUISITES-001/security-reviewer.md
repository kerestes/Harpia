---
participant_id: security-reviewer
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 3d802e235a65e7fc05a719cbb0afb7c47656ce608e5e627685684686ac72ab55
findings:
- id: SEC-PRE012-WORKTREE-METADATA-SYMLINK-001
  level: Medium
  position: 0
  summary: Automatic worktree preparation follows destination project-marker symlinks before bounded-writer validation.
  cause: The automatic-inheritance branch explicitly permits an existing destination .harpia/project.yml, then reads it with Path.read_bytes() before ProjectWritePlan reaches the writer's no-follow and regular-file checks.
  impact: A Git materialized destination marker that is a symlink can redirect the synchronous preparation request to an external regular file, FIFO, device, or unbounded stream. This can read data outside the destination and can block or exhaust the process before the writer rejects the unsafe target, causing a denial of service and weakening the protected-path/symlink boundary.
  potential_solution: Before taking expected_bytes, inspect the destination marker with a no-follow, nonblocking descriptor; require the opened descriptor and fstat result to be the same regular file, read only from that descriptor, and reject symlinks/FIFOs/devices before any read. Reuse or extract the writer's O_NOFOLLOW|O_NONBLOCK plus fstat/samestat pattern. Preserve the expected-byte compare only from that safe descriptor snapshot, and ensure the automatic path fails immediately without exposing external bytes.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:513
  - src/harpia/engine/use_cases/create_worktree.py:581-592
  - src/harpia/scaffolding/writer.py:249-260
  - src/harpia/scaffolding/writer.py:285-325
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 3d802e235a65e7fc05a719cbb0afb7c47656ce608e5e627685684686ac72ab55

## Finding Medium — SEC-PRE012-WORKTREE-METADATA-SYMLINK-001

- Level: Medium
- Position: 0
- Summary: Automatic worktree preparation follows destination project-marker symlinks before bounded-writer validation.
- Cause: The automatic-inheritance branch explicitly permits an existing destination .harpia/project.yml, then reads it with Path.read_bytes() before ProjectWritePlan reaches the writer's no-follow and regular-file checks.
- Impact: A Git materialized destination marker that is a symlink can redirect the synchronous preparation request to an external regular file, FIFO, device, or unbounded stream. This can read data outside the destination and can block or exhaust the process before the writer rejects the unsafe target, causing a denial of service and weakening the protected-path/symlink boundary.
- Evidence: In the automatic branch, an existing marker is exempted from the conflict refusal (line 513), and lines 581-592 call conflicting.read_bytes() and decode it before write_project_files() performs validation. I ran a supplemental isolated fixture that committed a project.yml symlink to a FIFO, replaced that link with valid regular metadata in the source checkout so source resolution succeeded, and invoked the real automatic create_worktree path; the request blocked in the pre-read until a one-second alarm, then was wrapped as 'destination project metadata is unavailable'. The same isolated check confirmed native harness symlinks are rejected, so this finding is specifically the destination metadata pre-read.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:513
  - src/harpia/engine/use_cases/create_worktree.py:581-592
  - src/harpia/scaffolding/writer.py:249-260
  - src/harpia/scaffolding/writer.py:285-325
- Violated criterion: Acceptance criterion 2 requires systemic protected-path denials to remain enforced; the automatic worktree path bypasses the bounded no-follow validation long enough to follow an unsafe destination marker. This also conflicts with the task's required symlink-safe bounded preparation behavior.
- Detail: The new automatic mode has to replace a tracked destination project.yml so that the destination receives a newly derived identity, and therefore it sets automatic_inheritance=True and allows an existing marker. That is a valid contract decision, but the precondition snapshot is unsafe: _existing_path() treats a symlink as present, and conflicting.read_bytes() follows it. A malicious or otherwise unsafe source branch can have a tracked project.yml symlink in HEAD while the source working tree currently contains a valid regular marker; Git then materializes the symlink in the new destination, source resolution succeeds, and automatic preparation follows the destination link. A link to an existing FIFO reproducibly stalls the call; links to external regular files are read before the writer's lstat/O_NOFOLLOW checks, and links to special or very large sources can produce blocking or resource-exhaustion behavior. The later writer rejection does not undo the unsafe read or the time already spent blocked.
- Potential solution: Before taking expected_bytes, inspect the destination marker with a no-follow, nonblocking descriptor; require the opened descriptor and fstat result to be the same regular file, read only from that descriptor, and reject symlinks/FIFOs/devices before any read. Reuse or extract the writer's O_NOFOLLOW|O_NONBLOCK plus fstat/samestat pattern. Preserve the expected-byte compare only from that safe descriptor snapshot, and ensure the automatic path fails immediately without exposing external bytes.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 318.9330820023315
- Token usage: input: 2134; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.03, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.77; margin=0.64; probabilities: conflict=0.09, outside=0.13, unclear=0.01, within=0.77
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.63; probabilities: evidence_missing=0.15, reachable=0.78, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.84; margin=0.73; probabilities: defensive_only=0.11, overengineering=0.01, proportionate=0.84, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.8; margin=0.63; probabilities: aligned=0.8, mismatch=0.17, missing=0.02, unclear=0.01
