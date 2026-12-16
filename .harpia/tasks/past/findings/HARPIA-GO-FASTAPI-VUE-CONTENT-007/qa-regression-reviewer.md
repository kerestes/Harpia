---
participant_id: qa-regression-reviewer
task_id: HARPIA-GO-FASTAPI-VUE-CONTENT-007
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 1de1cb0f4e7731253a78b174ebf6f9056d25a80da353b9dce439c7f82d944b31
findings:
- id: QA-007-RECIPIENT-PIN
  level: Medium
  position: 0
  summary: No test pins the exact stack_recipients for go, fastapi, or vue; a recipient swap would pass the updated suite.
  cause: The only recipient assertion covering the new skills is generic (nonempty and known-agent subset), and the new approved-plan matrix asserts skill_ids only, never the recipient-to-agent intersection that implement_stack enforces.
  impact: A plausible wiring defect (e.g. vue routed to backend-developer instead of frontend-developer, or fastapi/go routed away from backend-developer) would survive the recorded 1654-test pass and only fail at implement_stack time for the intended plan, after promotion.
  potential_solution: Pin exact recipients for the three new definition skills (go/fastapi -> [backend-developer], vue -> [frontend-developer]) in the content-contract or agent-routing tests, and/or extend the framework routing parameterization to (python, fastapi) and a vue frontend case mirroring the existing django/symfony assertions; then rerun the architect full suite once if tests change the frozen evidence.
  references:
  - tests/test_agent_routing_phase3.py:80
  - tests/test_agent_routing_phase3.py:94
  - tests/test_approved_stack_planning.py:492
  - libraries/skills/registry.yml:521
  - libraries/skills/registry.yml:616
  - libraries/skills/registry.yml:791
  - .harpia/tasks/current.md:135
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: QA-007-README-COUNT-PIN
  level: Low
  position: 1
  summary: README 84-skill counts are correct today but unpinned; a revert to 80 in any README would pass the suite.
  cause: Tests pin 84 in the registry, loader, and packaging assertions and pin the libraries/skills/README row-id set, but no test asserts the numeric count text in the three root READMEs or the 'exactly 84' sentence in libraries/skills/README.md, and the readme-matches-registry test checks classification/description columns only for a fixed subset of older skill ids.
  impact: 'Documentation drift: a stale 80 (or a wrong classification/description row for a new skill) in README.md, README.pt-BR.md, README.fr.md, or libraries/skills/README.md would ship undetected despite the acceptance criterion requiring README/registry agreement, misleading users about the exposed catalog size.'
  potential_solution: Add a small assertion that each root README states 84 skills and libraries/skills/README.md states exactly 84 resources (or derive the expected number from the registry length), and include go/fastapi/vue/vue-ssr in the readme row classification/description check; no production behavior change is needed.
  references:
  - README.md:113
  - README.pt-BR.md:79
  - README.fr.md:79
  - libraries/skills/README.md:135
  - tests/test_skill_loader.py:83
  - tests/test_skill_content_contract.py:54
  - tests/test_skill_packaging.py:96
  - .harpia/tasks/current.md:252
  - .harpia/tasks/current.md:137
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-GO-FASTAPI-VUE-CONTENT-007
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 1de1cb0f4e7731253a78b174ebf6f9056d25a80da353b9dce439c7f82d944b31

## Finding Medium — QA-007-RECIPIENT-PIN

- Level: Medium
- Position: 0
- Summary: No test pins the exact stack_recipients for go, fastapi, or vue; a recipient swap would pass the updated suite.
- Cause: The only recipient assertion covering the new skills is generic (nonempty and known-agent subset), and the new approved-plan matrix asserts skill_ids only, never the recipient-to-agent intersection that implement_stack enforces.
- Impact: A plausible wiring defect (e.g. vue routed to backend-developer instead of frontend-developer, or fastapi/go routed away from backend-developer) would survive the recorded 1654-test pass and only fail at implement_stack time for the intended plan, after promotion.
- Evidence: Registry currently has correct values (libraries/skills/registry.yml:521 go [backend-developer], :616 fastapi [backend-developer], :791 vue [frontend-developer]), verified by direct read. But grep of tests/*.py for go/fastapi/vue recipient assertions found none. tests/test_agent_routing_phase3.py:80-87 test_all_automatic_skills_declare_recipients asserts only stack_recipients nonempty and subset of known agents for any skill with applies_to, which a swapped-but-known recipient satisfies. tests/test_agent_routing_phase3.py:94-104 exact recipient routing assertions are parametrized only for (python,django), (php,symfony), (php,laravel). tests/test_approved_stack_planning.py:492-510 new matrix asserts resolved skill_ids tuples only. No implement_stack test in the suite exercises a go, fastapi, or vue plan (implement_stack tests use python plans).
- References:
  - tests/test_agent_routing_phase3.py:80
  - tests/test_agent_routing_phase3.py:94
  - tests/test_approved_stack_planning.py:492
  - libraries/skills/registry.yml:521
  - libraries/skills/registry.yml:616
  - libraries/skills/registry.yml:791
  - .harpia/tasks/current.md:135
- Violated criterion: Acceptance criterion: 'New packages pass registry/package/content-contract validation and load from the wheel; recipients match the plan shapes.' (.harpia/tasks/current.md:135-136)
- Detail: The current registry values are correct, so this is an evidence-quality defect, not a current behavior defect. The QA question is whether the recorded evidence distinguishes correct wiring from a plausible defect. For recipients it does not: swapping vue's recipient to backend-developer (or go/fastapi to frontend-developer) keeps the generic nonempty/known test green, keeps every updated exact-skill_ids matrix assertion green, keeps content-contract selector assertions green (they check classification, approved-plan activation, source path, and entity selector, not recipients), and keeps the wheel test green. The behavioral consequence only appears where recipients are consumed as an intersection with selected agents in implement_stack, a boundary no new-stack test exercises. The architect's recorded full-suite pass (1654 passed) therefore cannot prove this sub-criterion for the three new skills. A minimal exact pin closes the gap without new infrastructure.
- Potential solution: Pin exact recipients for the three new definition skills (go/fastapi -> [backend-developer], vue -> [frontend-developer]) in the content-contract or agent-routing tests, and/or extend the framework routing parameterization to (python, fastapi) and a vue frontend case mirroring the existing django/symfony assertions; then rerun the architect full suite once if tests change the frozen evidence.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 294.85442499571946
- Token usage: input: 2168; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=evidence_missing; dominant_probability=0.62; margin=0.28; probabilities: evidence_missing=0.62, reachable=0.34, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — QA-007-README-COUNT-PIN

- Level: Low
- Position: 1
- Summary: README 84-skill counts are correct today but unpinned; a revert to 80 in any README would pass the suite.
- Cause: Tests pin 84 in the registry, loader, and packaging assertions and pin the libraries/skills/README row-id set, but no test asserts the numeric count text in the three root READMEs or the 'exactly 84' sentence in libraries/skills/README.md, and the readme-matches-registry test checks classification/description columns only for a fixed subset of older skill ids.
- Impact: Documentation drift: a stale 80 (or a wrong classification/description row for a new skill) in README.md, README.pt-BR.md, README.fr.md, or libraries/skills/README.md would ship undetected despite the acceptance criterion requiring README/registry agreement, misleading users about the exposed catalog size.
- Evidence: Verified by direct read/grep that all four READMEs currently say 84 (README.md:113, README.pt-BR.md:79, README.fr.md:79, libraries/skills/README.md:135) and that registry/catalog counts are 84 (53 definition/15 identity/16 contextual) and 27 entities/11 relations. Grep of tests/*.py for the README count text found no assertion: the 84 pins are tests/test_skill_content_contract.py:59, tests/test_skill_loader.py:589, tests/test_skill_packaging.py:96 (registry-derived), and tests/test_skill_loader.py:83-93 checks only that readme row ids equal registry ids and checks classification/description only for updated_skill_ids (lines 94-106, none of them new). The packaging test's wheel equality (tests/test_skill_packaging.py:103) compares file sets, not README numeric text. Architect evidence records counts 'verified by parsing' for registry/catalog, not a repeatable README assertion.
- References:
  - README.md:113
  - README.pt-BR.md:79
  - README.fr.md:79
  - libraries/skills/README.md:135
  - tests/test_skill_loader.py:83
  - tests/test_skill_content_contract.py:54
  - tests/test_skill_packaging.py:96
  - .harpia/tasks/current.md:252
  - .harpia/tasks/current.md:137
- Violated criterion: Acceptance criterion: 'Registry, packaging test, and READMEs agree on 84 skills / 27 entities / 11 relations; no stale pins remain under tests/.' (.harpia/tasks/current.md:137-138)
- Detail: Current state agrees, confirmed by direct inspection and an independent count parse (84 skills: 53/15/16; 27 entities; 11 relations). The gap is repeatability: the 84/27/11 numbers are pinned where they originate (registry/catalog/packaging), but the README-facing half of the criterion has no automated oracle. Reverting any root README to '80 skills' or editing the libraries README 'exactly 84' sentence, or giving a new skill a wrong classification column in the libraries index table, would not fail any test in the recorded suite. This is documentation-only impact, hence Low, but it is exactly the stale-pin class the task's risk section (exact-order/count pins, card-006 lesson) set out to avoid.
- Potential solution: Add a small assertion that each root README states 84 skills and libraries/skills/README.md states exactly 84 resources (or derive the expected number from the registry length), and include go/fastapi/vue/vue-ssr in the readme row classification/description check; no production behavior change is needed.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 246.03103600384202
- Token usage: input: 2198; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.92; probabilities: conflict=0.0, outside=0.04, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.76; probabilities: evidence_missing=0.09, reachable=0.85, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.88; margin=0.82; probabilities: defensive_only=0.06, overengineering=0.0, proportionate=0.88, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, mismatch=0.05, missing=0.01, unclear=0.0
