---
participant_id: mcp-protocol-reviewer
task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 7a8f97f7936057cf11ffef9e5795dd5dd6ee2d50ad6e472bd884d70d59ca19db
findings:
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-001
  level: Low
  position: 0
  summary: check_stack_compatibility validation errors for non-category arguments are misreported as category errors
  cause: The MCP validation middleware unconditionally maps every FastMCPValidationError for check_stack_compatibility to a category message, without checking whether the failing field was category or name (or an unexpected argument).
  impact: A caller who omits name, sends a non-string name, or sends an extra argument is told the category is invalid and that it must be one of the five values, sending remediation in the wrong direction. The error remains sanitized and stable (no echoed values), so impact is limited to misleading diagnostics on an already-rejected read-only call.
  potential_solution: In _ValidationErrorBoundary, apply the category-enumerating message only when the validation failure concerns the category field (e.g. inspect the framework error locations/types if reliably available, or fall back to checking the raw arguments), and use the generic 'Invalid check_stack_compatibility arguments' for missing/wrongly-typed name and unexpected arguments. Add wire tests for missing name, non-string name, and extra argument asserting the message does not attribute the failure to category and echoes no supplied value, while keeping the existing invalid-category enumeration test.
  references:
  - src/harpia/adapters/mcp/server.py:124
  - src/harpia/adapters/mcp/server.py:126
  - tests/test_mcp_check_stack_compatibility.py:65
  - tests/test_mcp_check_stack_compatibility.py:97
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-002
  level: Low
  position: 1
  summary: implement_stack frontend_rendering_mode is not declared as the closed three-value enum in the MCP input schema
  cause: The closed RenderingMode literal exists only in the engine plan model (skills/models.py:14,169); the MCP server parameter (server.py:837) and the adapter contract (contracts.py:32) remain str|None, and the translator (translator.py:135-144) rejects anything outside the three values at runtime without the schema or error message ever naming them.
  impact: MCP hosts discover tool inputs from the declared input schema (and docstring/error text). Here the schema admits any string, the docstring (server.py:842-849) does not list the rendering-mode values, and an invalid value yields only 'Invalid implement_stack arguments', so a well-behaved host cannot learn the three accepted values from the protocol surface and must guess or read Harpia source. Runtime enforcement is correct and rejection happens before plan construction/dispatch (no writes), bounding impact to contract discoverability.
  potential_solution: Type the MCP boundary parameter and/or ImplementStackInput.frontend_rendering_mode as RenderingMode (keeping the translator check as defense for direct callers), so FastMCP publishes the three-value enum in the input schema; alternatively/additionally list the accepted values in the tool docstring and in the invalid-argument message path for this field. Add a wire/schema test asserting the published enum equals {server-rendered, client-rendered, hybrid} and that an invalid value is still rejected sanitized and pre-dispatch.
  references:
  - src/harpia/adapters/mcp/server.py:837
  - src/harpia/adapters/mcp/contracts.py:32
  - src/harpia/adapters/mcp/translator.py:135
  - src/harpia/skills/models.py:14
  - src/harpia/skills/models.py:169
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-003
  level: Informational
  position: 2
  summary: Five-category facade list is still hard-coded in several MCP schema/message literals instead of flowing from the single catalog constant
  cause: COMPATIBILITY_CATEGORIES is defined once in catalog/models.py:41-47 and reused by the translator, but server.py repeats literal copies for the list output schema properties, its required list, the check output enum, and the validation message, and engine/requests.py repeats it in the request error message.
  impact: 'No current mismatch: runtime schemas were verified to publish exactly the five categories in facade order and tests pin the values. The risk is future drift — a category added to the catalog constant would silently update the check input enum (generated from the Literal) and translator membership while the hard-coded output schemas/messages and the list required/properties copies could diverge from each other and from the engine.'
  potential_solution: Build the list/check output schemas and both category messages from COMPATIBILITY_CATEGORIES (imported from harpia.catalog.models or via the engine re-export) instead of literal copies — e.g. properties from the tuple, required=list(COMPATIBILITY_CATEGORIES), enum=list(COMPATIBILITY_CATEGORIES), and messages via ', '.join(COMPATIBILITY_CATEGORIES) — keeping the existing schema tests as regression pins.
  references:
  - src/harpia/catalog/models.py:40
  - src/harpia/catalog/models.py:41
  - src/harpia/adapters/mcp/server.py:198
  - src/harpia/adapters/mcp/server.py:206
  - src/harpia/adapters/mcp/server.py:225
  - src/harpia/adapters/mcp/server.py:128
  - src/harpia/engine/requests.py:145
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): mcp-protocol-reviewer
- Task: HARPIA-CATALOG-GRAPH-MIGRATION-003
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 7a8f97f7936057cf11ffef9e5795dd5dd6ee2d50ad6e472bd884d70d59ca19db

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-001

- Level: Low
- Position: 0
- Summary: check_stack_compatibility validation errors for non-category arguments are misreported as category errors
- Cause: The MCP validation middleware unconditionally maps every FastMCPValidationError for check_stack_compatibility to a category message, without checking whether the failing field was category or name (or an unexpected argument).
- Impact: A caller who omits name, sends a non-string name, or sends an extra argument is told the category is invalid and that it must be one of the five values, sending remediation in the wrong direction. The error remains sanitized and stable (no echoed values), so impact is limited to misleading diagnostics on an already-rejected read-only call.
- Evidence: src/harpia/adapters/mcp/server.py:124-131 catches FastMCPValidationError and, for name==check_stack_compatibility, always raises the category-enumerating ToolError. Independent in-memory wire checks (custom script in /tmp/opencode/HARPIA-CATALOG-GRAPH-MIGRATION-003/mcp_check_errors.py) showed missing name, integer name, null name, list name, extra argument, and missing category all returned the identical 'category must be one of language, framework, database, auxiliary_store, frontend_technology' message, while a genuinely invalid category correctly returned it and blank-name (which passes framework validation and fails in the translator) returned the generic message. Existing tests pin only the category case and a startswith sanitization check (tests/test_mcp_check_stack_compatibility.py:65-75,97-109), so the misattribution is untested. This branch logic pre-dates the card; the diff updated the enumerated list in this exact message (server.py:126-131) and check error/message behavior is in this gate's scope.
- References:
  - src/harpia/adapters/mcp/server.py:124
  - src/harpia/adapters/mcp/server.py:126
  - tests/test_mcp_check_stack_compatibility.py:65
  - tests/test_mcp_check_stack_compatibility.py:97
- Violated criterion: Task MCP bullet: category enum/message lists the five facade categories everywhere — the message is accurate only for category failures; gate focus: protocol error boundaries mapped to stable sanitized protocol errors (stability and sanitization hold, accuracy does not for name/extra-argument failures).
- Detail: Trace: check_stack_compatibility(category: CompatibilityCategory, name: str) at server.py:804-808 declares a Literal category, so FastMCP framework validation rejects bad category, missing arguments, wrongly typed name, and unexpected arguments alike as FastMCPValidationError before the translator (translator.py:62-77) ever runs. The middleware at server.py:124-131 intercepts all of those for this tool name and substitutes the category sentence for every one. Consequently, in a supplemental in-memory Client(server.mcp) run: {category:language} with no name, {category:language,name:12345}, {name:null}, and {category:language,name:python,bogus:...} each produced 'Invalid check_stack_compatibility arguments: category must be one of language, framework, database, auxiliary_store, frontend_technology', even when the supplied category was valid. No values were echoed and no dispatch or side effect occurred, which bounds severity to Low. The separate translator path for a blank string name correctly yields the generic 'Invalid check_stack_compatibility arguments' (server.py:814-815), making the two invalid-name outcomes inconsistent.
- Potential solution: In _ValidationErrorBoundary, apply the category-enumerating message only when the validation failure concerns the category field (e.g. inspect the framework error locations/types if reliably available, or fall back to checking the raw arguments), and use the generic 'Invalid check_stack_compatibility arguments' for missing/wrongly-typed name and unexpected arguments. Add wire tests for missing name, non-string name, and extra argument asserting the message does not attribute the failure to category and echoes no supplied value, while keeping the existing invalid-category enumeration test.
- position: 0

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 301.2603829993168
- Token usage: input: 2367; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.05, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.9; margin=0.81; probabilities: conflict=0.01, outside=0.09, unclear=0.0, within=0.9
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.57; probabilities: evidence_missing=0.18, reachable=0.75, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.79; margin=0.67; probabilities: aligned=0.79, mismatch=0.12, missing=0.07, unclear=0.02

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-002

- Level: Low
- Position: 1
- Summary: implement_stack frontend_rendering_mode is not declared as the closed three-value enum in the MCP input schema
- Cause: The closed RenderingMode literal exists only in the engine plan model (skills/models.py:14,169); the MCP server parameter (server.py:837) and the adapter contract (contracts.py:32) remain str|None, and the translator (translator.py:135-144) rejects anything outside the three values at runtime without the schema or error message ever naming them.
- Impact: MCP hosts discover tool inputs from the declared input schema (and docstring/error text). Here the schema admits any string, the docstring (server.py:842-849) does not list the rendering-mode values, and an invalid value yields only 'Invalid implement_stack arguments', so a well-behaved host cannot learn the three accepted values from the protocol surface and must guess or read Harpia source. Runtime enforcement is correct and rejection happens before plan construction/dispatch (no writes), bounding impact to contract discoverability.
- Evidence: Supplemental in-memory tool listing showed implement_stack inputSchema frontend_rendering_mode = anyOf[{type:string},{type:null}] with no enum, while check_stack_compatibility category (typed CompatibilityCategory at server.py:806) publishes the five-value enum in its inputSchema. Wire calls with rendering modes 'ssr', uppercase 'HYBRID', integer, empty, and whitespace-padded strings were all rejected pre-dispatch with the generic sanitized message (translator direct checks also rejected int/bool/empty), and the three valid literals passed through to a correctly typed RenderingMode plan field — proving runtime behavior correct but declaration absent. Removed primary_database_model is correctly absent from the same schema, so the omission is specific to this field's declaration.
- References:
  - src/harpia/adapters/mcp/server.py:837
  - src/harpia/adapters/mcp/contracts.py:32
  - src/harpia/adapters/mcp/translator.py:135
  - src/harpia/skills/models.py:14
  - src/harpia/skills/models.py:169
- Violated criterion: Task Included/acceptance: frontend_rendering_mode accepts only server-rendered|client-rendered|hybrid, delivered at the MCP boundary in this card (round-2 translator validation); gate focus: declared input schemas must match translator/engine semantics (engine/MCP schema parity).
- Detail: Trace: server.py:837 declares frontend_rendering_mode: str|None, contracts.py:32 mirrors it, translator.py:135-144 hand-maps the three literals to RenderingMode and raises ValueError otherwise, skills/models.py:169 types the plan field as RenderingMode|None under strict config. Unlike the sibling closed vocabulary in the same server (category: CompatibilityCategory at server.py:806, which FastMCP renders as an enum and the middleware enumerates on failure), nothing in the advertised implement_stack schema, docstring, or invalid-argument error enumerates server-rendered/client-rendered/hybrid. The round-2 correction prescribed translator validation (task record PREVIEW-002), which fixes acceptance and mypy typing but leaves the published schema unconstrained. Verified no side effects: invalid modes raised before ApprovedStackPlan construction and before dispatcher.dispatch, and a stubbed-dispatch wire call with 'hybrid' produced a plan with all fields in their correct slots and no primary_database_model attribute.
- Potential solution: Type the MCP boundary parameter and/or ImplementStackInput.frontend_rendering_mode as RenderingMode (keeping the translator check as defense for direct callers), so FastMCP publishes the three-value enum in the input schema; alternatively/additionally list the accepted values in the tool docstring and in the invalid-argument message path for this field. Add a wire/schema test asserting the published enum equals {server-rendered, client-rendered, hybrid} and that an invalid value is still rejected sanitized and pre-dispatch.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 288.22843299712986
- Token usage: input: 2323; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.03, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.84; margin=0.71; probabilities: conflict=0.03, outside=0.13, unclear=0.0, within=0.84
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.69; probabilities: evidence_missing=0.12, reachable=0.81, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.9; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.94, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.73; margin=0.53; probabilities: aligned=0.73, mismatch=0.2, missing=0.05, unclear=0.02

## Finding Informational — HARPIA-CATALOG-GRAPH-MIGRATION-003-MCP-003

- Level: Informational
- Position: 2
- Summary: Five-category facade list is still hard-coded in several MCP schema/message literals instead of flowing from the single catalog constant
- Cause: COMPATIBILITY_CATEGORIES is defined once in catalog/models.py:41-47 and reused by the translator, but server.py repeats literal copies for the list output schema properties, its required list, the check output enum, and the validation message, and engine/requests.py repeats it in the request error message.
- Impact: No current mismatch: runtime schemas were verified to publish exactly the five categories in facade order and tests pin the values. The risk is future drift — a category added to the catalog constant would silently update the check input enum (generated from the Literal) and translator membership while the hard-coded output schemas/messages and the list required/properties copies could diverge from each other and from the engine.
- Evidence: catalog/models.py:44-47 declares COMPATIBILITY_CATEGORIES as the single source ('Single source for the five-value public facade', models.py:40); translator.py:69 consumes it. Literal duplicates remain at server.py:198-204 (list properties tuple), server.py:206-212 (list required, a second copy within the same schema), server.py:225-231 (check output enum), server.py:128-130 (middleware message), and engine/requests.py:150-153 (request error message). Supplemental in-memory listing confirmed all copies currently agree (five categories, frontend_technology last), and tests pin list required/output enum (tests/test_mcp_list_stack_catalog.py:64-92, tests/test_mcp_check_stack_compatibility.py:113-137), which is why this is Informational rather than a functional defect.
- References:
  - src/harpia/catalog/models.py:40
  - src/harpia/catalog/models.py:41
  - src/harpia/adapters/mcp/server.py:198
  - src/harpia/adapters/mcp/server.py:206
  - src/harpia/adapters/mcp/server.py:225
  - src/harpia/adapters/mcp/server.py:128
  - src/harpia/engine/requests.py:145
- Violated criterion: Task approved cuts: 'one source for category constants' and Included: 'Category constants live once in catalog/models.py (entity categories and the five-value public facade); engine/requests.py imports/re-exports.'
- Detail: The card correctly centralised the facade in catalog/models.py and re-exported it through engine/requests.py, and the translator plus the generated check input enum now consume that source. The remaining literal copies are in hand-written JSON-schema dicts and two human-readable messages. Within _LIST_STACK_CATALOG_OUTPUT_SCHEMA alone, the properties are generated from one literal tuple (server.py:198-204) while required is a separate literal list (server.py:206-212), so the two halves of a single schema can drift independently; the existing tests happen to pin both. Because published runtime behavior is correct today (verified live: list categories and both schemas expose language, framework, database, auxiliary_store, frontend_technology in order, with frontend_technology required and additionalProperties false at every level), this finding records only the maintainability/parity hazard against the card's one-source decision.
- Potential solution: Build the list/check output schemas and both category messages from COMPATIBILITY_CATEGORIES (imported from harpia.catalog.models or via the engine re-export) instead of literal copies — e.g. properties from the tuple, required=list(COMPATIBILITY_CATEGORIES), enum=list(COMPATIBILITY_CATEGORIES), and messages via ', '.join(COMPATIBILITY_CATEGORIES) — keeping the existing schema tests as regression pins.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 313.2546130073024
- Token usage: input: 2204; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.87; probabilities: aligned=0.92, inconsistent=0.05, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.76; margin=0.56; probabilities: conflict=0.03, outside=0.2, unclear=0.01, within=0.76
  - reachability: choice=reachable; dominant_probability=0.69; margin=0.5; probabilities: evidence_missing=0.19, reachable=0.69, unclear=0.06, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.83; margin=0.71; probabilities: defensive_only=0.03, overengineering=0.02, proportionate=0.83, scope_expansion=0.12, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.49; margin=0.26; probabilities: aligned=0.49, mismatch=0.21, missing=0.23, unclear=0.07
