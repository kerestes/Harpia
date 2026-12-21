---
participant_id: reviewer-2
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 2908b1c12e2c11022a016b8d1b56fb10fed9bba5faa4975d726e9436f1ef7697
findings:
- id: reviewer2-001
  level: Medium
  position: 0
  summary: Default worktree creation derives Harpia identity and copies a foreign harness for a non-Harpia nested repository
  cause: create_worktree opts into automatic inheritance whenever resolve_local_instance(source_root) succeeds, but that resolver climbs to the nearest .harpia/project.yml in any ancestor directory and returns that ancestor as the source instance; no check requires the resolved instance directory to equal the Git source root, so a repository with no metadata of its own is treated as a Harpia source whenever any parent directory is a Harpia project.
  impact: A plain repository nested under a Harpia project (vendor checkout, submodule, monorepo child, or any repo below a directory where init was run) silently gains a derived .harpia/project.yml claiming the outer project's family as parent, receives a copy of the outer project's native harness into its worktree, and registers a coordination-index edge under the outer family, contradicting the generic-worktree guarantee for non-Harpia sources.
  potential_solution: If the strict reading is intended, require resolved_source.directory == source_root before setting automatic_inheritance (a one-condition change in create_worktree) and add a nested-repository regression test. If ancestor climbing is intended, record the operator decision, re-scope the non-Harpia criterion and risk wording, and document the identity/harness provenance in the receipt.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:654
  - src/harpia/engine/use_cases/create_worktree.py:657
  - src/harpia/config/project_origin.py:73
  - tests/test_worktree_preparation.py:181
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: reviewer2-002
  level: Low
  position: 1
  summary: Partially git-materialized Codex harness suppresses inheritance of the missing root and reports non-existent roots as preserved
  cause: _native_harness_present treats any single native root as full harness presence (any() over the Codex roots .codex and .agents), and the already-materialized branch reports every configured root in preserved_files regardless of whether the destination actually contains it.
  impact: When Git materialized only one of the two Codex roots, the derived worktree silently misses the parent's untracked root content (for example .codex) while the receipt lists that root under preserved_files, so the destination harness is incomplete and the reported created/preserved state is inaccurate.
  potential_solution: 'Decide per native root: copy only roots absent in the destination and mark each present root as preserved, or require all configured roots present before treating the harness as already materialized; in both cases report only paths that exist in the destination as preserved, and add a Codex partial-root test.'
  references:
  - src/harpia/engine/use_cases/create_worktree.py:448
  - src/harpia/engine/use_cases/create_worktree.py:528
  - src/harpia/engine/use_cases/create_worktree.py:530
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: reviewer2-003
  level: Informational
  position: 2
  summary: External-directory floor keyed on the architect permission profile also changes the planner's native rendering
  cause: 'The resolver clamp and both materialization renderings branch on the ''architect'' permission profile, and the planner shares that profile (PLANNER_PERMISSION_PROFILE = ''architect'' at src/harpia/agents/materialization.py:1220, used at line 1441; libraries/agents/planner.md declares permission_profile: architect).'
  impact: The planner agent's materialized OpenCode rules change from external_directory deny to ask and its instruction body gains the external_directory disclosure line alongside the architect; no test locks the planner's rendering, so the floor's blast radius beyond the architect agent is undeclared and unverified.
  potential_solution: Record the operator decision on whether the floor is profile-level (covering the planner) or architect-agent-specific, then either add a planner rendering assertion or narrow the branch key accordingly.
  references:
  - src/harpia/agents/materialization.py:1220
  - src/harpia/agents/materialization.py:425
  - src/harpia/permissions/resolver.py:929
  - libraries/agents/planner.md:6
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 2908b1c12e2c11022a016b8d1b56fb10fed9bba5faa4975d726e9436f1ef7697

## Finding Medium — reviewer2-001

- Level: Medium
- Position: 0
- Summary: Default worktree creation derives Harpia identity and copies a foreign harness for a non-Harpia nested repository
- Cause: create_worktree opts into automatic inheritance whenever resolve_local_instance(source_root) succeeds, but that resolver climbs to the nearest .harpia/project.yml in any ancestor directory and returns that ancestor as the source instance; no check requires the resolved instance directory to equal the Git source root, so a repository with no metadata of its own is treated as a Harpia source whenever any parent directory is a Harpia project.
- Impact: A plain repository nested under a Harpia project (vendor checkout, submodule, monorepo child, or any repo below a directory where init was run) silently gains a derived .harpia/project.yml claiming the outer project's family as parent, receives a copy of the outer project's native harness into its worktree, and registers a coordination-index edge under the outer family, contradicting the generic-worktree guarantee for non-Harpia sources.
- Evidence: Isolated probe (script probe_nested_source.py in /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001/, fixtures under its probe/ directory): a plain git repo at outer/vendor/lib with no .harpia of its own produced result.preparation=copy, family_id=fam_b..., derived_from_instance_id=inst_b... (the outer project's instance), harness=OpenCode, coordination=registered, destination .harpia/project.yml created, and outer's .opencode/agents/outer.md copied byte-identically into the new worktree.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:654
  - src/harpia/engine/use_cases/create_worktree.py:657
  - src/harpia/config/project_origin.py:73
  - tests/test_worktree_preparation.py:181
- Violated criterion: Acceptance criterion 'A non-Harpia source remains a generic Git worktree without Harpia identity or harness inheritance', together with the task risk 'A source without a valid .harpia/project.yml is intentionally generic, even if native harness directories happen to exist.'
- Detail: The default (preparation 'none') flow previously never inspected Harpia state; this change adds an opt-in keyed on resolve_local_instance succeeding. That resolver's documented contract climbs from the supplied path through all parents to the nearest .harpia/project.yml, and create_worktree never verifies that the resolved instance directory is the Git toplevel it is creating a worktree from. The demonstrated behavior therefore derives identity from a project the source repository does not belong to. There is a wording tension in the task: 'Detect a valid source Harpia project through its nearest valid .harpia/project.yml' can be read as sanctioning the ancestor climb, while the risks statement defines a source without a valid .harpia/project.yml as intentionally generic. Under the risks-statement reading (the source repository's own metadata), the probe is a contract breach; under the ancestor reading it is at minimum an undeclared behavior change with cross-project data injection. The engine tests exercise only two topologies (plain repo with no Harpia ancestor, and source with its own project.yml at its root), so the nested case is neither tested nor adjudicated. The explicit prepare modes share the same resolution, but there the user asked for Harpia preparation; the new consequence is that the no-flag default silently becomes non-generic for this topology.
- Potential solution: If the strict reading is intended, require resolved_source.directory == source_root before setting automatic_inheritance (a one-condition change in create_worktree) and add a nested-repository regression test. If ancestor climbing is intended, record the operator decision, re-scope the non-Harpia criterion and risk wording, and document the identity/harness provenance in the receipt.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 720.7603639981244
- Token usage: input: 2285; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.92; probabilities: conflict=0.02, outside=0.03, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.79; probabilities: evidence_missing=0.08, reachable=0.87, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.95, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.88; margin=0.77; probabilities: aligned=0.88, mismatch=0.11, missing=0.01, unclear=0.0

## Finding Low — reviewer2-002

- Level: Low
- Position: 1
- Summary: Partially git-materialized Codex harness suppresses inheritance of the missing root and reports non-existent roots as preserved
- Cause: _native_harness_present treats any single native root as full harness presence (any() over the Codex roots .codex and .agents), and the already-materialized branch reports every configured root in preserved_files regardless of whether the destination actually contains it.
- Impact: When Git materialized only one of the two Codex roots, the derived worktree silently misses the parent's untracked root content (for example .codex) while the receipt lists that root under preserved_files, so the destination harness is incomplete and the reported created/preserved state is inaccurate.
- Evidence: Isolated probe (script probe_codex_partial.py in /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001/): source with git-tracked .agents/shared.md and untracked .codex/agents/codex-only.md produced result.preparation=copy, preserved_files=['.codex','.agents'], created_files=['.harpia/project.yml']; the target worktree had no .codex at all and .codex/agents/codex-only.md was never copied.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:448
  - src/harpia/engine/use_cases/create_worktree.py:528
  - src/harpia/engine/use_cases/create_worktree.py:530
- Violated criterion: Acceptance criterion 'The destination inherits the parent native harness only when the Git worktree did not already materialize it; an already-present harness is preserved without inspection or replacement': Git materialized only part of the harness, yet the unmaterialized root is neither inherited nor reported, and a path that does not exist is reported as preserved.
- Detail: The operator decision that presence is the approved guarantee covers a harness Git fully materialized; a partially present two-root harness is a definitional gap the implementation resolves silently in the direction of skipping inheritance. The preserved_files inaccuracy stands regardless of that interpretation: reporting target/.codex as preserved when it does not exist is factually wrong output in the worktree receipt (both CLI and MCP surface preserved_files). The OpenCode and Claude Code single-root cases are unaffected because presence and copying cover the same single path. The tests cover only the single-root OpenCode case (test_default_worktree_keeps_git_materialized_harness_without_inspecting_parent), so the multi-root partial case is untested.
- Potential solution: Decide per native root: copy only roots absent in the destination and mark each present root as preserved, or require all configured roots present before treating the harness as already materialized; in both cases report only paths that exist in the destination as preserved, and add a Codex partial-root test.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 642.7638169989223
- Token usage: input: 1957; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.86; probabilities: aligned=0.92, inconsistent=0.06, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.78; probabilities: evidence_missing=0.08, reachable=0.86, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

## Finding Informational — reviewer2-003

- Level: Informational
- Position: 2
- Summary: External-directory floor keyed on the architect permission profile also changes the planner's native rendering
- Cause: The resolver clamp and both materialization renderings branch on the 'architect' permission profile, and the planner shares that profile (PLANNER_PERMISSION_PROFILE = 'architect' at src/harpia/agents/materialization.py:1220, used at line 1441; libraries/agents/planner.md declares permission_profile: architect).
- Impact: The planner agent's materialized OpenCode rules change from external_directory deny to ask and its instruction body gains the external_directory disclosure line alongside the architect; no test locks the planner's rendering, so the floor's blast radius beyond the architect agent is undeclared and unverified.
- Evidence: Code reading: profile-keyed branches at src/harpia/agents/materialization.py:425 and src/harpia/agents/materialization.py:845 plus the resolver clamp at src/harpia/permissions/resolver.py:929 apply to every plan whose profile is 'architect'; the planner builds its plan with PLANNER_PERMISSION_PROFILE at src/harpia/agents/materialization.py:1441; a grep of tests/ for external_directory shows no planner-scoped assertion, so no test distinguishes intended from unintended planner behavior.
- References:
  - src/harpia/agents/materialization.py:1220
  - src/harpia/agents/materialization.py:425
  - src/harpia/permissions/resolver.py:929
  - libraries/agents/planner.md:6
- Violated criterion: Scope statement in the pre-review correction amendment: 'Retain the architect-only mandatory semantic floor of external_directory: ask; do not broaden it' — keyed on the permission profile rather than the architect agent, the rendering change silently extends to the planner without a recorded decision or test.
- Detail: Permission semantics are profile-owned, so applying the floor at the profile level is internally coherent and may well be the intended reading of 'the architect's semantic permission plan'; this finding is a blast-radius disclosure, not a demonstrated misbehavior. Two facts make it worth recording: the amendment's wording says architect-only while the implementation is architect-profile-wide, and the planner's deny-to-ask rendering change is invisible to the test suite (the new tests assert only resolve_agent_plan('architect') and plan_stack_agent_materialization output), so a future narrowing or widening of the branch would go unobserved for the planner. If the planner is expected to keep external_directory deny, the branch must key on the agent plan rather than the profile; if the floor is profile-level, that decision should be recorded and a planner assertion added.
- Potential solution: Record the operator decision on whether the floor is profile-level (covering the planner) or architect-agent-specific, then either add a planner rendering assertion or narrow the branch key accordingly.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 259.14259199635126
- Token usage: input: 1995; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.83; probabilities: aligned=0.89, inconsistent=0.06, insufficient=0.04, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.69; margin=0.47; probabilities: conflict=0.08, outside=0.22, unclear=0.01, within=0.69
  - reachability: choice=reachable; dominant_probability=0.66; margin=0.45; probabilities: evidence_missing=0.21, reachable=0.66, unclear=0.09, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.83; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.9, scope_expansion=0.07, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.55; margin=0.25; probabilities: aligned=0.55, mismatch=0.3, missing=0.11, unclear=0.04
