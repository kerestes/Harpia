---
participant_id: qa-regression-reviewer
task_id: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: ea766a4dd25852b2cefe98b4bbd2f3439e39e696da983befc58226f8211b3f30
findings:
- id: QA-STACK-001
  level: Medium
  position: 0
  summary: MCP hides declared framework dependency alternatives
  cause: The MCP adapter converts all implementation ValueErrors into the same generic ToolError, including the dependency error containing declared language alternatives.
  impact: The planner and user cannot learn from the failed public operation which language satisfies a selected framework, preventing the required informed correction without guessing or inspecting internal catalog data.
  potential_solution: Expose a sanitized structured dependency diagnostic carrying the framework ID and declared alternative IDs through the MCP boundary; add a public-boundary synthetic multi-alternative test asserting the returned alternatives, no automatic choice, and unchanged project state.
  references:
  - src/harpia/skills/planning.py:213
  - src/harpia/adapters/mcp/server.py:1054
  - tests/test_stack_integration_phase4.py:222
  - .harpia/tasks/current.md:40
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: ea766a4dd25852b2cefe98b4bbd2f3439e39e696da983befc58226f8211b3f30

## Finding Medium — QA-STACK-001

- Level: Medium
- Position: 0
- Summary: MCP hides declared framework dependency alternatives
- Cause: The MCP adapter converts all implementation ValueErrors into the same generic ToolError, including the dependency error containing declared language alternatives.
- Impact: The planner and user cannot learn from the failed public operation which language satisfies a selected framework, preventing the required informed correction without guessing or inspecting internal catalog data.
- Evidence: resolve_approved_stack_plan constructs an error listing available alternatives for an unsatisfied framework, but implement_stack catches ValueError and returns only 'Unable to implement the supplied stack'. The actual MCP lifecycle regression test explicitly expects that generic message for spring-boot without a language instead of asserting alternatives.
- References:
  - src/harpia/skills/planning.py:213
  - src/harpia/adapters/mcp/server.py:1054
  - tests/test_stack_integration_phase4.py:222
  - .harpia/tasks/current.md:40
- Violated criterion: Expose declared framework-to-language alternatives without automatically choosing, and fail before writes for unsatisfied dependencies; MCP and engine contracts must agree.
- Detail: For technology_ids=['spring-boot'] the engine identifies the missing implemented_under relation and computes the declared alternatives in its exception, but the only public MCP response discards them. The integration test demonstrates pre-write rejection yet locks in a message incapable of proving the alternatives are observable. The same issue applies to synthetic multi-language relationships, where providing the alternatives without choosing one is particularly important. This does not question the tested no-write behavior.
- Potential solution: Expose a sanitized structured dependency diagnostic carrying the framework ID and declared alternative IDs through the MCP boundary; add a public-boundary synthetic multi-alternative test asserting the returned alternatives, no automatic choice, and unchanged project state.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 318.72549000399886
- Token usage: input: 1675; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.87; margin=0.8; probabilities: aligned=0.87, inconsistent=0.05, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.65; probabilities: evidence_missing=0.14, reachable=0.79, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0
