---
participant_id: system-design-reviewer
task_id: HARPIA-SKILL-BINDING-MCP-004B
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 9342eb166b5ca172d3306bc0639c40f8e0331bad03eb6859a81a2bec998be4ee
findings:
- id: SYS-DESIGN-004B-001
  level: High
  position: 0
  summary: bind_skills drops the approved-stack composition from phase one
  cause: The second-phase use case resolves the target agent with only a BoundSkillSelection. It does not carry forward the ApprovedStackPlan or the phase-one resolved skill set produced by implement_stack, and the project configuration stores only a stack id/version rather than the approved plan axes.
  impact: Binding a skill after implement_stack rewrites the target agent definition and agent_inventory to role skills plus the newly bound skills, omitting stack-derived skills already materialized in phase one. The native harness therefore receives a different agent composition after binding, and dependencies or conflicts between a bound skill and an approved-stack skill are not evaluated against the actual final set.
  potential_solution: Make the phase-one approved composition a durable, typed project-owned input for the second phase (for example, persist the approved plan axes or a canonical per-agent phase-one composition) and pass it through resolve_agent_plan and plan_bound_agent_materialization. Compose role, approved-stack, bound, contextual, and verification groups in the declared order, validate dependencies/conflicts over that complete set, and update inventory/native definitions from that result. Add a focused two-phase test that runs an approved stack materialization followed by bind_skills and asserts stack skills remain present.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:105-126
  - src/harpia/engine/use_cases/bind_skills.py:143-153
  - src/harpia/agents/materialization.py:949-975
  - src/harpia/engine/use_cases/implement_stack.py:102-145
  - src/harpia/skills/composition.py:123-175
  - src/harpia/config/project_config.py:234-248
  - tests/test_skill_binding_mcp.py:104-125
  - .harpia/tasks/current.md:164-168
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): system-design-reviewer
- Task: HARPIA-SKILL-BINDING-MCP-004B
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 9342eb166b5ca172d3306bc0639c40f8e0331bad03eb6859a81a2bec998be4ee

## Finding High — SYS-DESIGN-004B-001

- Level: High
- Position: 0
- Summary: bind_skills drops the approved-stack composition from phase one
- Cause: The second-phase use case resolves the target agent with only a BoundSkillSelection. It does not carry forward the ApprovedStackPlan or the phase-one resolved skill set produced by implement_stack, and the project configuration stores only a stack id/version rather than the approved plan axes.
- Impact: Binding a skill after implement_stack rewrites the target agent definition and agent_inventory to role skills plus the newly bound skills, omitting stack-derived skills already materialized in phase one. The native harness therefore receives a different agent composition after binding, and dependencies or conflicts between a bound skill and an approved-stack skill are not evaluated against the actual final set.
- Evidence: bind_skills.py:105-126 constructs the bound-only selection, resolves the agent plan without approved_stack_plan, and calls plan_bound_agent_materialization with only selected_ids. bind_skills.py:143-153 then replaces the target inventory entry with resolved.skill_plan.skill_ids. plan_bound_agent_materialization in materialization.py:949-975 likewise resolves only bound_selection. By contrast, implement_stack.py:102-145 resolves and inventories each agent with approved_stack_plan. The supplemental read-only check `uv run python` resolved architect with Java/Spring Boot as ('project-governance', 'software-architecture', 'backend-architecture', 'frontend-architecture', 'safe-scaffolding', 'java', 'spring-boot'), while the binding path resolved the same agent with fastmcp-development as ('project-governance', 'software-architecture', 'backend-architecture', 'frontend-architecture', 'safe-scaffolding', 'fastmcp-development'), dropping java and spring-boot. The focused binding test only exercises a project with no approved stack (test_skill_binding_mcp.py:104-125), so it does not cover the two-phase composition.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:105-126
  - src/harpia/engine/use_cases/bind_skills.py:143-153
  - src/harpia/agents/materialization.py:949-975
  - src/harpia/engine/use_cases/implement_stack.py:102-145
  - src/harpia/skills/composition.py:123-175
  - src/harpia/config/project_config.py:234-248
  - tests/test_skill_binding_mcp.py:104-125
  - .harpia/tasks/current.md:164-168
- Violated criterion: The fixed implement_stack phase and second bind_skills phase must share the canonical materialization/composition path; phase two must materialize confirmed additions without losing the fixed phase-one agent and stack skill set.
- Detail: ResolvedSkillPlan already has a distinct approved-stack group before the bound group, but bind_skills never supplies an approved-stack input. Since implement_stack does not persist the complete ApprovedStackPlan and ProjectConfig.StackSelection contains only id and catalog_version, the binder has no durable canonical input from which to reconstruct that group. It instead creates a new role-plus-bound projection and explicitly replaces the existing native agent file. This is a cross-boundary state-flow defect between project configuration ownership, engine orchestration, agent planning, and native materialization: the second-phase writer commits a projection that is internally consistent for role-plus-bound skills but inconsistent with the committed phase-one project state.
- Potential solution: Make the phase-one approved composition a durable, typed project-owned input for the second phase (for example, persist the approved plan axes or a canonical per-agent phase-one composition) and pass it through resolve_agent_plan and plan_bound_agent_materialization. Compose role, approved-stack, bound, contextual, and verification groups in the declared order, validate dependencies/conflicts over that complete set, and update inventory/native definitions from that result. Add a focused two-phase test that runs an approved stack materialization followed by bind_skills and asserts stack skills remain present.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 278.4250270051416
- Token usage: input: 2306; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.03, outside=0.01, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.76; probabilities: evidence_missing=0.08, reachable=0.84, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.73; margin=0.47; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.73, scope_expansion=0.26, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.84; probabilities: aligned=0.91, mismatch=0.07, missing=0.02, unclear=0.0
