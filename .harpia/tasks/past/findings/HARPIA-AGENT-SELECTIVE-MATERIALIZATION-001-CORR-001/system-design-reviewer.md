---
participant_id: system-design-reviewer
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 40629b368d033cce59c69b2df897f5cce6d781900f2e2b627cc70b02088b296e
findings:
- id: SYS-CORR-SELECTIVE-001
  level: Medium
  position: 0
  summary: Selective materialize_agent still renders vibe-coder without usable write scope.
  cause: The additive materialize_agent use case resolves the express_implementation plan without task_scope or component_scope, even though that profile requires both scopes.
  impact: The first-class selective materialization path can commit inventory and return materialized=true while its generated vibe-coder plan has no write_paths; list_agents reconstructs the same no-scope plan and therefore reports the unusable artifact as materialized.
  potential_solution: Make the additive operation receive or derive explicit bounded task/component scopes before resolving vibe-coder, or reject vibe-coder in materialize_agent until an approved invocation scope exists. Centralize the per-agent scope projection used by developer-pack, stack, additive, and any other approved materialization caller so discovery uses the same policy and cannot certify a no-scope implementation agent.
  references:
  - src/harpia/engine/use_cases/materialize_agent.py:89-100
  - src/harpia/permissions/resolver.py:827-844
  - src/harpia/engine/use_cases/list_agents.py:129-177
  - src/harpia/adapters/mcp/agents.py:150-165
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): system-design-reviewer
- Task: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 40629b368d033cce59c69b2df897f5cce6d781900f2e2b627cc70b02088b296e

## Finding Medium — SYS-CORR-SELECTIVE-001

- Level: Medium
- Position: 0
- Summary: Selective materialize_agent still renders vibe-coder without usable write scope.
- Cause: The additive materialize_agent use case resolves the express_implementation plan without task_scope or component_scope, even though that profile requires both scopes.
- Impact: The first-class selective materialization path can commit inventory and return materialized=true while its generated vibe-coder plan has no write_paths; list_agents reconstructs the same no-scope plan and therefore reports the unusable artifact as materialized.
- Evidence: The resolver clears write_paths when a required task or component scope is absent. The materialize_agent call supplies project policy, root, harness, bindings, and approved skills but neither required scope. The developer-pack and implement_stack call sites now supply scopes, so this is a remaining call-site divergence at the same materialization boundary.
- References:
  - src/harpia/engine/use_cases/materialize_agent.py:89-100
  - src/harpia/permissions/resolver.py:827-844
  - src/harpia/engine/use_cases/list_agents.py:129-177
  - src/harpia/adapters/mcp/agents.py:150-165
- Violated criterion: Plan objective OBJ-001 and acceptance criterion 1: every approved vibe-coder materialization path must expose a usable bounded task/component write scope consistent with express_implementation.
- Detail: This corrective diff propagates PermissionBoundary(write_paths=(".",)) to vibe-coder in plan_developer_profile_materialization and in implement_stack, preserving systemic denies. However, materialize_agent is an exposed additive materialization operation and remains a separate path into the same renderer. Its resolve_agent_plan invocation omits task_scope and component_scope. build_effective_permission_plan therefore follows the required-scope fail-closed branches and leaves the effective write_paths empty. _stack_agent_file renders that plan, while materialize_agent updates agent_inventory and returns materialized=True. Discovery verifies the same no-scope rendering, so it can confirm inventory plus native bytes without detecting that the implementation agent cannot write. The resulting state is internally consistent at the byte level but violates the agent mission at the application boundary; it also leaves scope semantics duplicated across call sites rather than owned by one materialization policy.
- Potential solution: Make the additive operation receive or derive explicit bounded task/component scopes before resolving vibe-coder, or reject vibe-coder in materialize_agent until an approved invocation scope exists. Centralize the per-agent scope projection used by developer-pack, stack, additive, and any other approved materialization caller so discovery uses the same policy and cannot certify a no-scope implementation agent.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 255.2676149934996
- Token usage: input: 2039; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.75; margin=0.54; probabilities: aligned=0.75, inconsistent=0.02, insufficient=0.21, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.7; margin=0.45; probabilities: evidence_missing=0.25, reachable=0.7, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.66; probabilities: defensive_only=0.0, overengineering=0.04, proportionate=0.81, scope_expansion=0.15, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0
