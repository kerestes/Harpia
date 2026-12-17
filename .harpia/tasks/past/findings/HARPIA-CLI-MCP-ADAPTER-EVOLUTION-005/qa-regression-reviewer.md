---
participant_id: qa-regression-reviewer
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-005
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 30d904bab60bceb7ed2251c3cd6d8b2009ad5e152dbc796d7a5dbd62f9f41998
findings:
- id: qa-005-server-compat-seam
  level: Low
  position: 0
  summary: Retained server _decision_service/_dispatch_decision bindings are inert as tool patch seams
  cause: server.py imports the runtime function objects and re-exports them, but every domain tool captured _dispatch_decision from runtime directly and runtime._dispatch_decision resolves _decision_service in runtime globals, so rebinding those names on the server module cannot affect any tool call
  impact: No current test misuses the seam (verified by grep and the architect full-suite pass), so there is no present regression; latent risk is a future or neighboring test patching server._decision_service/server._dispatch_decision, silently exercising the real service (usually None) instead of its fake and passing or failing for the wrong reason
  potential_solution: In a follow-up (files are frozen for this card), migrate tests/test_mcp_decision_cache.py to import/patch harpia.adapters.mcp.runtime (and harpia.decider.runtime/harpia.engine.dispatcher directly), then remove _decision_service, _dispatch_decision, dispatcher and runtime from server.py __all__ so server.py is registration plus main only; alternatively document at server.py that the bindings exist solely for direct-call compatibility and are not tool patch seams. No runtime behavior change is needed.
  references:
  - src/harpia/adapters/mcp/server.py:16
  - src/harpia/adapters/mcp/server.py:23
  - src/harpia/adapters/mcp/runtime.py:75
  - src/harpia/adapters/mcp/runtime.py:86
  - tests/test_mcp_decision_cache.py:87
  - .harpia/tasks/current.md:76
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: qa-005-inventory-schema-scope
  level: Informational
  position: 1
  summary: Inventory test proves tool order and schema wiring, not pre/post schema-content identity by itself
  cause: For the 10 explicit-schema tools the test compares the served output_schema to the current owning-module constant (tests/test_mcp_inventory.py:42-65,81-84); after colocation the constant literal and its registration live in the same module, so an edit changing both together would still pass this test, and the 5 tools without explicit schemas (harpia_status, decide_stack, implement_stack, sign_task, select_gates) have no schema assertion in the inventory at all
  impact: For this card the preservation claim still holds on other evidence (see detail), but the promotion record must not claim the inventory test alone proves schemas are identical before and after; that proof rests on the verbatim-move diff and the focused payload/closed-schema tests exercised in the full suite
  potential_solution: No code change required for this card. In the promotion/verification summary, cite the verbatim-move diff (or AST comparison) and focused schema/payload tests alongside the inventory result rather than presenting inventory as standalone pre/post schema proof. If a future card wants mechanical pre/post schema-content proof, add a snapshot-hash or HEAD-comparison guard deliberately, recognizing that any such oracle necessarily encodes pre-move schema content the current task forbids copying as literals.
  references:
  - tests/test_mcp_inventory.py:42
  - tests/test_mcp_inventory.py:68
  - tests/test_mcp_inventory.py:76
  - src/harpia/adapters/mcp/findings.py:260
  - src/harpia/adapters/mcp/task_finalization.py:437
  - .harpia/tasks/current.md:159
  - .harpia/context/cli_mcp_adapter_evolution.md:120
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: qa-005-inventory-test-name
  level: Informational
  position: 2
  summary: Inventory schema test name still claims server constants after migration to owning modules
  cause: The migration updated EXPLICIT_SCHEMA_TOOLS to (module, attribute) pairs and the module docstring, but left the test function named test_mcp_explicit_output_schemas_match_server_constants
  impact: No assertion impact; a reader searching for server-constant coverage is misled about where the compared constants live, and the stale name weakens claim calibration for future maintainers
  potential_solution: Rename the test to e.g. test_mcp_explicit_output_schemas_match_owning_module_constants in a follow-up touch of test_mcp_inventory.py (files frozen for this card); update any external references to the old node id if present.
  references:
  - tests/test_mcp_inventory.py:77
  - tests/test_mcp_inventory.py:42
  - src/harpia/adapters/mcp/server.py:23
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-005
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 30d904bab60bceb7ed2251c3cd6d8b2009ad5e152dbc796d7a5dbd62f9f41998

## Finding Low — qa-005-server-compat-seam

- Level: Low
- Position: 0
- Summary: Retained server _decision_service/_dispatch_decision bindings are inert as tool patch seams
- Cause: server.py imports the runtime function objects and re-exports them, but every domain tool captured _dispatch_decision from runtime directly and runtime._dispatch_decision resolves _decision_service in runtime globals, so rebinding those names on the server module cannot affect any tool call
- Impact: No current test misuses the seam (verified by grep and the architect full-suite pass), so there is no present regression; latent risk is a future or neighboring test patching server._decision_service/server._dispatch_decision, silently exercising the real service (usually None) instead of its fake and passing or failing for the wrong reason
- Evidence: server.py:16 imports _decision_service/_dispatch_decision/mcp from .runtime and server.py:23-30 lists _decision_service, _dispatch_decision, dispatcher, runtime in __all__; runtime.py:86-87 _dispatch_decision calls dispatcher.dispatch(request, service=_decision_service()) resolved in runtime globals; domain modules import from .runtime (status_catalog.py:31, task_authoring.py:22, task_finalization.py:22, findings.py:42), never from server. Grep found no remaining setattr(server, _decision_service) — migrated tests patch mcp_runtime (test_mcp_review_findings.py:491, test_mcp_search_past_tasks.py:458, test_migration_chain.py:117). The untouched test_mcp_decision_cache.py:92-102 still calls mcp_server._dispatch_decision directly and patches mcp_server.runtime/mcp_server.dispatcher, which works only because those are the shared harpia.decider.runtime and harpia.engine.dispatcher module objects, not because server is the tool seam. All server.dispatcher.dispatch patches in untouched tests likewise work via the shared module object (domain modules use from harpia.engine import dispatcher), verified by reading imports in every new domain module.
- References:
  - src/harpia/adapters/mcp/server.py:16
  - src/harpia/adapters/mcp/server.py:23
  - src/harpia/adapters/mcp/runtime.py:75
  - src/harpia/adapters/mcp/runtime.py:86
  - tests/test_mcp_decision_cache.py:87
  - .harpia/tasks/current.md:76
- Violated criterion: server.py composition root only with dead interim facades removed (.harpia/tasks/current.md:76-79 and objective lines 8-12); architect recorded the retained bindings as a deviation subject to reviewer scrutiny (.harpia/tasks/current.md:289-292)
- Detail: Severity is Low because current evidence shows no active misuse: (1) no test patches server._decision_service/_dispatch_decision as a tool seam anymore; (2) migrated patches target harpia.adapters.mcp.runtime, whose _decision_service is looked up at call time by runtime._dispatch_decision, so participant/search/migration-chain fakes genuinely take effect; (3) untouched server.dispatcher.dispatch patches still take effect because dispatcher is the same harpia.engine.dispatcher module object imported by runtime and each domain module; (4) test_mcp_decide_stack.py status_catalog.result_payload patch is discriminating (if ineffective, no ToolError would be raised and the test would fail) and targets the globals where decide_stack resolves result_payload. The residual defect is purely the misleading retained seam: dispatcher/runtime re-exports work only for attribute patches on the shared module objects, while _decision_service/_dispatch_decision re-exports are dead for membership-rebinding patches on server. A reader reasonably expects at least uniform behavior across the four names in server.__all__.
- Potential solution: In a follow-up (files are frozen for this card), migrate tests/test_mcp_decision_cache.py to import/patch harpia.adapters.mcp.runtime (and harpia.decider.runtime/harpia.engine.dispatcher directly), then remove _decision_service, _dispatch_decision, dispatcher and runtime from server.py __all__ so server.py is registration plus main only; alternatively document at server.py that the bindings exist solely for direct-call compatibility and are not tool patch seams. No runtime behavior change is needed.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 473.4563700003491
- Token usage: input: 2494; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.66; margin=0.47; probabilities: conflict=0.19, outside=0.14, unclear=0.01, within=0.66
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.64; probabilities: evidence_missing=0.12, reachable=0.76, unclear=0.04, unreachable=0.08
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.63; margin=0.37; probabilities: defensive_only=0.1, overengineering=0.01, proportionate=0.26, scope_expansion=0.63, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.69; margin=0.46; probabilities: aligned=0.69, mismatch=0.23, missing=0.07, unclear=0.01

## Finding Informational — qa-005-inventory-schema-scope

- Level: Informational
- Position: 1
- Summary: Inventory test proves tool order and schema wiring, not pre/post schema-content identity by itself
- Cause: For the 10 explicit-schema tools the test compares the served output_schema to the current owning-module constant (tests/test_mcp_inventory.py:42-65,81-84); after colocation the constant literal and its registration live in the same module, so an edit changing both together would still pass this test, and the 5 tools without explicit schemas (harpia_status, decide_stack, implement_stack, sign_task, select_gates) have no schema assertion in the inventory at all
- Impact: For this card the preservation claim still holds on other evidence (see detail), but the promotion record must not claim the inventory test alone proves schemas are identical before and after; that proof rests on the verbatim-move diff and the focused payload/closed-schema tests exercised in the full suite
- Evidence: test_mcp_inventory.py:68-73 asserts the exact ordered 15 names via Client(server.mcp).list_tools() (strong on order/count/duplicates); test_mcp_inventory.py:76-84 asserts served_schema == getattr(owning_module, attribute) for only the 10 EXPLICIT_SCHEMA_TOOLS entries, using equality against the current constant, never a pre-move (HEAD) schema object. QA supplemental AST comparison (isolated /tmp script) compared every function/constant body in HEAD server.py/translator.py/schemas.py/findings_translator.py/runtime.py against the new modules: 59 names AST-identical (decorators stripped), the sole difference being _decision_service using the decider_runtime alias for the same harpia.decider.runtime module (runtime.py:14,79), plus the 7 new register_* functions. Focused closed-schema tests for review/resume/search import the owning constants directly and assert structure (e.g. test_mcp_review_findings.py schema-branch assertions, test_mcp_search_past_tasks.py closed-schema test), and tool payload tests run through the real FastMCP Client in the architect full suite (1455 passed, .harpia/tasks/current.md:293-297).
- References:
  - tests/test_mcp_inventory.py:42
  - tests/test_mcp_inventory.py:68
  - tests/test_mcp_inventory.py:76
  - src/harpia/adapters/mcp/findings.py:260
  - src/harpia/adapters/mcp/task_finalization.py:437
  - .harpia/tasks/current.md:159
  - .harpia/context/cli_mcp_adapter_evolution.md:120
- Violated criterion: Evidence calibration for the acceptance criterion 'same 15 tools in the same order with equal output schemas' (.harpia/tasks/current.md:159-161) and the design-record preservation rule 'each tool's declared output schema equals the pre-move schema object' (.harpia/context/cli_mcp_adapter_evolution.md:120-122): the inventory implements the task-approved owning-module comparison, which proves wiring, while pre/post equality is proved by the verbatim diff, not by this test alone
- Detail: This is an evidence-scope limitation, not a delivery defect: the task explicitly prescribes comparing to the owning module after migration and never a copied literal (.harpia/tasks/current.md:159-161), and the implementer followed it exactly (docstring test_mcp_inventory.py:1-7 accurately describes the method). Order and count are genuinely discriminating (any missing, duplicated, renamed or reordered registration breaks the exact tuple assertion, including the tasks/findings interleaving produced by register order in server.py:32-38). Schema wiring is also discriminating for registration mistakes (wrong constant passed to mcp.tool(output_schema=...) in a register_* function, e.g. findings.py:260-265 or task_finalization.py:437-439, would mismatch the served schema). What the test structurally cannot detect is a simultaneous change to the schema literal and its registration, or drift in the 5 generated schemas; both are mitigated for this card by the AST-verbatim verification above, focused Client payload tests, and the full 1455-test suite. The relocated review_findings_payload (translator.py to findings_translator.py) was AST-identical, and the _REVIEW_FINDINGS_OUTPUT_SCHEMA anyOf mutation statement moved intact to findings_schemas.py:151-181.
- Potential solution: No code change required for this card. In the promotion/verification summary, cite the verbatim-move diff (or AST comparison) and focused schema/payload tests alongside the inventory result rather than presenting inventory as standalone pre/post schema proof. If a future card wants mechanical pre/post schema-content proof, add a snapshot-hash or HEAD-comparison guard deliberately, recognizing that any such oracle necessarily encodes pre-move schema content the current task forbids copying as literals.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none

## Finding Informational — qa-005-inventory-test-name

- Level: Informational
- Position: 2
- Summary: Inventory schema test name still claims server constants after migration to owning modules
- Cause: The migration updated EXPLICIT_SCHEMA_TOOLS to (module, attribute) pairs and the module docstring, but left the test function named test_mcp_explicit_output_schemas_match_server_constants
- Impact: No assertion impact; a reader searching for server-constant coverage is misled about where the compared constants live, and the stale name weakens claim calibration for future maintainers
- Evidence: tests/test_mcp_inventory.py:77 def test_mcp_explicit_output_schemas_match_server_constants() while tests/test_mcp_inventory.py:42-65 maps each tool to its owning module (status_catalog, worktree, findings_schemas, task_finalization, skills) and tests/test_mcp_inventory.py:81-84 compares against getattr(module, attribute_name); there are no schema constants on harpia.adapters.mcp.server anymore (server.py:23-30 __all__ contains no schema names)
- References:
  - tests/test_mcp_inventory.py:77
  - tests/test_mcp_inventory.py:42
  - src/harpia/adapters/mcp/server.py:23
- Violated criterion: Acceptance criterion that the comparison target is the owning module after migration (.harpia/tasks/current.md:159-161), reflected accurately in the test docstring (test_mcp_inventory.py:3-7) but not in the test name
- Detail: Pure naming/calibration nit discovered while mapping each criterion to its evidence. The assertions themselves are correct and unchanged in strength apart from the comparison target location; all other migrated test diffs (test_mcp_decide_stack.py, test_mcp_resume_findings.py, test_mcp_review_findings.py, test_mcp_search_past_tasks.py, test_mcp_server.py, test_migration_chain.py, test_review_findings.py, test_reviewer_model_resolution.py, test_worktree_preparation.py) change only import or monkeypatch targets with no assertion removed or weakened, which QA verified hunk by hunk in git diff HEAD -- tests/.
- Potential solution: Rename the test to e.g. test_mcp_explicit_output_schemas_match_owning_module_constants in a follow-up touch of test_mcp_inventory.py (files frozen for this card); update any external references to the old node id if present.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 453.1457709999813
- Token usage: input: 2005; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.05, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.45; margin=0.03; probabilities: conflict=0.12, outside=0.42, unclear=0.01, within=0.45
  - reachability: choice=reachable; dominant_probability=0.64; margin=0.41; probabilities: evidence_missing=0.23, reachable=0.64, unclear=0.06, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.57; margin=0.2; probabilities: defensive_only=0.04, overengineering=0.01, proportionate=0.57, scope_expansion=0.37, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.67; margin=0.39; probabilities: aligned=0.67, mismatch=0.28, missing=0.04, unclear=0.01
