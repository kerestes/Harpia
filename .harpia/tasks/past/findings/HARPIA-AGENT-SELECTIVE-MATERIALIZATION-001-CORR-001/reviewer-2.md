---
participant_id: reviewer-2
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 29e80d390b3190ad4447dedb4e3c7881f93e0711ad4b097cb0fe5257149efc06
findings:
- id: REV2-CORR-STACK-SKILL-001
  level: Medium
  position: 0
  summary: implement_stack still commits inventory over drifted required skill files
  cause: The corrective artifact verification was added to materialize_agent and list_agents, but implement_stack still consumes plan_skill_materialization.files/preserved without comparing preserved skill targets to canonical artifact bytes.
  impact: A project with an existing modified or incomplete required skill file can receive the corresponding agent_inventory entry and a successful ImplementStackResult while the native skill is not the package selected by the plan. Subsequent list_agents then reports the agent as not materialized, so the stack operation's completion claim and persisted inventory disagree with discovery.
  potential_solution: Before writing inventory in implement_stack, verify every artifact in each resolved skill plan against the canonical bytes using the same safe artifact reader/verification contract as materialize_agent/list_agents; reject unsafe, missing, incomplete, or drifted existing targets before the transaction. Recheck after the transaction if the contract requires post-write integrity, with bounded rollback on failure. Add focused tests for a pre-existing drifted required skill and a missing/incomplete package target through implement_stack, asserting no inventory commit and no success claim.
  references:
  - src/harpia/skills/materialization.py:194
  - src/harpia/skills/materialization.py:199
  - src/harpia/engine/use_cases/implement_stack.py:202
  - src/harpia/engine/use_cases/implement_stack.py:212
  - src/harpia/engine/use_cases/implement_stack.py:239
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 29e80d390b3190ad4447dedb4e3c7881f93e0711ad4b097cb0fe5257149efc06

## Finding Medium — REV2-CORR-STACK-SKILL-001

- Level: Medium
- Position: 0
- Summary: implement_stack still commits inventory over drifted required skill files
- Cause: The corrective artifact verification was added to materialize_agent and list_agents, but implement_stack still consumes plan_skill_materialization.files/preserved without comparing preserved skill targets to canonical artifact bytes.
- Impact: A project with an existing modified or incomplete required skill file can receive the corresponding agent_inventory entry and a successful ImplementStackResult while the native skill is not the package selected by the plan. Subsequent list_agents then reports the agent as not materialized, so the stack operation's completion claim and persisted inventory disagree with discovery.
- Evidence: plan_skill_materialization explicitly preserves any existing target unless it is in replace_targets (src/harpia/skills/materialization.py:194-205). implement_stack adds those files/preserved paths and writes merged agent_inventory in the same transaction without inspecting artifact bytes (src/harpia/engine/use_cases/implement_stack.py:202-239). The new checks exist only in materialize_agent before/after its write and in list_agents discovery (src/harpia/engine/use_cases/materialize_agent.py:133-179; src/harpia/engine/use_cases/list_agents.py:145-153).
- References:
  - src/harpia/skills/materialization.py:194
  - src/harpia/skills/materialization.py:199
  - src/harpia/engine/use_cases/implement_stack.py:202
  - src/harpia/engine/use_cases/implement_stack.py:212
  - src/harpia/engine/use_cases/implement_stack.py:239
- Violated criterion: Acceptance criterion 3: required native skill artifacts must not permit a complete materialization claim when conflicting, incomplete, missing, unsafe, or drifted; and criterion 4's truthful completion/idempotent materialization contract.
- Detail: The corrective task closes the accepted state-integrity finding for additive materialization by validating every required artifact before and after the write in materialize_agent, and discovery now independently checks those artifacts. That does not cover the still-supported implement_stack path. If .opencode/skills/<required-skill>/SKILL.md already exists with operator-owned bytes, plan_skill_materialization classifies it as preserved; implement_stack proceeds to merge the selected agent's required_skill_ids into project.yml and returns normally. No canonical package comparison is performed in this path. The resulting inventory says the skill is required even though the native artifact is drifted. list_agents will later fail its artifact comparison and return materialized=false, demonstrating a directly contradictory state rather than a harmless preservation choice. The same issue applies to any existing package reference file preserved by the no-overwrite planner. The correction must either fail closed before committing inventory, or report a distinct incomplete/drifted result and avoid a complete claim; simply relying on later discovery leaves the committing operation non-compliant.
- Potential solution: Before writing inventory in implement_stack, verify every artifact in each resolved skill plan against the canonical bytes using the same safe artifact reader/verification contract as materialize_agent/list_agents; reject unsafe, missing, incomplete, or drifted existing targets before the transaction. Recheck after the transaction if the contract requires post-write integrity, with bounded rollback on failure. Add focused tests for a pre-existing drifted required skill and a missing/incomplete package target through implement_stack, asserting no inventory commit and no success claim.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 411.88151398091577
- Token usage: input: 2248; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.75; margin=0.54; probabilities: conflict=0.03, outside=0.21, unclear=0.01, within=0.75
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.67; probabilities: evidence_missing=0.14, reachable=0.81, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.64; margin=0.3; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.64, scope_expansion=0.34, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
