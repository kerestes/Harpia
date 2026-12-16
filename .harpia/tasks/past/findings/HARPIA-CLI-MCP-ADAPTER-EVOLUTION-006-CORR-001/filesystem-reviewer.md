---
participant_id: filesystem-reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 9160ef2d0902aa537a74862a05846fd1f185cd39e4b6f56511aa113e8c19a14d
findings:
- id: FS-CORR-001
  level: Medium
  position: 0
  summary: Installer finalization opens unsafe configuration targets before rejecting them
  cause: Finalization calls exists and blocking read_bytes on config.yml before the save helper checks its type or rejects final symlinks.
  impact: A FIFO at the configuration path can indefinitely block finalization; a final symlink is followed and its target read before the eventual rejection.
  potential_solution: Acquire the finalization snapshot with a shared no-follow, non-blocking regular-file reader, parse and validate those exact bytes, and reject unsafe or dangling final components before reading; add installer-finalization tests for FIFO and final symlink as well as symlinked ancestors.
  references:
  - src/harpia/install/finalization.py:81
  - src/harpia/config/global_config.py:169
  - src/harpia/engine/use_cases/model_configuration.py:52
  - tests/test_cli_models.py:386
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: FS-CORR-002
  level: Medium
  position: 1
  summary: Incomplete rollback hides surviving temporary-file recovery paths
  cause: The local models use case keeps only a recovery path exactly equal to project.yml and drops all other bounded writer recovery paths.
  impact: A failed cleanup can leave an instance-local temporary file containing rewritten project configuration, but the operator is not told its path and cannot identify the artifact to inspect or remove.
  potential_solution: Convert each validated writer-reported recovery path beneath the resolved instance root into a safe relative path, enforcing containment and escaping on presentation; test a real writer failure plus temporary cleanup failure and assert the resulting exact relative recovery path.
  references:
  - src/harpia/engine/use_cases/model_configuration.py:155
  - src/harpia/scaffolding/writer.py:314
  - src/harpia/scaffolding/writer.py:88
  - tests/test_cli_models.py:460
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 9160ef2d0902aa537a74862a05846fd1f185cd39e4b6f56511aa113e8c19a14d

## Finding Medium — FS-CORR-001

- Level: Medium
- Position: 0
- Summary: Installer finalization opens unsafe configuration targets before rejecting them
- Cause: Finalization calls exists and blocking read_bytes on config.yml before the save helper checks its type or rejects final symlinks.
- Impact: A FIFO at the configuration path can indefinitely block finalization; a final symlink is followed and its target read before the eventual rejection.
- Evidence: finalization.py lines 81–86 call exists(), read_bytes(), then load_global_config(); save_global_config's lstat and regular-file check only occur later at lines 169–174. Path.read_bytes uses a blocking ordinary open; the safe global models read instead uses O_NOFOLLOW|O_NONBLOCK and fstat. The installer symlink-ancestor test exercises only a regular final component.
- References:
  - src/harpia/install/finalization.py:81
  - src/harpia/config/global_config.py:169
  - src/harpia/engine/use_cases/model_configuration.py:52
  - tests/test_cli_models.py:386
- Violated criterion: Regular global config under a symlinked ancestor is readable and writable, while a symlinked final config is rejected with no write-through; original finalization behavior is preserved. Non-regular files must not be opened blindly.
- Detail: The newly added expected-bytes snapshot is read from the final component without no-follow or non-blocking safeguards before validated replacement is reached. A pre-existing named pipe makes exists() true, and read_bytes() waits for a writer instead of rejecting an unsafe file. A symlink to a regular file is likewise followed twice during the read and validation, even though save_global_config ultimately rejects the symlink without writing through it. This is a deterministic unsafe-target issue, not the explicitly excluded concurrent parent-swap race.
- Potential solution: Acquire the finalization snapshot with a shared no-follow, non-blocking regular-file reader, parse and validate those exact bytes, and reject unsafe or dangling final components before reading; add installer-finalization tests for FIFO and final symlink as well as symlinked ancestors.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 319.626087002689
- Token usage: input: 1740; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.04, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.88; probabilities: conflict=0.04, outside=0.04, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.73; margin=0.53; probabilities: evidence_missing=0.2, reachable=0.73, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.8; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.88, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, mismatch=0.04, missing=0.02, unclear=0.0

## Finding Medium — FS-CORR-002

- Level: Medium
- Position: 1
- Summary: Incomplete rollback hides surviving temporary-file recovery paths
- Cause: The local models use case keeps only a recovery path exactly equal to project.yml and drops all other bounded writer recovery paths.
- Impact: A failed cleanup can leave an instance-local temporary file containing rewritten project configuration, but the operator is not told its path and cannot identify the artifact to inspect or remove.
- Evidence: writer.py records the .project.yml.*.tmp file before writing, reports failed cleanup paths from rollback, and raises ProjectWriteError with those paths (lines 314–325 and 358–364). model_configuration.py lines 155–162 maps only exact .harpia/project.yml to a recovery path and otherwise emits an empty tuple. The injected test supplies the metadata path plus an external path, but never a bounded temporary recovery path.
- References:
  - src/harpia/engine/use_cases/model_configuration.py:155
  - src/harpia/scaffolding/writer.py:314
  - src/harpia/scaffolding/writer.py:88
  - tests/test_cli_models.py:460
- Violated criterion: A local rollback failure surfaces a fixed incomplete-rollback notice and safe instance-relative recovery paths, without leaking arbitrary exception details.
- Detail: For example, after creation of .harpia/.project.yml.<random>.tmp, an error in writing/chmod/replacement followed by failure to unlink that temp produces a real ProjectWriteError whose recovery_paths includes that temp. The target equality filter discards it, and the CLI prints only 'rollback incomplete' without the surviving path. Since the staging file contains the entire replacement project document, it may retain configuration data and needs actionable cleanup. This does not require the excluded parent-swap race.
- Potential solution: Convert each validated writer-reported recovery path beneath the resolved instance root into a safe relative path, enforcing containment and escaping on presentation; test a real writer failure plus temporary cleanup failure and assert the resulting exact relative recovery path.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 316.1006849986734
- Token usage: input: 1709; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.82; probabilities: aligned=0.89, inconsistent=0.03, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.84; margin=0.73; probabilities: conflict=0.05, outside=0.11, unclear=0.0, within=0.84
  - reachability: choice=reachable; dominant_probability=0.77; margin=0.6; probabilities: evidence_missing=0.17, reachable=0.77, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.9; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.95, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0
