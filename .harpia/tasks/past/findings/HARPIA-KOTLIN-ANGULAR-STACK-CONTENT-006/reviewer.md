---
participant_id: reviewer
task_id: HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: ad7ad09942e17a3a86dde90f5f503b568bbcaebbcf10e328342093ce1e907081
findings:
- id: perimeter-test-files-beyond-authorized-list
  level: Informational
  position: 0
  summary: Three changed test files sit outside the task's literal permitted-files enumeration
  cause: The task's permitted-files section enumerates eight focused test files plus a Skills/MCP-listing catch-all bullet, but the delivered diff also modifies tests/test_skill_binding_mcp.py, tests/test_contextual_skill_planning.py, and tests/test_decide_stack.py, of which at least tests/test_decide_stack.py is not covered by the catch-all's literal wording (it pins decide-stack catalog candidates, not skill listing coverage for the five new skill ids).
  impact: 'Scope-accounting drift only: the extra changes are test-only expectation updates and new pins for the delivered catalog/registry behavior; no engine, schema, relation-type, or MCP contract file changed, and the architect gate recorded the diff as containing ''no prohibited files''.'
  potential_solution: Record the three files as an architect-adjudicated perimeter extension in the task record, mirroring the tests/test_storage_catalog_phase1.py correction entry, and in future cards either enumerate the decide-stack candidate-listing test alongside the catalog tests or state the catch-all broadly enough to cover catalog-entity expectation updates forced by catalog changes. No code change is required for this task.
  references:
  - tests/test_decide_stack.py:73
  - tests/test_decide_stack.py:84
  - tests/test_contextual_skill_planning.py:175
  - tests/test_skill_binding_mcp.py:227
  - .harpia/tasks/current.md:131
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: ad7ad09942e17a3a86dde90f5f503b568bbcaebbcf10e328342093ce1e907081

## Finding Informational — perimeter-test-files-beyond-authorized-list

- Level: Informational
- Position: 0
- Summary: Three changed test files sit outside the task's literal permitted-files enumeration
- Cause: The task's permitted-files section enumerates eight focused test files plus a Skills/MCP-listing catch-all bullet, but the delivered diff also modifies tests/test_skill_binding_mcp.py, tests/test_contextual_skill_planning.py, and tests/test_decide_stack.py, of which at least tests/test_decide_stack.py is not covered by the catch-all's literal wording (it pins decide-stack catalog candidates, not skill listing coverage for the five new skill ids).
- Impact: Scope-accounting drift only: the extra changes are test-only expectation updates and new pins for the delivered catalog/registry behavior; no engine, schema, relation-type, or MCP contract file changed, and the architect gate recorded the diff as containing 'no prohibited files'.
- Evidence: git diff HEAD shows tests/test_skill_binding_mcp.py (+31), tests/test_contextual_skill_planning.py (+19), and tests/test_decide_stack.py (+3) modified alongside the enumerated files. tests/test_decide_stack.py:73-87 adds the ('kotlin', ['spring-boot','ktor']) and ('typescript', ['express']) segments that its exact-match assertions (language_candidate_ids == expected languages; per-language framework segment equality) require once catalog/stacks/technologies.yml gains those entities, so the update is a forced stale-expectation fix of the same class the architect explicitly authorized for tests/test_storage_catalog_phase1.py after the first gate run ('Stale pinned expectation outside the original perimeter list').
- References:
  - tests/test_decide_stack.py:73
  - tests/test_decide_stack.py:84
  - tests/test_contextual_skill_planning.py:175
  - tests/test_skill_binding_mcp.py:227
  - .harpia/tasks/current.md:131
- Violated criterion: Permitted files section of HARPIA-KOTLIN-ANGULAR-STACK-CONTENT-006: 'Focused tests listed above' (the Included item 5 enumeration plus its Skills/MCP listing-coverage catch-all)
- Detail: Per-file assessment: (1) tests/test_skill_binding_mcp.py:227-256 pins list_skills applicability/classification for the four new definition skills and bind_skills materialization of angular-ssr; both surfaces are named in acceptance criterion 5 and in item 5's catch-all ('Skills/MCP listing coverage for the 5 new ids (list_skills, contextual search/load of angular-ssr) in the existing test files that already pin those surfaces'), so this file is defensibly within the written perimeter. (2) tests/test_contextual_skill_planning.py:175-192 pins contextual resolution and role compatibility of angular-ssr in the existing file that pins that surface; plausible under the same catch-all, though the surface is contextual planning rather than search/load strictly. (3) tests/test_decide_stack.py is not covered by the catch-all: its assertions pin decide_stack's catalog candidate listings (languages and per-language frameworks) rather than Skills/MCP listing for the five new skill ids, and the file is absent from the item 5 enumeration. However, without the update the pre-existing exact-match assertions at tests/test_decide_stack.py:84-87 fail against the 24-entity catalog, making the change mechanically forced by the approved catalog addition — identical in kind to the tests/test_storage_catalog_phase1.py correction the architect explicitly authorized and recorded after the first gate run. The architect gate record also states the diff was inspected and contained 'no prohibited files', so the scope authority adjudicated these files in-perimeter before reviewer launch. Net assessment: a procedural deviation from the literal permitted-files list with no behavioral scope broadening, recorded for scope-accounting accuracy rather than as a behavioral defect.
- Potential solution: Record the three files as an architect-adjudicated perimeter extension in the task record, mirroring the tests/test_storage_catalog_phase1.py correction entry, and in future cards either enumerate the decide-stack candidate-listing test alongside the catalog tests or state the catch-all broadly enough to cover catalog-entity expectation updates forced by catalog changes. No code change is required for this task.
- position: 0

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
