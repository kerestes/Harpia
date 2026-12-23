---
participant_id: qa-regression-reviewer
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 6cd3786b8775bfaf957cb76f130786a3607e27af27f047bbd1db0cde8ff60504
findings:
- id: QA-AGUP-CORR-001
  level: Low
  position: 0
  summary: Interrupted recreation can leave a newly created agent directory unreported.
  cause: The writer records a new parent directory only after os.mkdir returns, and its interruption handler only reconciles a pending file link.
  impact: An approved recreation can exit interrupted, leave a new empty directory behind, and omit that directory from manual recovery output.
  potential_solution: For the opt-in write path, track the in-progress directory creation so an interrupted call can conservatively identify and report the candidate, or remove it only when justified. Add a benign public-path fault-injection case with a missing agents directory and assert actual remaining paths and recovery output.
  references:
  - src/harpia/scaffolding/writer.py:289
  - src/harpia/scaffolding/writer.py:305
  - src/harpia/scaffolding/writer.py:127
  - src/harpia/scaffolding/writer.py:444
  - src/harpia/scaffolding/writer.py:458
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/adapters/cli/commands/project_agents.py:168
  - tests/test_cli_project_agents_update.py:405
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-AGUP-CORR-002
  level: Low
  position: 1
  summary: Interrupted replacement can omit a surviving rollback file from manual recovery.
  cause: Replacement rollback stages a .restore file outside transaction bookkeeping. If both restoration and removal of that staging file fail, rollback adds only the agent target to the recovery list.
  impact: The CLI omits the surviving file that may contain the operator's previous agent definition when restoring it fails.
  potential_solution: Propagate a residual restore staging path when its cleanup fails, in addition to the target, without claiming rollback succeeded. Add a deterministic synthetic replacement case that establishes publication, failed rollback and surviving previous bytes, then checks the exact CLI recovery paths.
  references:
  - src/harpia/scaffolding/writer.py:114
  - src/harpia/scaffolding/writer.py:162
  - src/harpia/scaffolding/writer.py:400
  - src/harpia/scaffolding/writer.py:458
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/adapters/cli/commands/project_agents.py:180
  - tests/test_cli_project_agents_update.py:405
  - tests/test_project_agents_update.py:109
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 6cd3786b8775bfaf957cb76f130786a3607e27af27f047bbd1db0cde8ff60504

## Finding Low — QA-AGUP-CORR-001

- Level: Low
- Position: 0
- Summary: Interrupted recreation can leave a newly created agent directory unreported.
- Cause: The writer records a new parent directory only after os.mkdir returns, and its interruption handler only reconciles a pending file link.
- Impact: An approved recreation can exit interrupted, leave a new empty directory behind, and omit that directory from manual recovery output.
- Evidence: writer._ensure_parent calls os.mkdir before _record_directory. A KeyboardInterrupt delivered after the mkdir side effect and before registration leaves that path absent from rollback's tracked directories. The existing public interruption fixture pre-creates the target parent during materialization and injects only after os.link.
- References:
  - src/harpia/scaffolding/writer.py:289
  - src/harpia/scaffolding/writer.py:305
  - src/harpia/scaffolding/writer.py:127
  - src/harpia/scaffolding/writer.py:444
  - src/harpia/scaffolding/writer.py:458
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/adapters/cli/commands/project_agents.py:168
  - tests/test_cli_project_agents_update.py:405
- Violated criterion: Acceptance criterion 3 and DEV-03/DEV-08: catchable interruption during an approved write must report the current result or uncertainty and surviving recovery paths truthfully, with bounded cleanup.
- Detail: An inventoried agent can be missing along with its native agents directory while its required skill files are still present in the separate skills directory. If the first mkdir takes effect and is then interrupted before bookkeeping, the failure handler does run and later agents stop, but rollback has no record of that directory and the CLI displays only its generic uncertainty for the agent, with no Manual recovery entry for the directory. This is a single catchable interruption with an observable side effect, not a crash, second interrupt, or concurrency guarantee. Established by source inspection; the existing post-link test does not exercise this branch.
- Potential solution: For the opt-in write path, track the in-progress directory creation so an interrupted call can conservatively identify and report the candidate, or remove it only when justified. Add a benign public-path fault-injection case with a missing agents directory and assert actual remaining paths and recovery output.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 307.26967300870456
- Token usage: input: 1837; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.78; margin=0.59; probabilities: aligned=0.78, inconsistent=0.02, insufficient=0.19, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.65; probabilities: evidence_missing=0.15, reachable=0.8, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — QA-AGUP-CORR-002

- Level: Low
- Position: 1
- Summary: Interrupted replacement can omit a surviving rollback file from manual recovery.
- Cause: Replacement rollback stages a .restore file outside transaction bookkeeping. If both restoration and removal of that staging file fail, rollback adds only the agent target to the recovery list.
- Impact: The CLI omits the surviving file that may contain the operator's previous agent definition when restoring it fails.
- Evidence: After KeyboardInterrupt the opt-in writer invokes rollback. Rollback passes saved original bytes and mode to _restore_file, which writes them to a generated .restore pathname before os.replace. Its exception handler tries to unlink that pathname. If os.replace and unlink both fail, the OSError is reduced to the original target path in rollback; the caller prints only the returned recovery paths.
- References:
  - src/harpia/scaffolding/writer.py:114
  - src/harpia/scaffolding/writer.py:162
  - src/harpia/scaffolding/writer.py:400
  - src/harpia/scaffolding/writer.py:458
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/adapters/cli/commands/project_agents.py:180
  - tests/test_cli_project_agents_update.py:405
  - tests/test_project_agents_update.py:109
- Violated criterion: Acceptance criterion 3 and DEV-03/DEV-08: report the current result or uncertainty and surviving recovery paths truthfully after interruption during an approved write.
- Detail: Consider a catchable interruption after the approved replacement has been published. The rollback attempt stages the previous local bytes in .restore. If republishing those bytes fails and cleanup of the staged file also fails, the agent target can still hold the proposal while a separate recoverable copy of the previous definition remains. The diagnostic flags the target but not the surviving copy. The public recovery test exercises new-file publication/removal. The existing replacement error test raises before its first os.replace and does not inject a restore-stage cleanup error. This finding is a reporting omission under bounded rollback, not a demand for successful restoration under storage errors.
- Potential solution: Propagate a residual restore staging path when its cleanup fails, in addition to the target, without claiming rollback succeeded. Add a deterministic synthetic replacement case that establishes publication, failed rollback and surviving previous bytes, then checks the exact CLI recovery paths.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 230.3503300063312
- Token usage: input: 1844; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.78; probabilities: aligned=0.88, inconsistent=0.01, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.61; probabilities: evidence_missing=0.17, reachable=0.78, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
