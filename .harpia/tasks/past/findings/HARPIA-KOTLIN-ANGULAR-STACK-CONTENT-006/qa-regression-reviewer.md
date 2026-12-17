---
participant_id: qa-regression-reviewer
task_id: HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: b46b4e32255742f2239fdfd5dd790bf68690b41848cb6d61b1e204dc7ca34c03
findings:
- id: new-skill-recipients-and-activations-unpinned
  level: Low
  position: 0
  summary: Exact stack_recipients for the four new definition skills are not pinned by any test, so a recipient typo would pass the suite while breaking implement_stack distribution for the new plans.
  cause: The new tests assert only classification and applies_to for kotlin/ktor/typescript/angular (tests/test_skill_loader.py:624-626; tests/test_skill_binding_mcp.py:239-242). resolve_approved_stack_plan never reads stack_recipients - it checks only classification and approved-plan activation (src/harpia/skills/planning.py:248-256) - and the only generic recipient assertion checks non-empty and known-agent membership (tests/test_agent_routing_phase3.py:80-87), with exact backend/not-frontend pins existing only for django/symfony/laravel frameworks (tests/test_agent_routing_phase3.py:90-111).
  impact: 'A plausible registry edit such as typescript recipients becoming [frontend-developer] only would keep every new test green yet make a backend-selected (typescript, express) implement_stack fail with MissingEffectiveRecipientError (src/harpia/engine/use_cases/implement_stack.py:121-125), or silently misroute typescript in (typescript, angular) plans. This is an evidence gap, not a current defect: the tree values are correct and were verified directly.'
  potential_solution: Pin the exact stack_recipients tuples for kotlin, ktor, typescript and angular (mirroring the existing django/symfony/laravel pattern in test_agent_routing_phase3.py), or add one implement_stack-level case per new plan shape asserting distribution and the pre-write MissingEffectiveRecipientError negative. No production correction is needed; the current registry values are correct.
  references:
  - libraries/skills/registry.yml:499
  - libraries/skills/registry.yml:521
  - libraries/skills/registry.yml:614
  - libraries/skills/registry.yml:747
  - tests/test_skill_loader.py:624
  - tests/test_approved_stack_planning.py:441
  - src/harpia/skills/planning.py:248
  - src/harpia/engine/use_cases/implement_stack.py:121
  - tests/test_agent_routing_phase3.py:80
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: angular-ssr-search-load-not-exercised-at-public-boundary
  level: Low
  position: 1
  summary: No test calls the public search_skills/load_skill path with the real angular-ssr package; coverage is loader-level keyword search plus the pre-existing mocked MCP routing tests.
  cause: The new search assertion calls SkillLoader.list_contextual_metadata directly (tests/test_skill_loader.py:628-629). The MCP search/load tests stub the dispatcher (tests/test_mcp_skills.py:159-160), a previously recorded coverage limitation of the dispatcher-routing test, so the real engine use case (src/harpia/engine/use_cases/contextual_skills.py:34-50) running against the real angular-ssr description/body is only proven by composition of two separately tested halves.
  impact: A regression confined to the real-package search/load chain (for example a frontmatter description change removing the Angular keyword, or a use-case wiring change against real registry data) would not be detected by a test naming angular-ssr, even though the acceptance criterion is phrased at the search_skills level. Product behavior was verified correct by a supplemental probe, so this is claim-calibration/evidence depth, not a current failure.
  potential_solution: Add one direct test calling search_skills with keyword 'angular' (and load_skill) against the real root, asserting the angular-ssr id, contextual classification/task activation and a stable body marker; this also retires part of the older mocked-dispatcher residual for this skill. No production change indicated.
  references:
  - tests/test_skill_loader.py:628
  - tests/test_mcp_skills.py:159
  - src/harpia/engine/use_cases/contextual_skills.py:34
  - tests/test_skill_binding_mcp.py:227
  - libraries/skills/angular-ssr/SKILL.md:1
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: spring-boot-kotlin-section-unpinned
  level: Low
  position: 2
  summary: The new 'Kotlin applications' section in the spring-boot skill - the only implementer-authored body content in this task - has no test pin, so its removal or de-scoping would pass the full suite.
  cause: Production skill tests pin frontmatter/registry metadata and loadability, not body sections; no test references the section heading or its Kotlin-only scoping sentence. The recorded risk mitigation for this section loading in Java+Spring plans is precisely that scoped heading, which nothing observes.
  impact: If a later edit dropped the section or its 'applies to Kotlin plans only' scoping, Java+Spring plans would silently lose the Kotlin interop guidance (or gain unscoped guidance) with no regression signal, despite Included item 3 being a named deliverable of this task. The section is present and correctly scoped in the current tree, so this is regression-evidence risk only.
  potential_solution: Add a minimal content assertion (loaded spring-boot body contains the 'Kotlin applications' heading and the Kotlin-plans-only sentence), consistent with the existing load_skill production-body checks. No content correction needed.
  references:
  - libraries/skills/spring-boot/SKILL.md:83
  - .harpia/tasks/current.md:86
  - .harpia/tasks/current.md:187
  - tests/test_skill_loader.py:107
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
- Task: HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: b46b4e32255742f2239fdfd5dd790bf68690b41848cb6d61b1e204dc7ca34c03

## Finding Low — new-skill-recipients-and-activations-unpinned

- Level: Low
- Position: 0
- Summary: Exact stack_recipients for the four new definition skills are not pinned by any test, so a recipient typo would pass the suite while breaking implement_stack distribution for the new plans.
- Cause: The new tests assert only classification and applies_to for kotlin/ktor/typescript/angular (tests/test_skill_loader.py:624-626; tests/test_skill_binding_mcp.py:239-242). resolve_approved_stack_plan never reads stack_recipients - it checks only classification and approved-plan activation (src/harpia/skills/planning.py:248-256) - and the only generic recipient assertion checks non-empty and known-agent membership (tests/test_agent_routing_phase3.py:80-87), with exact backend/not-frontend pins existing only for django/symfony/laravel frameworks (tests/test_agent_routing_phase3.py:90-111).
- Impact: A plausible registry edit such as typescript recipients becoming [frontend-developer] only would keep every new test green yet make a backend-selected (typescript, express) implement_stack fail with MissingEffectiveRecipientError (src/harpia/engine/use_cases/implement_stack.py:121-125), or silently misroute typescript in (typescript, angular) plans. This is an evidence gap, not a current defect: the tree values are correct and were verified directly.
- Evidence: Registry in tree: kotlin [backend-developer] (libraries/skills/registry.yml:499-500), ktor [backend-developer] (registry.yml:521-522), typescript [backend-developer, frontend-developer] (registry.yml:614-615), angular [frontend-developer] (registry.yml:747-748). Supplemental probe under /tmp/opencode/HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006/probe_implement.py (separate from the architect suite): (kotlin,ktor), (kotlin), (kotlin,spring-boot) and (typescript,express) with backend-developer, (typescript,angular) with frontend-developer and with both developers, and (angular) with frontend-developer all materialized with the expected skills; (angular) with backend-developer only failed pre-write with zero files changed, proving the current recipient values behave as specified but no suite test pins them.
- References:
  - libraries/skills/registry.yml:499
  - libraries/skills/registry.yml:521
  - libraries/skills/registry.yml:614
  - libraries/skills/registry.yml:747
  - tests/test_skill_loader.py:624
  - tests/test_approved_stack_planning.py:441
  - src/harpia/skills/planning.py:248
  - src/harpia/engine/use_cases/implement_stack.py:121
  - tests/test_agent_routing_phase3.py:80
- Violated criterion: Included registry specification (stack_recipients per new skill) and acceptance criterion 'Approved plans resolve exactly the skill sets above' read through the public implement_stack outcome, not only resolve_approved_stack_plan.
- Detail: The approved-plan matrix test calls resolve_approved_stack_plan directly (tests/test_approved_stack_planning.py:441-459), a boundary that structurally cannot observe recipient wiring. The distinctive case is typescript's dual recipients: it is the only new skill serving both a backend plan (typescript+express) and a frontend plan (typescript+angular), and no test distinguishes [backend-developer, frontend-developer] from any other non-empty known-agent subset. Activations for the definitions are indirectly proven by the matrix (planning.py:250-256 rejects non-approved-plan skills), so the unpinned field with observable consequences is stack_recipients.
- Potential solution: Pin the exact stack_recipients tuples for kotlin, ktor, typescript and angular (mirroring the existing django/symfony/laravel pattern in test_agent_routing_phase3.py), or add one implement_stack-level case per new plan shape asserting distribution and the pre-write MissingEffectiveRecipientError negative. No production correction is needed; the current registry values are correct.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 271.45300900156144
- Token usage: input: 2285; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.91; margin=0.83; probabilities: conflict=0.01, outside=0.08, unclear=0.0, within=0.91
  - reachability: choice=reachable; dominant_probability=0.69; margin=0.44; probabilities: evidence_missing=0.25, reachable=0.69, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.84; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.9, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.78; margin=0.65; probabilities: aligned=0.78, mismatch=0.13, missing=0.08, unclear=0.01

## Finding Low — angular-ssr-search-load-not-exercised-at-public-boundary

- Level: Low
- Position: 1
- Summary: No test calls the public search_skills/load_skill path with the real angular-ssr package; coverage is loader-level keyword search plus the pre-existing mocked MCP routing tests.
- Cause: The new search assertion calls SkillLoader.list_contextual_metadata directly (tests/test_skill_loader.py:628-629). The MCP search/load tests stub the dispatcher (tests/test_mcp_skills.py:159-160), a previously recorded coverage limitation of the dispatcher-routing test, so the real engine use case (src/harpia/engine/use_cases/contextual_skills.py:34-50) running against the real angular-ssr description/body is only proven by composition of two separately tested halves.
- Impact: A regression confined to the real-package search/load chain (for example a frontmatter description change removing the Angular keyword, or a use-case wiring change against real registry data) would not be detected by a test naming angular-ssr, even though the acceptance criterion is phrased at the search_skills level. Product behavior was verified correct by a supplemental probe, so this is claim-calibration/evidence depth, not a current failure.
- Evidence: tests/test_skill_loader.py:628-629 asserts list_contextual_metadata(['angular']) == ['angular-ssr'] against the real root; tests/test_mcp_skills.py:147-178 asserts MCP routing only against stub use cases returning synthetic 'one' skill. Supplemental probe /tmp/opencode/HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006/probe.py (PYTHONDONTWRITEBYTECODE, read-only loads): search_skills(SearchSkillsRequest(('angular',)), root=ROOT) returned exactly [('angular-ssr','angular-ssr')], empty-keyword search returned 15 contextual skills including angular-ssr, and load_skill('angular-ssr') returned classification 'contextual', activations ('task',), body length 6495 starting '# Angular SSR'. Bind coverage is direct and strong (tests/test_skill_binding_mcp.py:227-255) and the probe also confirmed an identical bind retry creates no files and leaves config byte-identical.
- References:
  - tests/test_skill_loader.py:628
  - tests/test_mcp_skills.py:159
  - src/harpia/engine/use_cases/contextual_skills.py:34
  - tests/test_skill_binding_mcp.py:227
  - libraries/skills/angular-ssr/SKILL.md:1
- Violated criterion: Included test bullet 'contextual search/load of angular-ssr' at the existing public surfaces, and acceptance criterion 'search_skills finds angular-ssr' exercised through its public observable outcome.
- Detail: search_skills is a thin delegation to list_contextual_metadata (contextual_skills.py:40), so the composed evidence is sound today and the probe closes the gap manually. The finding records that the suite itself never observes the named outcome for the named skill: loader test proves keyword matching on the real description, MCP test proves routing/serialization on synthetic data, and load_skill of the real angular-ssr body is observed only indirectly via contextual planning resolution and bind materialization (file existence asserted, body content not compared).
- Potential solution: Add one direct test calling search_skills with keyword 'angular' (and load_skill) against the real root, asserting the angular-ssr id, contextual classification/task activation and a stable body marker; this also retires part of the older mocked-dispatcher residual for this skill. No production change indicated.
- position: 1

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 282.87960999296047
- Token usage: input: 2079; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.86; probabilities: conflict=0.0, outside=0.07, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.57; probabilities: evidence_missing=0.18, reachable=0.75, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.91; margin=0.86; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.91, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.88; margin=0.79; probabilities: aligned=0.88, mismatch=0.09, missing=0.03, unclear=0.0

## Finding Low — spring-boot-kotlin-section-unpinned

- Level: Low
- Position: 2
- Summary: The new 'Kotlin applications' section in the spring-boot skill - the only implementer-authored body content in this task - has no test pin, so its removal or de-scoping would pass the full suite.
- Cause: Production skill tests pin frontmatter/registry metadata and loadability, not body sections; no test references the section heading or its Kotlin-only scoping sentence. The recorded risk mitigation for this section loading in Java+Spring plans is precisely that scoped heading, which nothing observes.
- Impact: If a later edit dropped the section or its 'applies to Kotlin plans only' scoping, Java+Spring plans would silently lose the Kotlin interop guidance (or gain unscoped guidance) with no regression signal, despite Included item 3 being a named deliverable of this task. The section is present and correctly scoped in the current tree, so this is regression-evidence risk only.
- Evidence: libraries/skills/spring-boot/SKILL.md:83-105 contains '## Kotlin applications' and 'This section applies to Kotlin plans only; Java plans follow the sections above unchanged.' Grep of tests/ for 'Kotlin applications' returns no matches. The task risk note (.harpia/tasks/current.md:187-188) states the scoped heading is the mitigation 'to be checked in review'; manual inspection confirms it, but the suite would stay green without it (loader coverage asserts non-empty/parseable bodies, e.g. tests/test_skill_loader.py:107-114 for selected production skills).
- References:
  - libraries/skills/spring-boot/SKILL.md:83
  - .harpia/tasks/current.md:86
  - .harpia/tasks/current.md:187
  - tests/test_skill_loader.py:107
- Violated criterion: Included item 3 (content completion: clearly scoped Kotlin applications section in spring-boot) as a regression-protected deliverable.
- Detail: The five new skill packages were pre-existing operator-validated content excluded from implementer rewriting, whereas the spring-boot section was authored under this task. MD-body pinning is normally out of pattern for this repository, which is why this is Low rather than higher; but the heading is load-bearing here because the shared spring-boot entity serves both Java and Kotlin plans and the heading is the only mechanism scoping the section's relevance.
- Potential solution: Add a minimal content assertion (loaded spring-boot body contains the 'Kotlin applications' heading and the Kotlin-plans-only sentence), consistent with the existing load_skill production-body checks. No content correction needed.
- position: 2

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 267.9010090068914
- Token usage: input: 1818; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.64; margin=0.4; probabilities: evidence_missing=0.24, reachable=0.64, unclear=0.07, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.59; margin=0.24; probabilities: defensive_only=0.35, overengineering=0.0, proportionate=0.59, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.56; margin=0.32; probabilities: aligned=0.56, mismatch=0.24, missing=0.18, unclear=0.02
