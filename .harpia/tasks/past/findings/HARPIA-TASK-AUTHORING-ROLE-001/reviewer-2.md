---
participant_id: reviewer-2
task_id: HARPIA-TASK-AUTHORING-ROLE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 7d698bc23298cccbe07e054457268ada4f69e2ab370820343c312c8cbe93a3bc
findings:
- id: R2-001
  level: Informational
  position: 0
  summary: Updated OBJ-003 projection assertion pins task-authoring's new classification but leaves the AC1 applies_to/activation contract unpinned
  cause: The OBJ-003 test edit adds only `assert by_id["task-authoring"].classification == "definition"` (tests/test_skill_loader.py:640). Unlike the neighboring assertions for angular-ssr and vue-ssr in the same test (lines 642-644), it does not pin applies_to or the activation tuple, and the generic role-binding test (tests/test_agent_skill_bindings.py:196-200) checks only that 'role' is present and 'task' is absent — never that 'approved-plan' is absent.
  impact: 'No delivered defect: the registry entry is correct (definition, activations [''role''], empty applies_to) as confirmed by supplemental probe. The gap is regression protection only: a later edit adding stack selectors plus ''approved-plan'' activation to task-authoring would pass the updated tests, and would be caught only where approved-stack tests pin exact resolved skill sets for their covered entities; for other entities task-authoring could silently become auto-selected as a stack skill contrary to the operator decision, with the suite still green.'
  potential_solution: 'Pin the remaining AC1 fields alongside the existing classification assertion: add `assert by_id["task-authoring"].applies_to == ()` and `assert by_id["task-authoring"].activations == ("role",)` in tests/test_skill_loader.py next to line 640, mirroring the angular-ssr/vue-ssr pins at lines 642-644. Because test files are frozen after the architect''s passing suite, applying this now would require architect authorization and a new full-suite run; alternatively record it as deferred test hardening for the already-planned operational follow-up and accept that the suite does not guard the applies_to clause in the interim.'
  references:
  - tests/test_skill_loader.py:640
  - tests/test_skill_loader.py:642-644
  - tests/test_agent_skill_bindings.py:196-200
  - libraries/skills/registry.yml:459-464
  - .harpia/tasks/current.md:85
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-TASK-AUTHORING-ROLE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 7d698bc23298cccbe07e054457268ada4f69e2ab370820343c312c8cbe93a3bc

## Finding Informational — R2-001

- Level: Informational
- Position: 0
- Summary: Updated OBJ-003 projection assertion pins task-authoring's new classification but leaves the AC1 applies_to/activation contract unpinned
- Cause: The OBJ-003 test edit adds only `assert by_id["task-authoring"].classification == "definition"` (tests/test_skill_loader.py:640). Unlike the neighboring assertions for angular-ssr and vue-ssr in the same test (lines 642-644), it does not pin applies_to or the activation tuple, and the generic role-binding test (tests/test_agent_skill_bindings.py:196-200) checks only that 'role' is present and 'task' is absent — never that 'approved-plan' is absent.
- Impact: No delivered defect: the registry entry is correct (definition, activations ['role'], empty applies_to) as confirmed by supplemental probe. The gap is regression protection only: a later edit adding stack selectors plus 'approved-plan' activation to task-authoring would pass the updated tests, and would be caught only where approved-stack tests pin exact resolved skill sets for their covered entities; for other entities task-authoring could silently become auto-selected as a stack skill contrary to the operator decision, with the suite still green.
- Evidence: Diff shows tests/test_skill_loader.py:640 asserts only classification while lines 642-644 pin `applies_to == ()` for the two ssr skills in the same projection; the registry entry (libraries/skills/registry.yml:459-464) holds definition / [role] / applies_to []. Supplemental probe /tmp/opencode/HARPIA-TASK-AUTHORING-ROLE-001/reviewer-2/probe.py (25 checks, overall PASS) verified the delivered state and that stack planning validation skips task-authoring (empty applies_to), so the finding is coverage-only, not behavioral.
- References:
  - tests/test_skill_loader.py:640
  - tests/test_skill_loader.py:642-644
  - tests/test_agent_skill_bindings.py:196-200
  - libraries/skills/registry.yml:459-464
  - .harpia/tasks/current.md:85
- Violated criterion: Acceptance criteria checklist item 1 of HARPIA-TASK-AUTHORING-ROLE-001: the task-authoring entry must have classification definition, include role in activations, and keep applies_to [] — the delivery satisfies all three, but the OBJ-003 test updates make only the classification half and the role-membership half observable in the suite; the 'applies_to remains []' clause has no pinned oracle.
- Detail: I verified the full change independently: the six-file diff (+9/-6) is within the permitted list with no engine, context, or signed-header edits; the registry entry validates (definition, activations [role], applies_to [], compatible_roles omitted and therefore defaulting to [] exactly like other definition entries); [role] without approved-plan is a sound and conservative choice matching existing definition precedents (test-driven-development, context-maintenance, project-discovery) and is doubly fail-closed against stack selection because planning skips entries with empty applies_to and would raise on non-empty applies_to without approved-plan activation (src/harpia/skills/planning.py:77-87, 248-255). Composition accepts task-authoring as a role definition skill (_validate_role_skills via resolve_skill_plan), agent registries and architect.md frontmatter agree in order, the skills README row matches registry classification and the SKILL.md frontmatter description with the total still 86, the contextual projection is exactly 15 with task-authoring absent, and materialization planning carries .opencode/skills/task-authoring/SKILL.md into the target (the task-authoring package has no references/ files, matching every other skill). The accepted consequence is real and coherent: SkillLoader.load_contextual and contextual resolution now reject task-authoring ('Skill ID is not contextual'), and no test or distributable doc relies on the old contextual/loadable status (libraries/ contains no load_skill/search_skills mentions; test_architect_cycle_contract.py reads the SKILL.md path directly). Within that otherwise exact pinning, the single uncovered half of AC1 is the applies_to clause: the same test that was updated already demonstrates the pinning pattern (angular-ssr/vue-ssr applies_to assertions at lines 642-644), so the omission is a narrow, concrete evidence gap in the changed test rather than a request for broad new coverage. A hypothetical drift to definition+[role, approved-plan]+non-empty applies_to is exactly the state the operator decision forbids and the state no updated assertion rejects.
- Potential solution: Pin the remaining AC1 fields alongside the existing classification assertion: add `assert by_id["task-authoring"].applies_to == ()` and `assert by_id["task-authoring"].activations == ("role",)` in tests/test_skill_loader.py next to line 640, mirroring the angular-ssr/vue-ssr pins at lines 642-644. Because test files are frozen after the architect's passing suite, applying this now would require architect authorization and a new full-suite run; alternatively record it as deferred test hardening for the already-planned operational follow-up and accept that the suite does not guard the applies_to clause in the interim.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_budget_exceeded
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none
