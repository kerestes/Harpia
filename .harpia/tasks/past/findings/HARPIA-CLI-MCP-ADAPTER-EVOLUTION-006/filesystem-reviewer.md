---
participant_id: filesystem-reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: aa292c5dc1ef13656f0e46758f82fe6032dcf99fd00b95d4e514327cf2af9d23
findings:
- id: FS-006-001
  level: Medium
  position: 0
  summary: Local model changes hide incomplete rollback and recovery paths
  cause: The CLI converts every ProjectWriteError into the same generic failure, discarding the bounded writer's recovery_paths.
  impact: After a write failure followed by a rollback failure, the operator is not told that project metadata may need recovery or which path requires attention.
  potential_solution: Handle ProjectWriteError separately; surface a fixed, sanitized incomplete-rollback warning and safely rendered instance-relative recovery paths when recovery_paths is nonempty, and add an injected failure test verifying the CLI output.
  references:
  - src/harpia/engine/use_cases/model_configuration.py:133
  - src/harpia/scaffolding/writer.py:31
  - src/harpia/scaffolding/writer.py:358
  - src/harpia/adapters/cli/commands/models.py:44
  - src/harpia/adapters/cli/commands/models.py:98
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: aa292c5dc1ef13656f0e46758f82fe6032dcf99fd00b95d4e514327cf2af9d23

## Finding Medium — FS-006-001

- Level: Medium
- Position: 0
- Summary: Local model changes hide incomplete rollback and recovery paths
- Cause: The CLI converts every ProjectWriteError into the same generic failure, discarding the bounded writer's recovery_paths.
- Impact: After a write failure followed by a rollback failure, the operator is not told that project metadata may need recovery or which path requires attention.
- Evidence: Local changes call write_project_files for .harpia/project.yml; its failure handler collects rollback failures in ProjectWriteError.recovery_paths. ProjectWriteError extends RuntimeError, which _change catches and passes to _failure; _failure prints only 'Unable to process model configuration.'
- References:
  - src/harpia/engine/use_cases/model_configuration.py:133
  - src/harpia/scaffolding/writer.py:31
  - src/harpia/scaffolding/writer.py:358
  - src/harpia/adapters/cli/commands/models.py:44
  - src/harpia/adapters/cli/commands/models.py:98
- Violated criterion: Address failure safety and loss of unrelated configuration; filesystem cleanup failures must be reported with honest partial-progress and actionable recovery paths.
- Detail: A local set or clear uses the existing bounded project writer to replace project.yml. The writer captures original bytes and, on an application error, attempts restoration; when restoration fails it reports the affected paths in ProjectWriteError.recovery_paths. The new CLI catches this as RuntimeError and suppresses both the incomplete-rollback distinction and recovery paths. Consequently a metadata file that was not restored, or a leftover temporary file, can be presented as an ordinary failed request with no actionable recovery indication. This is specifically the newly exposed CLI failure boundary, not a claim that the underlying writer lacks rollback. The current CLI model tests cover successful writes and basic symlink rejection, but do not exercise rollback failure.
- Potential solution: Handle ProjectWriteError separately; surface a fixed, sanitized incomplete-rollback warning and safely rendered instance-relative recovery paths when recovery_paths is nonempty, and add an injected failure test verifying the CLI output.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 359.2642799922032
- Token usage: input: 1783; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, inconsistent=0.02, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.88; margin=0.78; probabilities: evidence_missing=0.1, reachable=0.88, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.94; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.96, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, mismatch=0.03, missing=0.05, unclear=0.0
