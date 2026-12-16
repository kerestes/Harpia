---
participant_id: mcp-protocol-reviewer
task_id: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 981c19d30b4dde238ea294255c423c9651cff44fd3407a29bc56813f5996c55d
findings:
- id: MCP-DEPENDENCY-ALTERNATIVES-001
  level: Medium
  position: 0
  summary: MCP hides declared dependency alternatives from callers.
  cause: The implement_stack adapter converts every engine ValueError into the same generic ToolError, discarding the graph-derived alternatives.
  impact: A planner cannot obtain the required language alternatives for a selected framework or runtime from the validation failure, preventing informed correction and confirmation via the published MCP contract.
  potential_solution: Translate a dedicated typed dependency failure into a sanitized structured result or stable protocol error containing only validated dependency type, selected canonical ID, and declared canonical alternative IDs; add actual MCP coverage for a synthetic graph with multiple alternatives and pre-write failure.
  references:
  - src/harpia/skills/planning.py:212
  - src/harpia/adapters/mcp/server.py:1053
  - tests/test_flexible_stack_phase2.py:45
  - tests/test_stack_integration_phase4.py:222
  - docs/mcp-interface.md:102
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: MCP-STACK-INPUT-SCHEMA-002
  level: Low
  position: 1
  summary: The published implement_stack schema accepts an empty technology array that the operation rejects.
  cause: The MCP tool annotation declares list[str] without a minimum size, while ApprovedStackPlan requires at least one technology.
  impact: Schema-driven clients can construct a valid-by-schema request that fails at invocation, contrary to the documented nonempty plan contract.
  potential_solution: 'Publish minItems: 1 for technology_ids using an appropriately constrained MCP input type, and assert the published constraint and pre-dispatch failure in protocol-focused tests.'
  references:
  - src/harpia/adapters/mcp/server.py:1029
  - src/harpia/adapters/mcp/translator.py:145
  - src/harpia/skills/models.py:248
  - docs/mcp-interface.md:117
  - tests/test_stack_integration_phase4.py:50
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): mcp-protocol-reviewer
- Task: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 981c19d30b4dde238ea294255c423c9651cff44fd3407a29bc56813f5996c55d

## Finding Medium — MCP-DEPENDENCY-ALTERNATIVES-001

- Level: Medium
- Position: 0
- Summary: MCP hides declared dependency alternatives from callers.
- Cause: The implement_stack adapter converts every engine ValueError into the same generic ToolError, discarding the graph-derived alternatives.
- Impact: A planner cannot obtain the required language alternatives for a selected framework or runtime from the validation failure, preventing informed correction and confirmation via the published MCP contract.
- Evidence: The resolver constructs an ApprovedStackPlanError naming the framework or runtime and all graph alternatives; the synthetic alternative test asserts both java and example-language only at the Python resolver boundary. The actual MCP lifecycle test instead expects the generic 'Unable to implement the supplied stack' for spring-boot alone. The catalog MCP result exposes id/label pairs, not relationships.
- References:
  - src/harpia/skills/planning.py:212
  - src/harpia/adapters/mcp/server.py:1053
  - tests/test_flexible_stack_phase2.py:45
  - tests/test_stack_integration_phase4.py:222
  - docs/mcp-interface.md:102
- Violated criterion: Task objective and phase 2: expose declared framework-language alternatives without automatically choosing; MCP published schemas, translators and engine contracts must agree.
- Detail: The shared resolver computes the correct graph alternatives and fails before writes, but ApprovedStackPlanError is a ValueError and the MCP adapter replaces it with a fixed message. Neither list_stack_catalog's id/label-only result nor the individual check_stack_compatibility lookup publishes graph edges. Consequently an MCP client submitting spring-boot without a linked language cannot retrieve the required java alternative from this failure, and synthetic future multi-language alternatives are likewise invisible. The focused alternative assertion is engine-only; the in-memory MCP test explicitly verifies the sanitized generic failure, not the alternatives. This is not a request to echo arbitrary exception text: the alternatives are validated catalog identifiers and should be presented via a bounded typed protocol contract.
- Potential solution: Translate a dedicated typed dependency failure into a sanitized structured result or stable protocol error containing only validated dependency type, selected canonical ID, and declared canonical alternative IDs; add actual MCP coverage for a synthetic graph with multiple alternatives and pre-write failure.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 299.5423239990487
- Token usage: input: 1834; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, inconsistent=0.01, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.82; margin=0.72; probabilities: evidence_missing=0.1, reachable=0.82, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, mismatch=0.02, missing=0.01, unclear=0.0

## Finding Low — MCP-STACK-INPUT-SCHEMA-002

- Level: Low
- Position: 1
- Summary: The published implement_stack schema accepts an empty technology array that the operation rejects.
- Cause: The MCP tool annotation declares list[str] without a minimum size, while ApprovedStackPlan requires at least one technology.
- Impact: Schema-driven clients can construct a valid-by-schema request that fails at invocation, contrary to the documented nonempty plan contract.
- Evidence: A supplemental in-memory FastMCP list_tools call returned technology_ids as {'type':'array','items':{'type':'string'}} without minItems; calling with [] returned 'Invalid implement_stack arguments'. ApprovedStackPlan sets Field(min_length=1), and the interface documentation requires a nonempty array.
- References:
  - src/harpia/adapters/mcp/server.py:1029
  - src/harpia/adapters/mcp/translator.py:145
  - src/harpia/skills/models.py:248
  - docs/mcp-interface.md:117
  - tests/test_stack_integration_phase4.py:50
- Violated criterion: MCP published schemas, translators and engine contracts must agree.
- Detail: The generated wire schema marks technology_ids required but omits minItems, so [] is valid according to the advertised JSON Schema even though constructing the shared ApprovedStackPlan rejects it before dispatch. The integration schema test checks field presence and required names, not array cardinality. Empty component_agent_ids is a separate permitted selection and is not implicated.
- Potential solution: Publish minItems: 1 for technology_ids using an appropriately constrained MCP input type, and assert the published constraint and pre-dispatch failure in protocol-focused tests.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 273.3620209983201
- Token usage: input: 1648; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.83; probabilities: aligned=0.9, inconsistent=0.03, insufficient=0.07, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.76; probabilities: evidence_missing=0.09, reachable=0.85, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, mismatch=0.04, missing=0.02, unclear=0.0
