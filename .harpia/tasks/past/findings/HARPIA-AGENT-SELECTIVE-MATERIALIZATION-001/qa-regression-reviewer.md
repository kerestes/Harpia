---
participant_id: qa-regression-reviewer
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: e563b943f2d54b17ddc44c2533eacee699c3b64a73f5b94494b616e363fc2123
findings:
- id: QA-LIST-PRIMARY-001
  level: Medium
  position: 0
  summary: Agent discovery misreports primary planner/adopter materializations as absent
  cause: list_agents validates native bytes against _stack_agent_file with its default primary=false, while initialization materializes planner/adopter with primary=true.
  impact: The public discovery result reports materialized:false for an existing, inventory-backed native agent, so onboarding cannot reliably distinguish materialized from registered-only state and may recommend an already-present agent.
  potential_solution: Discovery should use the renderer/primary mode that owns the existing target (including planner/adopter primary initialization), or represent and verify the materialization mode as part of the factual state rather than assuming the stack renderer's default.
  references:
  - src/harpia/engine/use_cases/list_agents.py:127-156
  - src/harpia/agents/materialization.py:1356-1399
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: e563b943f2d54b17ddc44c2533eacee699c3b64a73f5b94494b616e363fc2123

## Finding Medium — QA-LIST-PRIMARY-001

- Level: Medium
- Position: 0
- Summary: Agent discovery misreports primary planner/adopter materializations as absent
- Cause: list_agents validates native bytes against _stack_agent_file with its default primary=false, while initialization materializes planner/adopter with primary=true.
- Impact: The public discovery result reports materialized:false for an existing, inventory-backed native agent, so onboarding cannot reliably distinguish materialized from registered-only state and may recommend an already-present agent.
- Evidence: In an isolated synthetic project, plan_planner_materialization(..., primary=True) wrote .opencode/agents/planner.md and the project inventory contained planner, but list_agents(ListAgentsRequest(root)) returned planner.materialized == False. The mismatch is deterministic and does not depend on the full-suite environment.
- References:
  - src/harpia/engine/use_cases/list_agents.py:127-156
  - src/harpia/agents/materialization.py:1356-1399
- Violated criterion: Acceptance criterion 5: registered-agent discovery must expose enough factual project state to distinguish materialized from not materialized.
- Detail: The discovery use case reconstructs the expected native definition with _stack_agent_file(resolved, harness, model=model) and does not pass the primary mode used by the planner/adopter renderers. _native_mode makes user-facing agents primary by exposure, but planner and adopter are delegated and their initialization materializers explicitly default primary=True. Therefore a valid primary planner/adopter file plus matching project inventory is compared to a different subagent definition and is classified as not materialized. This was reproduced without mutating the repository: an isolated temporary project was populated with plan_planner_materialization(..., primary=True), its inventory was recorded, and the result was false while the native file existed.
- Potential solution: Discovery should use the renderer/primary mode that owns the existing target (including planner/adopter primary initialization), or represent and verify the materialization mode as part of the factual state rather than assuming the stack renderer's default.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 402.25014300085604
- Token usage: input: 2179; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.77; probabilities: aligned=0.86, inconsistent=0.03, insufficient=0.09, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.87; probabilities: conflict=0.01, outside=0.06, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.76; probabilities: evidence_missing=0.08, reachable=0.84, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0
