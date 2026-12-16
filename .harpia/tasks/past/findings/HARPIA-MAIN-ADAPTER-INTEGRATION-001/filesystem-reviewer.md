---
participant_id: filesystem-reviewer
task_id: HARPIA-MAIN-ADAPTER-INTEGRATION-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 0dcec489d807491d5298e07a8c731bcbdd5fde6987965180ece3d43778b6c1c7
findings:
- id: FS-INTEGRATION-001
  level: Medium
  position: 0
  summary: Binding hides rollback recovery paths after a partial materialization failure
  cause: The binding use case replaces the bounded writer's detailed ProjectWriteError with a generic ValueError, and the MCP adapter further sanitizes the error without preserving recovery status or paths.
  impact: If a later write fails and restoration of an already replaced native agent also fails, the caller is not told that the agent remains modified or which path needs manual recovery; project metadata and native files can disagree.
  potential_solution: Preserve a sanitized structured partial-recovery status and bounded recovery paths through the use case and MCP error contract, distinguishing clean rollback from incomplete rollback; add a focused injected-restore-failure regression without disclosing file contents.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:44
  - src/harpia/engine/use_cases/bind_skills.py:64
  - src/harpia/scaffolding/writer.py:88
  - src/harpia/scaffolding/writer.py:358
  - src/harpia/adapters/mcp/skill_binding.py:169
  - tests/test_skill_binding_mcp.py:403
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-MAIN-ADAPTER-INTEGRATION-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 0dcec489d807491d5298e07a8c731bcbdd5fde6987965180ece3d43778b6c1c7

## Finding Medium — FS-INTEGRATION-001

- Level: Medium
- Position: 0
- Summary: Binding hides rollback recovery paths after a partial materialization failure
- Cause: The binding use case replaces the bounded writer's detailed ProjectWriteError with a generic ValueError, and the MCP adapter further sanitizes the error without preserving recovery status or paths.
- Impact: If a later write fails and restoration of an already replaced native agent also fails, the caller is not told that the agent remains modified or which path needs manual recovery; project metadata and native files can disagree.
- Evidence: A supplemental isolated synthetic check called _replace_config_if_unchanged with an existing agent, injected failure on the subsequent config write and a restore failure. The writer cause reported the agent in recovery_paths, while the surfaced ValueError only named project.yml; the agent retained new content and project.yml retained original content. MCP catches that ValueError and returns only Unable to bind skills.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:44
  - src/harpia/engine/use_cases/bind_skills.py:64
  - src/harpia/scaffolding/writer.py:88
  - src/harpia/scaffolding/writer.py:358
  - src/harpia/adapters/mcp/skill_binding.py:169
  - tests/test_skill_binding_mcp.py:403
- Violated criterion: Acceptance criteria 2 and 4: preserve validation/error behavior and retain substantive behavior evidence; filesystem gate requires cleanup failures and exact recovery paths to be reported honestly.
- Detail: The transaction writes materialized native files before replacing the config. When a later write raises, write_project_files attempts rollback and puts any failed restoration paths in ProjectWriteError.recovery_paths. _replace_config_if_unchanged catches that exception and emits only a config-conflict ValueError. The MCP wrapper then returns a fixed generic message, so a client cannot distinguish a fully rolled-back operation from one that left a modified native agent behind. The focused rollback test covers successful restoration, not a failed restoration. This is narrower than the documented accepted generic binding diagnostics limitation: the missing information here is actual partial filesystem damage and its recovery location.
- Potential solution: Preserve a sanitized structured partial-recovery status and bounded recovery paths through the use case and MCP error contract, distinguishing clean rollback from incomplete rollback; add a focused injected-restore-failure regression without disclosing file contents.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 333.6512250098167
- Token usage: input: 1716; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.86; probabilities: conflict=0.02, outside=0.06, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.59; probabilities: evidence_missing=0.19, reachable=0.78, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.78; margin=0.59; probabilities: defensive_only=0.01, overengineering=0.02, proportionate=0.78, scope_expansion=0.19, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, mismatch=0.05, missing=0.01, unclear=0.0
