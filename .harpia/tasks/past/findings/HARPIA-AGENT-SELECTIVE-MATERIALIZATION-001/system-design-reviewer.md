---
participant_id: system-design-reviewer
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: a2dcf37fcd1146a5ba64266329a6c7064f0e809dd0c58004b92da131f4bf7219
findings:
- id: SYS-SELECTIVE-001
  level: High
  position: 0
  summary: Vibe-coder is materialized with an implementation profile but without usable write scope
  cause: The new express_implementation profile requires task and component scopes, yet both developer-pack and stack materialization resolve vibe-coder without those scopes; the developer-pack special-case grants scopes only to backend-developer.
  impact: The advertised user-facing express implementation agent is not operationally writable in the generated effective plan. In OpenCode, the renderer emits a blanket edit deny when no write path contains '.', while Codex/Claude receive a semantic plan with no write paths and only best-effort instructions. This undermines activation across the supported harnesses.
  potential_solution: Define and apply an explicit invocation-scope contract for vibe-coder before rendering or launching it. If the intended behavior is direct bounded implementation like the approved developer pack, pass the same bounded task/component scopes used for the implementation role through both dev-setup and stack materialization, with the scope visible in the resulting plan and native rules. Otherwise keep the artifact non-launchable and expose that state explicitly rather than activating it as an implementation agent.
  references:
  - libraries/agents/vibe-coder.md:16-23
  - src/harpia/agents/materialization.py:875-897
  - src/harpia/engine/use_cases/implement_stack.py:136-150
  - src/harpia/permissions/resolver.py:827-844
  - src/harpia/agents/materialization.py:426-447
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: SYS-SELECTIVE-002
  level: Medium
  position: 1
  summary: Agent discovery can report materialized while required skill artifacts are missing or drifted
  cause: list_agents validates inventory membership and exact renderer-owned agent bytes but never validates the native skill package files that the inventory and agent definition require.
  impact: The planner/adopter discovery phase can falsely tell the operator that an agent is materialized when its required skill files were deleted, replaced, or only partially written. Optional-agent decisions then rely on an inconsistent inventory/agent/skill state, and the result does not satisfy the promised factual distinction between materialized and not materialized.
  potential_solution: Make the discovery predicate use the same resolved skill plan and native package layout as materialization, then verify every required package file's existence, regular-file/symlink state, and expected bytes (or return a structured drift/missing status). Keep agent-definition status and skill-artifact status separate if preserving unowned skill files is intentional; do not collapse them to materialized=True.
  references:
  - src/harpia/engine/use_cases/list_agents.py:50-83
  - src/harpia/engine/use_cases/list_agents.py:86-159
  - src/harpia/engine/use_cases/materialize_agent.py:122-147
  - src/harpia/skills/materialization.py:168-204
  - .harpia/context/architecture.md:41-47
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): system-design-reviewer
- Task: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: a2dcf37fcd1146a5ba64266329a6c7064f0e809dd0c58004b92da131f4bf7219

## Finding High — SYS-SELECTIVE-001

- Level: High
- Position: 0
- Summary: Vibe-coder is materialized with an implementation profile but without usable write scope
- Cause: The new express_implementation profile requires task and component scopes, yet both developer-pack and stack materialization resolve vibe-coder without those scopes; the developer-pack special-case grants scopes only to backend-developer.
- Impact: The advertised user-facing express implementation agent is not operationally writable in the generated effective plan. In OpenCode, the renderer emits a blanket edit deny when no write path contains '.', while Codex/Claude receive a semantic plan with no write paths and only best-effort instructions. This undermines activation across the supported harnesses.
- Evidence: The vibe-coder contract says it handles bounded changes directly and plans/implements in one session. Its profile declares task/component requirements. plan_developer_profile_materialization supplies task_scope and component_scope only when agent_id == backend-developer; implement_stack resolves every selected agent, including the new base vibe-coder, without either scope. build_effective_permission_plan clears write_paths when either required scope is absent. The OpenCode renderer converts that empty scope into an edit deny.
- References:
  - libraries/agents/vibe-coder.md:16-23
  - src/harpia/agents/materialization.py:875-897
  - src/harpia/engine/use_cases/implement_stack.py:136-150
  - src/harpia/permissions/resolver.py:827-844
  - src/harpia/agents/materialization.py:426-447
- Violated criterion: Acceptance criterion 1: register and materialize vibe-coder as a user-facing agent with its own effective implementation/coordination permission profile; criterion 5: expose factual materialization without claiming a role is launchable merely because an artifact exists.
- Detail: This is a cross-boundary mismatch between the registry/profile contract, permission resolver, and both materialization entry paths. The registry correctly identifies vibe-coder as user-facing with express_implementation, but the effective plan generated for its native artifact is scope-empty because the materializers do not provide the required task/component boundaries. The discrepancy is especially concrete for OpenCode: _opencode_permission_rules sees filesystem.write as allowed at the operation level but sees no '.' in write_paths and therefore emits an edit '*' deny. For Codex and Claude, the native format cannot enforce the path, but the semantic plan still reports no writable paths. The implementation therefore presents a materialized express agent whose actual authority does not match its mission; any later invocation would need an unrecorded scope-injection mechanism that this task does not provide.
- Potential solution: Define and apply an explicit invocation-scope contract for vibe-coder before rendering or launching it. If the intended behavior is direct bounded implementation like the approved developer pack, pass the same bounded task/component scopes used for the implementation role through both dev-setup and stack materialization, with the scope visible in the resulting plan and native rules. Otherwise keep the artifact non-launchable and expose that state explicitly rather than activating it as an implementation agent.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 265.3732649923768
- Token usage: input: 2429; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.76; margin=0.59; probabilities: aligned=0.76, inconsistent=0.05, insufficient=0.17, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.92; probabilities: conflict=0.03, outside=0.02, unclear=0.0, within=0.95
  - reachability: choice=unreachable; dominant_probability=0.46; margin=0.09; probabilities: evidence_missing=0.11, reachable=0.37, unclear=0.06, unreachable=0.46
  - solution_proportionality: choice=proportionate; dominant_probability=0.78; margin=0.62; probabilities: defensive_only=0.03, overengineering=0.02, proportionate=0.78, scope_expansion=0.16, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.84; margin=0.69; probabilities: aligned=0.84, mismatch=0.15, missing=0.01, unclear=0.0

## Finding Medium — SYS-SELECTIVE-002

- Level: Medium
- Position: 1
- Summary: Agent discovery can report materialized while required skill artifacts are missing or drifted
- Cause: list_agents validates inventory membership and exact renderer-owned agent bytes but never validates the native skill package files that the inventory and agent definition require.
- Impact: The planner/adopter discovery phase can falsely tell the operator that an agent is materialized when its required skill files were deleted, replaced, or only partially written. Optional-agent decisions then rely on an inconsistent inventory/agent/skill state, and the result does not satisfy the promised factual distinction between materialized and not materialized.
- Evidence: The agent materialization flow writes both the native agent definition and resolved skill files, and the project inventory stores all resolved skill IDs. However, _matches_materialized_definition checks only the inventory entry, resolved skill IDs, and exact native agent bytes; it has no check against the native skill roots. plan_skill_materialization treats any existing skill target as preserved without checking its bytes, so a modified skill file can coexist with a matching agent definition and inventory while list_agents returns materialized=True.
- References:
  - src/harpia/engine/use_cases/list_agents.py:50-83
  - src/harpia/engine/use_cases/list_agents.py:86-159
  - src/harpia/engine/use_cases/materialize_agent.py:122-147
  - src/harpia/skills/materialization.py:168-204
  - .harpia/context/architecture.md:41-47
- Violated criterion: Acceptance criterion 5: expose enough factual project state to distinguish materialized from not materialized without claiming a role is launchable merely because a file or inventory entry exists.
- Detail: The status predicate is incomplete across the ownership boundary. Agent materialization is defined by this flow as a combined native agent artifact, native skill artifacts, and project inventory, but discovery reduces it to inventory plus one exact agent definition. It does not inspect each resolved skill package at the harness-specific destination (.opencode/skills, .agents/skills, or .claude/skills), nor distinguish missing, partial, modified, or preserved-unowned skill files. Because the skill writer intentionally preserves existing targets without byte verification, a stale or operator-owned skill can be recorded in inventory and still be presented as a fully materialized agent. This is a factual-state error rather than a mere presentation detail because planner/adopter uses the discovery result to decide which optional additions remain.
- Potential solution: Make the discovery predicate use the same resolved skill plan and native package layout as materialization, then verify every required package file's existence, regular-file/symlink state, and expected bytes (or return a structured drift/missing status). Keep agent-definition status and skill-artifact status separate if preserving unowned skill files is intentional; do not collapse them to materialized=True.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 289.49680100777186
- Token usage: input: 2358; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.74; probabilities: aligned=0.86, inconsistent=0.01, insufficient=0.12, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.66; probabilities: evidence_missing=0.13, reachable=0.79, unclear=0.05, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.86; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.92, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
