---
participant_id: reviewer-2
task_id: HARPIA-SKILL-BINDING-MCP-004B
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 73d78df829f306d1c3d5d720f589e9d5b1742654349c1c808fcc0a5f5ba1c052
findings:
- id: R2-BIND-001
  level: Medium
  position: 0
  summary: A later implement_stack run silently erases bound skills from agent_inventory
  cause: bind_skills records the confirmed composition in both skill_bindings and agent_inventory, but implement_stack rebuilds each planned agent's inventory from only the phase-one plan and replaces the existing entry for that agent. It does not merge the persisted skill_bindings into that replacement.
  impact: After a successful bind, rerunning the existing implement_stack operation leaves skill_bindings present but makes agent_inventory falsely report only the automatic minimum. Consumers that use inventory as the materialization/source-of-truth metadata, including worktree preparation paths that recreate inventory, can omit the confirmed project-bound skill even though the project configuration claims it is bound. This creates a silent configuration/materialization drift rather than a closed failure.
  potential_solution: When implement_stack merges its phase-one inventory, preserve the existing bound composition for any agent with a skill_bindings entry, or compute the merged inventory through the same canonical bound-selection path before writing. Add a regression test that binds a skill, reruns implement_stack, and verifies both project.yml inventory and any recreate/copy preparation retain the bound skill.
  references:
  - src/harpia/engine/use_cases/implement_stack.py:140
  - src/harpia/engine/use_cases/implement_stack.py:147
  - src/harpia/engine/use_cases/implement_stack.py:153
  - src/harpia/engine/use_cases/bind_skills.py:142
  - src/harpia/engine/use_cases/create_worktree.py:221
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-SKILL-BINDING-MCP-004B
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 73d78df829f306d1c3d5d720f589e9d5b1742654349c1c808fcc0a5f5ba1c052

## Finding Medium — R2-BIND-001

- Level: Medium
- Position: 0
- Summary: A later implement_stack run silently erases bound skills from agent_inventory
- Cause: bind_skills records the confirmed composition in both skill_bindings and agent_inventory, but implement_stack rebuilds each planned agent's inventory from only the phase-one plan and replaces the existing entry for that agent. It does not merge the persisted skill_bindings into that replacement.
- Impact: After a successful bind, rerunning the existing implement_stack operation leaves skill_bindings present but makes agent_inventory falsely report only the automatic minimum. Consumers that use inventory as the materialization/source-of-truth metadata, including worktree preparation paths that recreate inventory, can omit the confirmed project-bound skill even though the project configuration claims it is bound. This creates a silent configuration/materialization drift rather than a closed failure.
- Evidence: src/harpia/engine/use_cases/bind_skills.py:142-153 explicitly updates the target agent's agent_inventory with the resolved bound composition. src/harpia/engine/use_cases/implement_stack.py:140-165 constructs a phase-one-only AgentSkillInventory and replaces the existing entry at the same agent_id. The implementation has no read of config.skill_bindings in implement_stack. src/harpia/engine/use_cases/create_worktree.py:221-257 and 482-501 consume agent_inventory when preparing derived projects, making the stale inventory observable downstream.
- References:
  - src/harpia/engine/use_cases/implement_stack.py:140
  - src/harpia/engine/use_cases/implement_stack.py:147
  - src/harpia/engine/use_cases/implement_stack.py:153
  - src/harpia/engine/use_cases/bind_skills.py:142
  - src/harpia/engine/use_cases/create_worktree.py:221
- Violated criterion: The materialized agent/skill composition and project-owned binding state must remain consistent across the shared implement_stack/materialization paths; bind_skills materializes confirmed bound skills and implement_stack must not cause the project inventory to silently forget them.
- Detail: The first bind writes the selected IDs into skill_bindings and writes the resolved full skill plan into agent_inventory. However, implement_stack's inventory update is not a no-op after binding: it computes inventory from its canonical phase-one plans, then for every matching agent replaces the pre-existing inventory entry. Since the phase-one plan intentionally excludes project-bound skills, the existing planner/adopter entry is overwritten with a reduced list on the next implement_stack call. The native files may be preserved by the no-overwrite behavior, so the defect is especially quiet: filesystem artifacts can still contain the bound skill while project.yml inventory says they do not. Worktree preparation has explicit inventory consumers, so a later recreate/copy workflow can use this false metadata and fail to carry the confirmed addition. The persisted skill_bindings field alone does not repair the derived inventory until bind_skills is called again, which is deliberately not a supported divergent reconfiguration operation. The architect evidence is strong for the repository suite, but the listed tests do not exercise bind-then-implement_stack or inventory consumers after rebinding.
- Potential solution: When implement_stack merges its phase-one inventory, preserve the existing bound composition for any agent with a skill_bindings entry, or compute the merged inventory through the same canonical bound-selection path before writing. Add a regression test that binds a skill, reruns implement_stack, and verifies both project.yml inventory and any recreate/copy preparation retain the bound skill.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 282.5485390203539
- Token usage: input: 2219; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.78; probabilities: evidence_missing=0.09, reachable=0.87, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.95, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, mismatch=0.05, missing=0.01, unclear=0.0
