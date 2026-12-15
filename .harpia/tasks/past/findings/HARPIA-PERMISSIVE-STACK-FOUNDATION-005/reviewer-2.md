---
participant_id: reviewer-2
task_id: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 81b4e918429a9e6a75e108eb550d3617b71283a1bdddfcce61e6ab2475bc6208
findings:
- id: R2-005-MCP-SCHEMA-001
  level: Medium
  position: 0
  summary: Published implement_stack MCP contract remains on the superseded input shape
  cause: The live Harpia MCP tool catalog still publishes implement_stack with the legacy singular backend_language/runtime/framework/frontend_rendering_mode/primary_database/auxiliary_store parameters (and primary_database_model), while the delivered server source and translator require technology_ids plus component_agent_ids.
  impact: MCP clients discover and call a contract that cannot express the approved explicit component-agent and multi-technology plan. Calls following the published schema cannot reach the new translator contract, so the phase-4 MCP integration is unavailable or rejects valid new requests at the protocol boundary.
  potential_solution: Refresh/restart the Harpia MCP service or regenerate its published tool schemas from the frozen source, then verify live discovery for implement_stack and decide_stack against the source-backed FastMCP schemas. If the live service was intentionally outside this repository instance, document that boundary and independently verify the exact instance used by clients before promotion.
  references:
  - src/harpia/adapters/mcp/server.py:1031
  - src/harpia/adapters/mcp/contracts.py:25
  - src/harpia/adapters/mcp/translator.py:129
  - tests/test_stack_integration_phase4.py:51
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 81b4e918429a9e6a75e108eb550d3617b71283a1bdddfcce61e6ab2475bc6208

## Finding Medium — R2-005-MCP-SCHEMA-001

- Level: Medium
- Position: 0
- Summary: Published implement_stack MCP contract remains on the superseded input shape
- Cause: The live Harpia MCP tool catalog still publishes implement_stack with the legacy singular backend_language/runtime/framework/frontend_rendering_mode/primary_database/auxiliary_store parameters (and primary_database_model), while the delivered server source and translator require technology_ids plus component_agent_ids.
- Impact: MCP clients discover and call a contract that cannot express the approved explicit component-agent and multi-technology plan. Calls following the published schema cannot reach the new translator contract, so the phase-4 MCP integration is unavailable or rejects valid new requests at the protocol boundary.
- Evidence: Code inspection found src/harpia/adapters/mcp/server.py:1031-1047 and src/harpia/adapters/mcp/contracts.py:25-31 defining the new required arrays. Independent live MCP tool discovery in this review returned implement_stack with the old optional singular fields, including primary_database_model, and no technology_ids/component_agent_ids. The same discovery describes decide_stack as returning an empty schema despite the added closed output schema in server.py.
- References:
  - src/harpia/adapters/mcp/server.py:1031
  - src/harpia/adapters/mcp/contracts.py:25
  - src/harpia/adapters/mcp/translator.py:129
  - tests/test_stack_integration_phase4.py:51
- Violated criterion: Task acceptance requires published MCP schemas, translators, and engine contracts to agree, and phase 4 must align the published contracts with the flexible approved plan and explicit selected agents (current.md lines 42-46 and 145).
- Detail: The source tree's implementation is internally changed to the flexible contract: the server function accepts directory, technology_ids, and component_agent_ids; the translator validates those arrays and constructs ApprovedStackPlan(technology_ids=...) plus the selected component IDs; and the focused integration test asserts those properties in the source-backed FastMCP schema. However, the live Harpia MCP catalog used for tool discovery still exposes the superseded signature. This is not merely a documentation mismatch: MCP clients use the published schema to form requests, so a client following discovery cannot send the new required fields and a client using the old fields cannot satisfy the new server function. The discrepancy also affects decide_stack's published output description/schema according to the same live discovery. I did not run repository suites, per the task restriction; the architect's recorded full suite pass is accepted as prior evidence and this observation is supplemental live-contract evidence.
- Potential solution: Refresh/restart the Harpia MCP service or regenerate its published tool schemas from the frozen source, then verify live discovery for implement_stack and decide_stack against the source-backed FastMCP schemas. If the live service was intentionally outside this repository instance, document that boundary and independently verify the exact instance used by clients before promotion.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 238.66669299604837
- Token usage: input: 2030; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.83; margin=0.73; probabilities: aligned=0.83, inconsistent=0.06, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.44; margin=0.06; probabilities: evidence_missing=0.14, reachable=0.44, unclear=0.04, unreachable=0.38
  - solution_proportionality: choice=proportionate; dominant_probability=0.92; margin=0.88; probabilities: defensive_only=0.04, overengineering=0.0, proportionate=0.92, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0
