---
participant_id: qa-regression-reviewer
task_id: HARPIA-CATALOG-GRAPH-MIGRATION-003
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: dac44aac80dfbeb58d2e009601362a0837a900d45a15919ed7edf452e6e119fb
findings:
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-001
  level: Medium
  position: 0
  summary: All-noul decide test cannot distinguish per-axis missing_information regressions except for primary database
  cause: test_noul_decisions_are_explicitly_unresolved asserts only that missing_information is non-empty, so dropping the missing append for any one scored axis still passes; only the primary-database axis (the round-1 defect) has a dedicated assertion.
  impact: A regression that silently stops reporting one unresolved axis (backend language, frontend rendering mode, frontend technology, or auxiliary store) in missing_information would pass the suite while presenting a partially unresolved decision as more resolved than it is; this exact defect class already occurred in this task for the primary-database axis (PREVIEW-001). Current behavior is correct, so impact is undetected-regression risk, not a live defect.
  potential_solution: Extend the all-noul engine test to assert the exact missing_information tuple (all five axes, sorted) and/or add per-axis noul fakes asserting that axis appears in missing_information while the scored path is unchanged, mirroring the primary-database test added in round 1. No production behavior change is indicated.
  references:
  - tests/test_decide_stack.py:104
  - tests/test_decide_stack.py:127
  - src/harpia/engine/use_cases/decide_stack.py:169
  - src/harpia/engine/use_cases/decide_stack.py:198
  - src/harpia/engine/use_cases/decide_stack.py:215
  - .harpia/tasks/current.md:220
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-002
  level: Low
  position: 1
  summary: decide_stack per-language framework scoping is not distinguished by a decide-level test
  cause: The decide test asserts the returned framework ids are merely a subset of all six frameworks, and the exact per-language options assertion lives in the SequentialExecutor test, which exercises resolve_question_options on a different code path than decide_stack's own candidate construction.
  impact: If decide_stack regressed to scoring every framework for every language (or the wrong language's framework), the suite would still pass, returning frameworks that do not belong to the scored language. Current behavior is correct per supplemental probe, so this is regression-evidence risk for a central card-003 graph behavior.
  potential_solution: Add a recording-service assertion in the decide test capturing the backend_framework score-candidate ids per language segment (e.g. only spring-boot scored in the java segment, symfony+laravel in the php segment), or assert the ordered candidate sequence across the whole run. No production change indicated.
  references:
  - tests/test_decide_stack.py:76
  - tests/test_decider.py:50
  - src/harpia/engine/use_cases/decide_stack.py:174
  - src/harpia/decider/sequential.py:98
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-003
  level: Low
  position: 2
  summary: Real list_stack_catalog engine output (frontend_technology last, with real entries) is never asserted end-to-end
  cause: The MCP list test monkeypatches dispatch with a hand-built ListStackCatalogResult that already contains frontend_technology, and no other test calls the real engine use case; loader-entry and MCP-schema tests cover the neighboring pieces but not their composition in the engine result.
  impact: A regression in the engine (e.g. COMPATIBILITY_CATEGORIES losing frontend_technology, or wrong category order/content) would pass the suite and only surface as a live MCP output-schema failure or wrong catalog listing for users. Current real-engine behavior is correct per supplemental probe.
  potential_solution: Add one engine-level test calling list_stack_catalog(ListStackCatalogRequest(), catalog=load_catalog(ROOT)) asserting key order and the five categories' real ids including frontend_technology == [vanilla-web, react, nextjs], or an unstubbed MCP call_tool list test against the real catalog. No production change indicated.
  references:
  - tests/test_mcp_list_stack_catalog.py:23
  - tests/test_mcp_decision_cache.py:61
  - src/harpia/engine/use_cases/list_stack_catalog.py:23
  - tests/test_catalog_loader.py:397
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-004
  level: Low
  position: 3
  summary: Loader empty-options-source failures are tested for only one of five sources
  cause: test_question_options_sources_are_closed_and_nonempty exercises an unknown source and the empty frontend_technologies branch, but not the empty backend_languages, selected_backend_language.frameworks, primary_databases, or auxiliary_stores branches.
  impact: Deleting or breaking any one of the other four empty-source guards in _validate_references would let a catalog with an empty referenced category load successfully, with the suite green. Current behavior is correct by inspection; impact is silent regression risk against the fail-closed loader contract.
  potential_solution: Parametrize the synthetic validation test over each options source with its category emptied (removing entities of that category, or all implemented_under relations for the frameworks source) asserting CatalogValidationError with the source-specific message. No production change indicated.
  references:
  - tests/test_catalog_loader.py:277
  - src/harpia/catalog/loader.py:263
  - src/harpia/catalog/loader.py:283
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-CATALOG-GRAPH-MIGRATION-003
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: dac44aac80dfbeb58d2e009601362a0837a900d45a15919ed7edf452e6e119fb

## Finding Medium — HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-001

- Level: Medium
- Position: 0
- Summary: All-noul decide test cannot distinguish per-axis missing_information regressions except for primary database
- Cause: test_noul_decisions_are_explicitly_unresolved asserts only that missing_information is non-empty, so dropping the missing append for any one scored axis still passes; only the primary-database axis (the round-1 defect) has a dedicated assertion.
- Impact: A regression that silently stops reporting one unresolved axis (backend language, frontend rendering mode, frontend technology, or auxiliary store) in missing_information would pass the suite while presenting a partially unresolved decision as more resolved than it is; this exact defect class already occurred in this task for the primary-database axis (PREVIEW-001). Current behavior is correct, so impact is undetected-regression risk, not a live defect.
- Evidence: tests/test_decide_stack.py:104-106 asserts only truthiness of missing_information/next_questions in the all-noul case; tests/test_decide_stack.py:109-127 separately pins 'primary database'. Supplemental custom probe (not repo suite) with an all-noul service on the real catalog returned missing_information == ('auxiliary store', 'backend language', 'frontend rendering mode', 'frontend technology', 'primary database'), confirming current behavior while showing the repo assertion would also pass with any single non-primary axis removed from decide_stack.py:169,198,200,215.
- References:
  - tests/test_decide_stack.py:104
  - tests/test_decide_stack.py:127
  - src/harpia/engine/use_cases/decide_stack.py:169
  - src/harpia/engine/use_cases/decide_stack.py:198
  - src/harpia/engine/use_cases/decide_stack.py:215
  - .harpia/tasks/current.md:220
- Violated criterion: Targeted preserved-semantics tests pass with only the recorded deltas differing; decide_stack preserves unresolved information per axis in missing_information (.harpia/tasks/current.md:220-222 and Included decide semantics at :143-150)
- Detail: The all-noul test at tests/test_decide_stack.py:92-106 would pass if any one of the appends at decide_stack.py:168-169 (backend language), :197-198 (frontend rendering mode), :199-200 (frontend technology), or :214-215 (auxiliary store) were deleted, because missing_information would still be non-empty from the remaining axes and next_questions are produced independently by record_unresolved. The round-1 correction PREVIEW-001 (.harpia/tasks/current.md:377-397) was precisely a missing append of this kind for the primary-database axis, and the fix added a dedicated test only for that axis (tests/test_decide_stack.py:109-127). The MCP decide test's exact missing_information assertion (tests/test_mcp_decide_stack.py:53) uses a stub result, not the engine, so it cannot catch an engine-side append deletion either. My supplemental probe confirms the current engine returns all five axes, so this is an evidence-strength finding: the preserved-semantics claim for per-axis missing reporting is not distinguished from the defect pattern that already materialized once in this task.
- Potential solution: Extend the all-noul engine test to assert the exact missing_information tuple (all five axes, sorted) and/or add per-axis noul fakes asserting that axis appears in missing_information while the scored path is unchanged, mirroring the primary-database test added in round 1. No production behavior change is indicated.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 270.62594500603154
- Token usage: input: 2240; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.9; margin=0.81; probabilities: conflict=0.01, outside=0.09, unclear=0.0, within=0.9
  - reachability: choice=reachable; dominant_probability=0.83; margin=0.75; probabilities: evidence_missing=0.08, reachable=0.83, unclear=0.04, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.74; margin=0.5; probabilities: defensive_only=0.24, overengineering=0.0, proportionate=0.74, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.8; margin=0.7; probabilities: aligned=0.8, mismatch=0.1, missing=0.08, unclear=0.02

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-002

- Level: Low
- Position: 1
- Summary: decide_stack per-language framework scoping is not distinguished by a decide-level test
- Cause: The decide test asserts the returned framework ids are merely a subset of all six frameworks, and the exact per-language options assertion lives in the SequentialExecutor test, which exercises resolve_question_options on a different code path than decide_stack's own candidate construction.
- Impact: If decide_stack regressed to scoring every framework for every language (or the wrong language's framework), the suite would still pass, returning frameworks that do not belong to the scored language. Current behavior is correct per supplemental probe, so this is regression-evidence risk for a central card-003 graph behavior.
- Evidence: tests/test_decide_stack.py:76-83 asserts only set subset of the six framework ids. tests/test_decider.py:44-50 asserts framework options == {django} for python, but through SequentialExecutor.run/resolve_question_options; decide_stack instead builds candidates itself at src/harpia/engine/use_cases/decide_stack.py:174-178 and passes them to score_candidates, which never calls resolve_question_options. Supplemental recording-fake probe confirmed the live sequence is per-language (spring-boot, aspnet-core-mvc, django, express, symfony, laravel in scored-language order) while the repo decide assertion would pass under a global-candidates mutant.
- References:
  - tests/test_decide_stack.py:76
  - tests/test_decider.py:50
  - src/harpia/engine/use_cases/decide_stack.py:174
  - src/harpia/decider/sequential.py:98
- Violated criterion: decide_stack resolves frameworks via incoming implemented_under of each scored language (.harpia/tasks/current.md:143-144), exercised through its public observable outcome
- Detail: Acceptance for decide requires frameworks to be scored via the implemented_under adjacency of each scored backend language. The only exact per-language options assertion (tests/test_decider.py:50, {django} for python) covers resolve_question_options inside SequentialExecutor.run_questions. decide_stack.score() constructs a ContextualSelections executor but calls score_candidates with an explicit candidate list built at decide_stack.py:175-177; score_candidates (sequential.py:98ff) renders whatever candidates it is given and never re-derives them from the graph, so a decide_stack mutant passing entities_by_category('framework') for every language would still satisfy tests/test_decide_stack.py:76-83 (all returned ids remain within the six) and would not be caught by the executor test. The stub-based FakeService scores every candidate 0.5, so subset membership is the only framework constraint asserted at decide level. Probe evidence shows the current implementation is correct; the gap is that the regression would be silent.
- Potential solution: Add a recording-service assertion in the decide test capturing the backend_framework score-candidate ids per language segment (e.g. only spring-boot scored in the java segment, symfony+laravel in the php segment), or assert the ordered candidate sequence across the whole run. No production change indicated.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 245.8260550047271
- Token usage: input: 2055; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.87; margin=0.76; probabilities: conflict=0.01, outside=0.11, unclear=0.01, within=0.87
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.68; probabilities: evidence_missing=0.12, reachable=0.8, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.7; margin=0.43; probabilities: defensive_only=0.27, overengineering=0.0, proportionate=0.7, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.6; margin=0.4; probabilities: aligned=0.6, mismatch=0.17, missing=0.2, unclear=0.03

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-003

- Level: Low
- Position: 2
- Summary: Real list_stack_catalog engine output (frontend_technology last, with real entries) is never asserted end-to-end
- Cause: The MCP list test monkeypatches dispatch with a hand-built ListStackCatalogResult that already contains frontend_technology, and no other test calls the real engine use case; loader-entry and MCP-schema tests cover the neighboring pieces but not their composition in the engine result.
- Impact: A regression in the engine (e.g. COMPATIBILITY_CATEGORIES losing frontend_technology, or wrong category order/content) would pass the suite and only surface as a live MCP output-schema failure or wrong catalog listing for users. Current real-engine behavior is correct per supplemental probe.
- Evidence: tests/test_mcp_list_stack_catalog.py:23-48 stubs dispatcher.dispatch to return categories including frontend_technology=[react] constructed in the test itself. Grep over tests/ shows no call to the real list_stack_catalog use case (only the stub above and a dispatcher-cache stub at tests/test_mcp_decision_cache.py:61). Supplemental probe calling the real engine on the real catalog returned keys [language, framework, database, auxiliary_store, frontend_technology] with frontend entries [vanilla-web, react, nextjs], confirming current behavior that the suite does not pin.
- References:
  - tests/test_mcp_list_stack_catalog.py:23
  - tests/test_mcp_decision_cache.py:61
  - src/harpia/engine/use_cases/list_stack_catalog.py:23
  - tests/test_catalog_loader.py:397
- Violated criterion: list_stack_catalog includes frontend_technology with vanilla-web, react, nextjs, appended last in result dict and MCP schema (.harpia/tasks/current.md:138-139 and acceptance :212-213)
- Detail: The criterion couples three facts: the engine result dict carries frontend_technology last, its entries are the real catalog's vanilla-web/react/nextjs, and the MCP schema requires the same five categories. The suite proves the schema literal (tests/test_mcp_list_stack_catalog.py:64-92), proves list_technology_entries per category over the real catalog (tests/test_catalog_loader.py compatibility-entries test), and proves MCP pass-through of a stubbed result — but no test composes engine-over-real-catalog, so a mutant in list_stack_catalog.py:31-38 (e.g. iterating a stale four-category tuple, or the single-source COMPATIBILITY_CATEGORIES in catalog/models.py losing the fifth value while the server.py schema literal keeps it) would either fail live MCP output validation for users or silently drop the category in engine-only consumers, with the suite green. This is a composition evidence gap, not a live defect.
- Potential solution: Add one engine-level test calling list_stack_catalog(ListStackCatalogRequest(), catalog=load_catalog(ROOT)) asserting key order and the five categories' real ids including frontend_technology == [vanilla-web, react, nextjs], or an unstubbed MCP call_tool list test against the real catalog. No production change indicated.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 288.23766999994405
- Token usage: input: 2033; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.56; margin=0.16; probabilities: evidence_missing=0.4, reachable=0.56, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.9; probabilities: defensive_only=0.04, overengineering=0.0, proportionate=0.94, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, mismatch=0.03, missing=0.02, unclear=0.0

## Finding Low — HARPIA-CATALOG-GRAPH-MIGRATION-003-QA-004

- Level: Low
- Position: 3
- Summary: Loader empty-options-source failures are tested for only one of five sources
- Cause: test_question_options_sources_are_closed_and_nonempty exercises an unknown source and the empty frontend_technologies branch, but not the empty backend_languages, selected_backend_language.frameworks, primary_databases, or auxiliary_stores branches.
- Impact: Deleting or breaking any one of the other four empty-source guards in _validate_references would let a catalog with an empty referenced category load successfully, with the suite green. Current behavior is correct by inspection; impact is silent regression risk against the fail-closed loader contract.
- Evidence: tests/test_catalog_loader.py:277-295 removes only frontend_technology entities and asserts the frontend_technologies message. The loader has five distinct empty checks at src/harpia/catalog/loader.py:263-286 (backend_languages, selected_backend_language.frameworks, frontend_technologies, primary_databases, auxiliary_stores); grep of tests/ finds no other 'references empty' assertions. Supplemental inspection confirms all five branches exist and share _category_nonempty/incoming logic, but only one is pinned.
- References:
  - tests/test_catalog_loader.py:277
  - src/harpia/catalog/loader.py:263
  - src/harpia/catalog/loader.py:283
- Violated criterion: load_catalog fails closed on unknown/empty question options sources (.harpia/tasks/current.md:121-122; acceptance :208-211 requires relation/validation synthetic cases to fail closed)
- Detail: The Included contract lists 'unknown/empty question options sources' among the fail-closed loader cases. The synthetic test covers unknown (not-a-source) and exactly one empty branch (frontend_technologies, by filtering out all frontend_technology entities). The remaining empty branches — backend_languages (:263-264), selected_backend_language.frameworks (:265-272, based on incoming implemented_under adjacency), primary_databases (:279-282), auxiliary_stores (:283-286) — have no synthetic case, so a future edit dropping one guard (the same class of one-line omission as PREVIEW-001 in decide) would not be caught. Branches are code-symmetric except the frameworks-adjacency one, which is the least trivial and also untested for emptiness.
- Potential solution: Parametrize the synthetic validation test over each options source with its category emptied (removing entities of that category, or all implemented_under relations for the frameworks source) asserting CatalogValidationError with the source-specific message. No production change indicated.
- position: 3

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 282.4409970053239
- Token usage: input: 1916; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.66; probabilities: evidence_missing=0.14, reachable=0.8, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.66; probabilities: defensive_only=0.15, overengineering=0.0, proportionate=0.81, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, mismatch=0.05, missing=0.03, unclear=0.01
