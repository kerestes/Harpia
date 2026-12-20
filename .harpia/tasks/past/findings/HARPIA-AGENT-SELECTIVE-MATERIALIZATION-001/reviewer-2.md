---
participant_id: reviewer-2
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: c17cfef6a34eee5301cc4e9285473aa23982c1fdec342e2ecfcc4c67790bdd53
findings:
- id: REV2-AGENT-MAT-001
  level: Medium
  position: 0
  summary: Additive materialization reports success despite conflicting or incomplete required skill files
  cause: materialize_agent delegates required-skill planning to plan_skill_materialization, whose default behavior treats every existing skill target as preserved without comparing its bytes or proving the complete package is present. The use case then returns materialized=true and records the agent inventory, while list_agents decides materialized status from the inventory and exact agent-definition bytes only.
  impact: An operator-owned or truncated native skill file can remain in place while the new agent and inventory claim the agent is materialized. Subsequent discovery reports materialized=true, so the caller cannot distinguish a fully usable materialization from a native-file conflict or missing required skill and may launch an agent against arbitrary instructions.
  potential_solution: Before committing the inventory, compare every existing required skill target with the canonical package bytes (including all package files), and either fail with a sanitized conflict without changing the inventory or return an explicit incomplete/not-materialized result. Extend discovery to verify the same package/file set. Preserve unrelated native files, but do not classify a conflicting required skill as completed.
  references:
  - src/harpia/engine/use_cases/materialize_agent.py:122
  - src/harpia/engine/use_cases/materialize_agent.py:149
  - src/harpia/skills/materialization.py:175
  - src/harpia/skills/materialization.py:195
  - src/harpia/engine/use_cases/list_agents.py:97
  - src/harpia/engine/use_cases/list_agents.py:143
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: c17cfef6a34eee5301cc4e9285473aa23982c1fdec342e2ecfcc4c67790bdd53

## Finding Medium — REV2-AGENT-MAT-001

- Level: Medium
- Position: 0
- Summary: Additive materialization reports success despite conflicting or incomplete required skill files
- Cause: materialize_agent delegates required-skill planning to plan_skill_materialization, whose default behavior treats every existing skill target as preserved without comparing its bytes or proving the complete package is present. The use case then returns materialized=true and records the agent inventory, while list_agents decides materialized status from the inventory and exact agent-definition bytes only.
- Impact: An operator-owned or truncated native skill file can remain in place while the new agent and inventory claim the agent is materialized. Subsequent discovery reports materialized=true, so the caller cannot distinguish a fully usable materialization from a native-file conflict or missing required skill and may launch an agent against arbitrary instructions.
- Evidence: materialize_agent unconditionally adds skills.files/preserved and writes the inventory before returning success (src/harpia/engine/use_cases/materialize_agent.py:122-164). plan_skill_materialization preserves any existing target without content validation (src/harpia/skills/materialization.py:175-204). Discovery validates only the agent inventory, resolved skill IDs, and rendered agent definition bytes; it never validates native skill package bytes (src/harpia/engine/use_cases/list_agents.py:97-159).
- References:
  - src/harpia/engine/use_cases/materialize_agent.py:122
  - src/harpia/engine/use_cases/materialize_agent.py:149
  - src/harpia/skills/materialization.py:175
  - src/harpia/skills/materialization.py:195
  - src/harpia/engine/use_cases/list_agents.py:97
  - src/harpia/engine/use_cases/list_agents.py:143
- Violated criterion: Acceptance criterion 5: materialization must expose factual state that distinguishes materialized from not materialized, with safe conflict handling and deterministic results; criterion 3 also requires preserving unrelated files without silently treating conflicting materialization inputs as complete.
- Detail: The agent definition's required-skill list is not itself proof that the native skill resources exist or match the canonical package. On an existing project, create one required native skill path with arbitrary bytes (or only a partial package), then call materialize_agent for an agent whose role requires it. The skill planner classifies that path as preserved, the writer can create the agent definition and project inventory, and the result says materialized=true. A later list_agents call repeats the same conclusion because it only compares the rendered agent file and inventory; it does not inspect the skill targets. Refusing to overwrite an operator-owned skill is reasonable, but that refusal must be surfaced as a conflict/not-materialized state rather than silently becoming a successful materialization. The current behavior leaves a restartable project with an agent whose referenced instructions may be missing or operator-controlled while the public factual status says ready.
- Potential solution: Before committing the inventory, compare every existing required skill target with the canonical package bytes (including all package files), and either fail with a sanitized conflict without changing the inventory or return an explicit incomplete/not-materialized result. Extend discovery to verify the same package/file set. Preserve unrelated native files, but do not classify a conflicting required skill as completed.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 271.81834599468857
- Token usage: input: 2490; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, inconsistent=0.01, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.63; probabilities: evidence_missing=0.15, reachable=0.78, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.87; margin=0.78; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.87, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
