---
participant_id: reviewer
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 1a2df10e29b553489ec36d88a181537388ae417ea06c4dc838565d1092bf1fd0
findings:
- id: RVW-001
  level: Medium
  position: 0
  summary: Project-policy outside-write deny lowers the architect's mandatory external_directory floor below ask in both the semantic plan and the native representation.
  cause: The architect clamp in build_effective_permission_plan only raises 'allow' to 'requires_confirmation' and lets 'deny' pass through (src/harpia/permissions/resolver.py:921-930), and the materialization architect branch forces 'ask' only when the permission is exactly 'requires_confirmation' (src/harpia/agents/materialization.py:424-435).
  impact: 'For a project policy with filesystem_outside_write=''deny'' (a schema-valid Permission value already exercised by tests), the effective architect plan exposes outside_write_permission=''deny'', the OpenCode rule becomes external_directory deny, and the disclosed instruction line says ''external_directory: deny'', hard-denying external-directory access instead of the mandated confirmation floor. The negative boundary is untested, so the floor guarantee silently degrades on this configuration.'
  potential_solution: Raise deny to 'requires_confirmation' for the architect profile in build_effective_permission_plan (mirroring the existing allow clamp or the protected-minimum promotion pattern), keeping the materialization forcing condition as a backstop; alternatively obtain an explicit operator ruling that project-policy deny may override the architect floor and amend criterion 1/OBJ-001 accordingly. In either case add a negative test for architect + filesystem_outside_write='deny' asserting both plan.outside_write_permission and the OpenCode rule/instruction line.
  references:
  - src/harpia/permissions/resolver.py:921-930
  - src/harpia/agents/materialization.py:424-435
  - src/harpia/agents/materialization.py:845-851
  - .harpia/tasks/current.md:39-41
  - .harpia/tasks/current.md:52-53
  - .harpia/tasks/current.md:99-102
  - .harpia/tasks/current.md:168-169
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: RVW-003
  level: Medium
  position: 2
  summary: Partial native-harness presence (Codex .agents materialized without .codex) suppresses inheritance of the absent root and misreports preserved/copy outcomes.
  cause: _native_harness_present collapses multi-root presence with any(...)-over-roots (src/harpia/engine/use_cases/create_worktree.py:448-453); when any root exists the automatic branch copies nothing and reports every harness root as preserved regardless of existence (src/harpia/engine/use_cases/create_worktree.py:527-533).
  impact: 'For the Codex harness (roots .codex and .agents), a Git worktree that materializes only .agents leaves the destination without .codex entirely: the parent''s .codex customizations are silently not inherited even though Git never materialized that root, defeating the inheritance objective for partially tracked harness layouts. The same branch reports preparation=''copy'' when no harness file was copied and lists a non-existent .codex under preserved_files, an inaccurate outcome for CLI/MCP consumers of WorktreeResult.'
  potential_solution: 'Make harness presence root-granular: treat each entry of _NATIVE_HARNESS_ROOTS independently, copying missing roots and preserving present ones without inspecting them, and report preserved/created paths (and the effective preparation value, or an explicit ''inherited/preserved'' disclosure) accurately; alternatively record an explicit operator decision that any-root presence suppresses all inheritance and adjust criterion 4''s wording. Add a Codex partial-presence test covering inheritance of the absent root, preservation of the present root, and the reported outcome fields.'
  references:
  - src/harpia/engine/use_cases/create_worktree.py:448-453
  - src/harpia/engine/use_cases/create_worktree.py:527-538
  - src/harpia/engine/use_cases/create_worktree.py:720-722
  - .harpia/tasks/current.md:60-64
  - .harpia/tasks/current.md:108-112
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: RVW-002
  level: Low
  position: 1
  summary: Valid Harpia parents without exactly one supported persisted harness silently fall back to generic worktrees with no derived identity, a state the acceptance criteria do not define.
  cause: Automatic inheritance and the coupled identity derivation are gated on len(harnesses) == 1 and harnesses[0] in _SUPPORTED_HARNESSES (src/harpia/engine/use_cases/create_worktree.py:654-669); when the gate does not match, source_instance stays None and the request takes the generic early return (src/harpia/engine/use_cases/create_worktree.py:717-718).
  impact: A valid Harpia parent declaring two harnesses or one unsupported harness gets no derived .harpia/project.yml, no harness inheritance, and no coordination registration, silently; if the parent tracks its project.yml, the destination keeps the parent's instance identity verbatim, the shared-instance collision the task eliminates for the single-harness case. The same parents fail loudly under explicit preparation modes ('must declare exactly one harness', create_worktree.py:641-651), so the default path is the only silent one.
  potential_solution: Either derive and write the destination identity (and attempt coordination registration) for every valid Harpia parent while gating only harness inheritance on the one-supported-harness condition, or record an explicit operator decision that 'valid Harpia parent' in criterion 3 means 'parent with exactly one persisted supported harness' and amend the criterion text; add coverage for multi-harness and unsupported-harness parents asserting whichever behavior is approved.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:654-669
  - src/harpia/engine/use_cases/create_worktree.py:717-718
  - src/harpia/engine/use_cases/create_worktree.py:641-651
  - .harpia/tasks/current.md:45-47
  - .harpia/tasks/current.md:105-107
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 1a2df10e29b553489ec36d88a181537388ae417ea06c4dc838565d1092bf1fd0

## Finding Medium — RVW-001

- Level: Medium
- Position: 0
- Summary: Project-policy outside-write deny lowers the architect's mandatory external_directory floor below ask in both the semantic plan and the native representation.
- Cause: The architect clamp in build_effective_permission_plan only raises 'allow' to 'requires_confirmation' and lets 'deny' pass through (src/harpia/permissions/resolver.py:921-930), and the materialization architect branch forces 'ask' only when the permission is exactly 'requires_confirmation' (src/harpia/agents/materialization.py:424-435).
- Impact: For a project policy with filesystem_outside_write='deny' (a schema-valid Permission value already exercised by tests), the effective architect plan exposes outside_write_permission='deny', the OpenCode rule becomes external_directory deny, and the disclosed instruction line says 'external_directory: deny', hard-denying external-directory access instead of the mandated confirmation floor. The negative boundary is untested, so the floor guarantee silently degrades on this configuration.
- Evidence: Supplemental probe in isolated workspace /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001/reviewer_probe.py (synthetic fixtures, repo imported read-only) with ProjectPolicy.free_with_git_restrictions().model_copy(update={'filesystem_outside_write': 'deny'}) and profile 'architect': outside_write_permission='deny', OpenCode rules contain {'action': 'external_directory', 'resource': '*', 'effect': 'deny'}, agent content contains the line '- `external_directory`: deny'. Control runs confirmed the floor holds with no policy ('ask' rule) and non-architect default external writes remain 'requires_confirmation'.
- References:
  - src/harpia/permissions/resolver.py:921-930
  - src/harpia/agents/materialization.py:424-435
  - src/harpia/agents/materialization.py:845-851
  - .harpia/tasks/current.md:39-41
  - .harpia/tasks/current.md:52-53
  - .harpia/tasks/current.md:99-102
  - .harpia/tasks/current.md:168-169
- Violated criterion: Acceptance criterion 1: 'The effective architect plan always exposes the semantic external_directory: ask minimum for supported harnesses where the capability is represented, and never lowers it to deny solely because of role metadata.' Also OBJ-001 ('mandatory semantic minimum of external_directory: ask'), the included-work sentence ('never reduce the mandatory external-directory floor below ask'), and the risks note ('the semantic architect minimum remains external_directory: ask').
- Detail: The criterion's first clause ('always exposes the semantic ask minimum') and the objective language ('mandatory semantic minimum', 'never reduce ... below ask', 'remains external_directory: ask') are unconditional, and the delivered clamp enforces only the upper side: a project policy of 'allow' is pulled down to 'requires_confirmation' (and covered by test_architect_external_directory_floor_overrides_project_allow), while a policy of 'deny' passes through and both declared exposure surfaces (semantic plan field and native representation: OpenCode rule plus the new _permission_instructions disclosure) show 'deny'. The task text is consistent with a one-directional floor: systemic denials to retain are enumerated as secrets, installed resources, and protected paths (exercised via separate rules and path guards, which remain intact per test_architect_external_directory_floor_does_not_remove_systemic_guards), and project-policy outside-write deny is not among them. The counter-reading rests on the second clause of criterion 1 ('solely because of role metadata'), under which policy-driven deny would be legitimate; however that clause explains the observed role-metadata defect and does not negate 'always exposes', and the risks-section statement has no carve-out. The codebase's own pattern for mandatory minimums supports the raising direction: _operation_permissions promotes project deny to 'allow' for protected operations and records it in minimum_conflicts (src/harpia/permissions/resolver.py:753-757), e.g. git.inspection survives project deny (test_minimum_git_inspection_survives_project_deny_for_every_profile). The reachability of the configuration is established: Permission = Literal['allow', 'approve', 'deny'] (src/harpia/config/project_config.py:25) and test_outside_denials_preserve_repository_filesystem_allow (tests/test_agent_permissions.py:668-686) already builds a policy with filesystem_outside_write='deny'. No test covers architect + deny policy on either exposure surface. Note the floor is disclosure/semantic only: outside_write_capability is False for the architect role baseline (resolver.py:961), so actual external writes stay denied regardless; the violation is over-restriction of the declared floor, not a permission widening.
- Potential solution: Raise deny to 'requires_confirmation' for the architect profile in build_effective_permission_plan (mirroring the existing allow clamp or the protected-minimum promotion pattern), keeping the materialization forcing condition as a backstop; alternatively obtain an explicit operator ruling that project-policy deny may override the architect floor and amend criterion 1/OBJ-001 accordingly. In either case add a negative test for architect + filesystem_outside_write='deny' asserting both plan.outside_write_permission and the OpenCode rule/instruction line.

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

## Finding Medium — RVW-003

- Level: Medium
- Position: 2
- Summary: Partial native-harness presence (Codex .agents materialized without .codex) suppresses inheritance of the absent root and misreports preserved/copy outcomes.
- Cause: _native_harness_present collapses multi-root presence with any(...)-over-roots (src/harpia/engine/use_cases/create_worktree.py:448-453); when any root exists the automatic branch copies nothing and reports every harness root as preserved regardless of existence (src/harpia/engine/use_cases/create_worktree.py:527-533).
- Impact: For the Codex harness (roots .codex and .agents), a Git worktree that materializes only .agents leaves the destination without .codex entirely: the parent's .codex customizations are silently not inherited even though Git never materialized that root, defeating the inheritance objective for partially tracked harness layouts. The same branch reports preparation='copy' when no harness file was copied and lists a non-existent .codex under preserved_files, an inaccurate outcome for CLI/MCP consumers of WorktreeResult.
- Evidence: Supplemental probe (isolated /tmp workspace, reviewer_probe.py P2): source with tracked .agents/agents/tracked.md, untracked .codex/agents/parent-only.md, harnesses ['Codex']; default create_worktree returned preparation='copy', preserved_files=['.codex', '.agents'] (the destination contains no .codex), created_files=['.harpia/project.yml'], and dest .codex present: False. The single-root OpenCode happy path copied parent customizations byte-identically in the same run.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:448-453
  - src/harpia/engine/use_cases/create_worktree.py:527-538
  - src/harpia/engine/use_cases/create_worktree.py:720-722
  - .harpia/tasks/current.md:60-64
  - .harpia/tasks/current.md:108-112
- Violated criterion: Acceptance criterion 4: 'The destination inherits the parent native harness only when the Git worktree did not already materialize it; an already-present harness is preserved without inspection or replacement.' Also the included-work dichotomy ('If it is absent, copy the parent harness content, including user customizations') and OBJ-002.
- Detail: The contract's dichotomy is written at harness granularity ('already materialized ... presence is sufficient' vs 'absent ... copy the parent harness content'), but Codex has two native roots and the partial state is where the two halves diverge: the .codex root 'did not already materialize' in the destination, yet nothing is inherited for it, while the .agents root is correctly preserved untouched (tracked content kept, working-tree customization not copied over it). Root-granular handling (preserve present roots, copy absent roots through the bounded writer) satisfies both halves in every state and never inspects or replaces present content; the current any(...) check satisfies only the all-present state. The non-goal 'presence is the approved guarantee for this task' gives cover for accepting present roots without content verification, but it does not define the partially-present case, where the observable result is silent loss of the very user customizations the objective names. Secondary symptoms share the same cause: preserved_files lists target/.codex although it does not exist, and WorktreeResult.preparation (and thus the coordination registration and any adapter payload) reports 'copy' even when zero harness files were copied, which a consumer can read as customizations having been transferred. Single-root harnesses (OpenCode, Claude Code) are unaffected, and no test covers multi-root partial presence.
- Potential solution: Make harness presence root-granular: treat each entry of _NATIVE_HARNESS_ROOTS independently, copying missing roots and preserving present ones without inspecting them, and report preserved/created paths (and the effective preparation value, or an explicit 'inherited/preserved' disclosure) accurately; alternatively record an explicit operator decision that any-root presence suppresses all inheritance and adjust criterion 4's wording. Add a Codex partial-presence test covering inheritance of the absent root, preservation of the present root, and the reported outcome fields.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 279.8320470028557
- Token usage: input: 2421; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.92; probabilities: conflict=0.0, outside=0.04, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.74; probabilities: evidence_missing=0.1, reachable=0.84, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.92; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.96, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, mismatch=0.05, missing=0.01, unclear=0.0

## Finding Low — RVW-002

- Level: Low
- Position: 1
- Summary: Valid Harpia parents without exactly one supported persisted harness silently fall back to generic worktrees with no derived identity, a state the acceptance criteria do not define.
- Cause: Automatic inheritance and the coupled identity derivation are gated on len(harnesses) == 1 and harnesses[0] in _SUPPORTED_HARNESSES (src/harpia/engine/use_cases/create_worktree.py:654-669); when the gate does not match, source_instance stays None and the request takes the generic early return (src/harpia/engine/use_cases/create_worktree.py:717-718).
- Impact: A valid Harpia parent declaring two harnesses or one unsupported harness gets no derived .harpia/project.yml, no harness inheritance, and no coordination registration, silently; if the parent tracks its project.yml, the destination keeps the parent's instance identity verbatim, the shared-instance collision the task eliminates for the single-harness case. The same parents fail loudly under explicit preparation modes ('must declare exactly one harness', create_worktree.py:641-651), so the default path is the only silent one.
- Evidence: Supplemental probes (isolated /tmp workspace, reviewer_probe.py and reviewer_probe2.py): parents with harnesses ['OpenCode','Codex'] and ['Zed'] both resolve via resolve_local_instance as VALID instances (confirmed explicitly), yet a default create_worktree request returned preparation='none', family_id=None, harness=None, coordination=None and no destination .harpia/project.yml in both cases. The single supported-harness happy path derived identity and registered normally in the same run.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:654-669
  - src/harpia/engine/use_cases/create_worktree.py:717-718
  - src/harpia/engine/use_cases/create_worktree.py:641-651
  - .harpia/tasks/current.md:45-47
  - .harpia/tasks/current.md:105-107
- Violated criterion: Acceptance criterion 3: 'A valid Harpia parent automatically creates a derived destination .harpia/project.yml with the same family, a new instance, and the parent instance as derived_from_instance_id.' Also OBJ-003 ('Derive and locally write the destination .harpia/project.yml from the valid Harpia parent').
- Detail: Criterion 3 and OBJ-003 state the derivation guarantee for 'a valid Harpia parent' without qualification, and criterion 6 defines the only other state (non-Harpia source stays generic); the delivered behavior adds a third, undefined state: valid Harpia parent without one supported persisted harness stays generic. The counter-reading is real: the included work says 'use its one persisted supported harness and derive ...', which can be read as defining the opt-in condition, and the implementation comment at create_worktree.py:655-656 documents exactly that choice. There is no regression (pre-task behavior was generic for every source), so this is a contract-wording fidelity gap rather than a functional break. The inconsistent failure mode between explicit preparation (loud error for multi/unsupported harness parents) and the default request (silent generic) is the operationally risky part, and neither degenerate parent has test coverage. The unsupported-harness variant also shows the structural constraint behind the gate: _NATIVE_HARNESS_ROOTS only maps the three supported harnesses, so inheritance cannot apply there, but identity derivation (OBJ-003) does not depend on harness roots.
- Potential solution: Either derive and write the destination identity (and attempt coordination registration) for every valid Harpia parent while gating only harness inheritance on the one-supported-harness condition, or record an explicit operator decision that 'valid Harpia parent' in criterion 3 means 'parent with exactly one persisted supported harness' and amend the criterion text; add coverage for multi-harness and unsupported-harness parents asserting whichever behavior is approved.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 314.47598800150445
- Token usage: input: 2319; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.9; margin=0.81; probabilities: conflict=0.01, outside=0.09, unclear=0.0, within=0.9
  - reachability: choice=reachable; dominant_probability=0.88; margin=0.82; probabilities: evidence_missing=0.06, reachable=0.88, unclear=0.04, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.77; margin=0.56; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.77, scope_expansion=0.21, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.68; margin=0.38; probabilities: aligned=0.68, mismatch=0.3, missing=0.01, unclear=0.01
