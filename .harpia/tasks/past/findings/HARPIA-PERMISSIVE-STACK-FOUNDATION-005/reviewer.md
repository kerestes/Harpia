---
participant_id: reviewer
task_id: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 92cb69d702c1c6fb7a2330ceb0f2e04b836e8b67676007fe33bc8696b2f45fb1
findings:
- id: REVIEWER-ZERO-ELIGIBLE-RECIPIENT-SILENT-OMISSION
  level: Medium
  position: 0
  summary: An automatically selected skill whose declared recipients are all ineligible is silently omitted instead of failing before materialization.
  cause: implement_stack rejects only an empty stack_recipients declaration (implement_stack.py:113-115). When a resolved stack skill's declared recipients are all outside the explicitly selected component agents and the canonical base, the per-agent distribution loop (implement_stack.py:116-130) assigns the skill to no agent and no error is raised; the skill is additionally absent from the receipt's skill_ids, which aggregates only per-agent plan skill IDs (implement_stack.py:167-170).
  impact: 'A user-confirmed stack can silently lose an automatically selected skill: with technology_ids=(''react'',) and component_agent_ids=() the react skill (declared recipient frontend-developer only) reaches no agent, no skill package is written, and the receipt under-reports the confirmed stack. This is the silent omission the operator''s recipient contract prohibits; any plan selecting a technology whose skill recipients are all unselected triggers it.'
  potential_solution: Confirm the intended reading with the operator. Under the strict reading, extend the pre-write validation in implement_stack to fail when any automatically selected skill's effective recipient set (stack_recipients intersected with selected component agents plus canonical base) is empty, and add a focused negative test (for example react selected with frontend-developer not selected) demonstrating failure before writes. Under the loose reading, record the empty-effective-set behavior as an accepted residual so it is not rediscovered.
  references:
  - src/harpia/engine/use_cases/implement_stack.py:113
  - src/harpia/engine/use_cases/implement_stack.py:116
  - src/harpia/engine/use_cases/implement_stack.py:167
  - tests/test_agent_routing_phase3.py:471
  - .harpia/tasks/current.md:95
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEWER-STALE-CATEGORY-ENUMS-IN-ENGINE-REQUESTS
  level: Low
  position: 1
  summary: Engine request error and docstring still enumerate the removed database/auxiliary_store categories after storage unification.
  cause: CheckStackCompatibilityRequest.__post_init__ in src/harpia/engine/requests.py raises 'category must be one of language, framework, database, auxiliary_store, frontend_technology' and ListStackCatalogRequest's docstring still says 'the five compatibility catalog categories' (requests.py:145, 161-162), while COMPATIBILITY_CATEGORIES is now language, framework, storage, frontend_technology (src/harpia/catalog/models.py:22-29) and the MCP middleware message was updated accordingly (src/harpia/adapters/mcp/server.py:150-154).
  impact: Direct engine callers constructing an invalid category receive a diagnostic naming categories that no longer exist and omitting the new storage category, contradicting the published MCP schema and the updated middleware message. Behavioral validation is unaffected because membership is checked against the updated COMPATIBILITY_CATEGORIES tuple.
  potential_solution: Update the message to enumerate 'language, framework, storage, frontend_technology' and the docstring to 'four compatibility catalog categories', or derive both strings from COMPATIBILITY_CATEGORIES so they cannot drift again.
  references:
  - src/harpia/engine/requests.py:145
  - src/harpia/engine/requests.py:161
  - src/harpia/catalog/models.py:22
  - src/harpia/adapters/mcp/server.py:150
  - tests/test_mcp_check_stack_compatibility.py:142
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEWER-PRISTINE-TARGET-UNVERIFIABLE-AFTER-MODEL-CHANGE
  level: Low
  position: 2
  summary: Pristine generated targets stop being recognized as updatable when the reviewer-model assignment changes; implement_stack then fails closed with a generic conflict even for an unchanged plan.
  cause: plan_stack_agent_materialization compares an existing target against the planned bytes and, on mismatch, against a baseline re-rendered from baseline_plans using the current model assignment (src/harpia/agents/materialization.py:949-977). baseline_plans in implement_stack are recomputed from recorded inventory skill IDs only (src/harpia/engine/use_cases/implement_stack.py:140-155); the inventory does not record generation-time model inputs. A target generated under a previous model assignment matches neither the new planned bytes nor the baseline rendered with current inputs, so it is classified as unverifiable and the whole operation raises before writes.
  impact: After a change to installation harness.model_preferences or project model declarations between runs (for example adding a second configured model, which also changes reviewer-2 from model-less to modeled), implement_stack fails entirely even when technology and agent selections are unchanged, until the user manually restores or deletes a generated file. The raised diagnostic ('Agent target conflict') is the same as for a user-modified file and does not indicate the recoverable cause.
  potential_solution: Anchor baseline evidence to generation-time state, for example by recording the resolved model assignment (or the expected rendered bytes) in agent_inventory at write time and re-rendering the baseline with those recorded inputs, so pristine targets generated under older renderer inputs remain update-eligible with an expected-bytes check. Alternatively, have the conflict diagnostic distinguish 'matches neither planned nor recorded baseline' cases and document that model-assignment changes require manual target restoration. Confirm the intended semantics with the operator before choosing.
  references:
  - src/harpia/agents/materialization.py:949
  - src/harpia/agents/materialization.py:955
  - src/harpia/engine/use_cases/implement_stack.py:140
  - tests/test_agent_routing_phase3.py:278
  - .harpia/tasks/current.md:113
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEWER-DEPENDENCY-ALTERNATIVES-ENGINE-ONLY-EXPOSURE
  level: Informational
  position: 3
  summary: Declared framework/runtime language alternatives are exposed only in engine errors; MCP implement_stack dependency failures surface a generic sanitized message.
  cause: 'resolve_approved_stack_plan lists declared alternatives in ApprovedStackPlanError (''available alternatives: ...'', src/harpia/skills/planning.py:216-230), but the MCP adapter maps ValueError to ''Unable to implement the supplied stack'' (src/harpia/adapters/mcp/server.py:1055-1056) per the repository''s deliberate diagnostic-sanitization policy (middleware docstring ''Keep framework validation diagnostics out of the MCP contract''), and tests/test_stack_integration_phase4.py:222 pins that generic message for exactly the unsatisfied-dependency case.'
  impact: The operator-decision requirement that Harpia 'reports declared alternatives' is satisfied at the engine contract level only; a planner/adopter acting exclusively through MCP cannot see or relay the declared alternatives when implement_stack rejects an unsatisfied dependency, and no other MCP operation exposes implemented_under/runs_on alternatives.
  potential_solution: If operators intend the alternatives to reach planner/adopter, surface them through a sanitized structured channel that echoes no untrusted input (for example a typed error field or a read-only catalog relation query) and update the MCP contract tests accordingly; otherwise record in the task that alternative exposure is engine-level by design and accept the MCP generic message as the intended boundary.
  references:
  - src/harpia/skills/planning.py:221
  - src/harpia/adapters/mcp/server.py:1056
  - tests/test_stack_integration_phase4.py:222
  - tests/test_flexible_stack_phase2.py:45
  - .harpia/tasks/current.md:40
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-PERMISSIVE-STACK-FOUNDATION-005
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 92cb69d702c1c6fb7a2330ceb0f2e04b836e8b67676007fe33bc8696b2f45fb1

## Finding Medium — REVIEWER-ZERO-ELIGIBLE-RECIPIENT-SILENT-OMISSION

- Level: Medium
- Position: 0
- Summary: An automatically selected skill whose declared recipients are all ineligible is silently omitted instead of failing before materialization.
- Cause: implement_stack rejects only an empty stack_recipients declaration (implement_stack.py:113-115). When a resolved stack skill's declared recipients are all outside the explicitly selected component agents and the canonical base, the per-agent distribution loop (implement_stack.py:116-130) assigns the skill to no agent and no error is raised; the skill is additionally absent from the receipt's skill_ids, which aggregates only per-agent plan skill IDs (implement_stack.py:167-170).
- Impact: A user-confirmed stack can silently lose an automatically selected skill: with technology_ids=('react',) and component_agent_ids=() the react skill (declared recipient frontend-developer only) reaches no agent, no skill package is written, and the receipt under-reports the confirmed stack. This is the silent omission the operator's recipient contract prohibits; any plan selecting a technology whose skill recipients are all unselected triggers it.
- Evidence: Supplemental isolated reproduction in /tmp/opencode/HARPIA-PERMISSIVE-STACK-FOUNDATION-005/supplemental_check.py (disposable sandbox, repo code imported read-only): implement_stack with technology_ids=('react',), component_agent_ids=() succeeded with no error; 'react' appeared in no agent's required_skill_ids in .harpia/project.yml, was absent from result.skill_ids, and no .opencode/skills/react/SKILL.md was written. tests/test_agent_routing_phase3.py:471-501 covers only empty and unregistered recipient declarations; no test covers the zero-eligible-recipient case.
- References:
  - src/harpia/engine/use_cases/implement_stack.py:113
  - src/harpia/engine/use_cases/implement_stack.py:116
  - src/harpia/engine/use_cases/implement_stack.py:167
  - tests/test_agent_routing_phase3.py:471
  - .harpia/tasks/current.md:95
- Violated criterion: Phase 3 recipient contract, operator approval (.harpia/tasks/current.md:95): 'Missing recipients for an automatically selected skill fail before materialization, not silently omit the skill.'
- Detail: The operator-approved contract states three things: each automatically stack-selected skill declares a nonempty explicit recipient list; the skill is distributed only to declared recipients that are also selected component agents or canonical base members; and missing recipients for an automatically selected skill must fail before materialization, not silently omit the skill. The implementation enforces nonempty declarations and subset distribution correctly, but only fails when the declaration itself is empty or names unregistered agents. When the effective recipient set (declared recipients intersected with selected components plus base) is empty, the skill is dropped from every agent, from the written files, and from the receipt, with success reported. Under a strict reading of the third clause, that is exactly the prohibited silent omission; under a looser reading (missing = absent declaration only), the behavior follows the distribution sentence. The reproduction is concrete and reachable through the documented planner/adopter workflow, where a user may confirm react or a backend language while selecting component agents that exclude the skill's only recipient. Recorded at Medium because the deviation hinges on the clause's intended reading; the operator should confirm which semantics apply.
- Potential solution: Confirm the intended reading with the operator. Under the strict reading, extend the pre-write validation in implement_stack to fail when any automatically selected skill's effective recipient set (stack_recipients intersected with selected component agents plus canonical base) is empty, and add a focused negative test (for example react selected with frontend-developer not selected) demonstrating failure before writes. Under the loose reading, record the empty-effective-set behavior as an accepted residual so it is not rediscovered.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 362.31163699994795
- Token usage: input: 2321; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.95; margin=0.92; probabilities: evidence_missing=0.01, reachable=0.95, unclear=0.03, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, mismatch=0.03, missing=0.01, unclear=0.01

## Finding Low — REVIEWER-STALE-CATEGORY-ENUMS-IN-ENGINE-REQUESTS

- Level: Low
- Position: 1
- Summary: Engine request error and docstring still enumerate the removed database/auxiliary_store categories after storage unification.
- Cause: CheckStackCompatibilityRequest.__post_init__ in src/harpia/engine/requests.py raises 'category must be one of language, framework, database, auxiliary_store, frontend_technology' and ListStackCatalogRequest's docstring still says 'the five compatibility catalog categories' (requests.py:145, 161-162), while COMPATIBILITY_CATEGORIES is now language, framework, storage, frontend_technology (src/harpia/catalog/models.py:22-29) and the MCP middleware message was updated accordingly (src/harpia/adapters/mcp/server.py:150-154).
- Impact: Direct engine callers constructing an invalid category receive a diagnostic naming categories that no longer exist and omitting the new storage category, contradicting the published MCP schema and the updated middleware message. Behavioral validation is unaffected because membership is checked against the updated COMPATIBILITY_CATEGORIES tuple.
- Evidence: grep of the tree shows the only remaining 'auxiliary_store' string in application code is src/harpia/engine/requests.py:161-162; the MCP test test_mcp_check_stack_compatibility.py::test_invalid_category_diagnostic_is_safe_and_lists_allowed_values asserts the updated middleware list, and no test asserts the engine-level message, which is why the full suite passes with the stale text present. The MCP path masks the stale message because the translator raises 'category is invalid' first (translator.py:73-77) and the middleware rewrites category-concern validation failures.
- References:
  - src/harpia/engine/requests.py:145
  - src/harpia/engine/requests.py:161
  - src/harpia/catalog/models.py:22
  - src/harpia/adapters/mcp/server.py:150
  - tests/test_mcp_check_stack_compatibility.py:142
- Violated criterion: Phase 4 objective (.harpia/tasks/current.md:46): 'MCP published schemas, translators and engine contracts must agree.'
- Detail: The typed category contract agrees everywhere (single COMPATIBILITY_CATEGORIES source drives the request validation, the translator, and the published schema enum), so fail-closed behavior is correct and this is not a behavioral regression. The disagreement is in the human-readable engine diagnostic and one docstring: they name superseded categories and omit storage, so any caller outside the MCP sanitizer (tests, dispatcher consumers, future CLI adapters) is told the allowed set is 'language, framework, database, auxiliary_store, frontend_technology', which is false and would steer a caller toward categories that are now rejected. Small, contained, and squarely inside the executed whitelist.
- Potential solution: Update the message to enumerate 'language, framework, storage, frontend_technology' and the docstring to 'four compatibility catalog categories', or derive both strings from COMPATIBILITY_CATEGORIES so they cannot drift again.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 233.82421000133036
- Token usage: input: 2054; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.84; probabilities: aligned=0.91, inconsistent=0.07, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.94; margin=0.91; probabilities: conflict=0.03, outside=0.03, unclear=0.0, within=0.94
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.65; probabilities: evidence_missing=0.1, reachable=0.75, unclear=0.05, unreachable=0.1
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.86; margin=0.76; probabilities: aligned=0.86, mismatch=0.1, missing=0.03, unclear=0.01

## Finding Low — REVIEWER-PRISTINE-TARGET-UNVERIFIABLE-AFTER-MODEL-CHANGE

- Level: Low
- Position: 2
- Summary: Pristine generated targets stop being recognized as updatable when the reviewer-model assignment changes; implement_stack then fails closed with a generic conflict even for an unchanged plan.
- Cause: plan_stack_agent_materialization compares an existing target against the planned bytes and, on mismatch, against a baseline re-rendered from baseline_plans using the current model assignment (src/harpia/agents/materialization.py:949-977). baseline_plans in implement_stack are recomputed from recorded inventory skill IDs only (src/harpia/engine/use_cases/implement_stack.py:140-155); the inventory does not record generation-time model inputs. A target generated under a previous model assignment matches neither the new planned bytes nor the baseline rendered with current inputs, so it is classified as unverifiable and the whole operation raises before writes.
- Impact: After a change to installation harness.model_preferences or project model declarations between runs (for example adding a second configured model, which also changes reviewer-2 from model-less to modeled), implement_stack fails entirely even when technology and agent selections are unchanged, until the user manually restores or deletes a generated file. The raised diagnostic ('Agent target conflict') is the same as for a user-modified file and does not indicate the recoverable cause.
- Evidence: Supplemental isolated reproduction in /tmp/opencode/HARPIA-PERMISSIVE-STACK-FOUNDATION-005/supplemental_check.py (check2): first implement_stack with model_preferences=['agent:model'] wrote reviewer.md containing the model; a second identical implement_stack after switching to model_preferences=['agent:OTHER'] raised ValueError 'Agent target conflict: existing definition does not match the planned composition or baseline ... reviewer.md'. The approved-update path does work for skill-composition changes with unchanged renderer inputs (tests/test_agent_routing_phase3.py::test_pristine_stack_agent_updates_when_plan_changes).
- References:
  - src/harpia/agents/materialization.py:949
  - src/harpia/agents/materialization.py:955
  - src/harpia/engine/use_cases/implement_stack.py:140
  - tests/test_agent_routing_phase3.py:278
  - .harpia/tasks/current.md:113
- Violated criterion: Operator-approved canonical materialization convergence (.harpia/tasks/current.md:113): 'A genuinely changed plan for an existing pristine generated target may update that target only through the authorized operation, with ownership/baseline evidence and expected-bytes check at the bounded write boundary.'
- Detail: The renderer contract treats the reviewer model as part of the resolved plan, so a changed model assignment is a genuinely changed plan. The operator-approved behavior allows such a change to update an existing pristine generated target through the authorized operation, anchored by ownership/baseline evidence and an expected-bytes check. The implementation's baseline evidence is derived from current inputs (skill IDs from the inventory, model from the live assignment), so a target that is genuinely pristine but was generated under earlier renderer inputs cannot be distinguished from a user-modified one; the operation fails closed. Fail-closed itself is consistent with the same decision's 'unverifiable targets fail closed before writes' clause and no user content is at risk, so this is a gap in the approved update path rather than unsafe behavior: the update-eligible case is unreachable for renderer-input changes outside skill composition, and the error gives no route to recovery.
- Potential solution: Anchor baseline evidence to generation-time state, for example by recording the resolved model assignment (or the expected rendered bytes) in agent_inventory at write time and re-rendering the baseline with those recorded inputs, so pristine targets generated under older renderer inputs remain update-eligible with an expected-bytes check. Alternatively, have the conflict diagnostic distinguish 'matches neither planned nor recorded baseline' cases and document that model-assignment changes require manual target restoration. Confirm the intended semantics with the operator before choosing.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 308.2360409971443
- Token usage: input: 2274; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.88; probabilities: aligned=0.92, inconsistent=0.04, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.73; probabilities: evidence_missing=0.03, reachable=0.84, unclear=0.02, unreachable=0.11
  - solution_proportionality: choice=proportionate; dominant_probability=0.89; margin=0.8; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.89, scope_expansion=0.09, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, mismatch=0.06, missing=0.02, unclear=0.01

## Finding Informational — REVIEWER-DEPENDENCY-ALTERNATIVES-ENGINE-ONLY-EXPOSURE

- Level: Informational
- Position: 3
- Summary: Declared framework/runtime language alternatives are exposed only in engine errors; MCP implement_stack dependency failures surface a generic sanitized message.
- Cause: resolve_approved_stack_plan lists declared alternatives in ApprovedStackPlanError ('available alternatives: ...', src/harpia/skills/planning.py:216-230), but the MCP adapter maps ValueError to 'Unable to implement the supplied stack' (src/harpia/adapters/mcp/server.py:1055-1056) per the repository's deliberate diagnostic-sanitization policy (middleware docstring 'Keep framework validation diagnostics out of the MCP contract'), and tests/test_stack_integration_phase4.py:222 pins that generic message for exactly the unsatisfied-dependency case.
- Impact: The operator-decision requirement that Harpia 'reports declared alternatives' is satisfied at the engine contract level only; a planner/adopter acting exclusively through MCP cannot see or relay the declared alternatives when implement_stack rejects an unsatisfied dependency, and no other MCP operation exposes implemented_under/runs_on alternatives.
- Evidence: Code trace above; the engine-level exposure is asserted by tests/test_flexible_stack_phase2.py::test_framework_requires_selected_declared_language_and_exposes_alternatives (error text names java and the synthetic alternative), while tests/test_stack_integration_phase4.py:222-235 asserts the MCP failure is generic and changes no project file. No test asserts alternatives reach the MCP caller.
- References:
  - src/harpia/skills/planning.py:221
  - src/harpia/adapters/mcp/server.py:1056
  - tests/test_stack_integration_phase4.py:222
  - tests/test_flexible_stack_phase2.py:45
  - .harpia/tasks/current.md:40
- Violated criterion: Objective bullet 2 (.harpia/tasks/current.md:40): 'expose declared alternatives without automatically choosing, and fail before writes for unsatisfied dependencies' (surface ambiguity between engine and MCP exposure).
- Detail: Two recorded positions are in tension rather than one being plainly broken: the task objective requires exposing declared alternatives, while the repository's established MCP contract deliberately sanitizes framework validation diagnostics (an earlier accepted-residual pattern: CORR002-MCP-DIAGNOSTIC-001) and the phase-4 tests pin the generic MCP message. The engine contract does expose the alternatives and never chooses automatically, so the criterion is met at the level the focused tests observe; if the operator intended the exposure to reach planner/adopter through MCP, the current delivery does not provide it. Recorded as informational for explicit operator disposition instead of being guessed either way.
- Potential solution: If operators intend the alternatives to reach planner/adopter, surface them through a sanitized structured channel that echoes no untrusted input (for example a typed error field or a read-only catalog relation query) and update the MCP contract tests accordingly; otherwise record in the task that alternative exposure is engine-level by design and accept the MCP generic message as the intended boundary.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 266.51866800239077
- Token usage: input: 2026; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.93; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.02, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.91; margin=0.83; probabilities: conflict=0.08, outside=0.01, unclear=0.0, within=0.91
  - reachability: choice=reachable; dominant_probability=0.45; margin=0.07; probabilities: evidence_missing=0.06, reachable=0.45, unclear=0.38, unreachable=0.11
  - solution_proportionality: choice=proportionate; dominant_probability=0.8; margin=0.66; probabilities: defensive_only=0.04, overengineering=0.01, proportionate=0.8, scope_expansion=0.14, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.49; margin=0.15; probabilities: aligned=0.49, mismatch=0.34, missing=0.01, unclear=0.16
