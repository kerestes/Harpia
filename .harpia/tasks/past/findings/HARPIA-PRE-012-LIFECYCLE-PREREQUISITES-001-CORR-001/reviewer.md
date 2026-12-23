---
participant_id: reviewer
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 3f6d2235a323495250bc605959064d7a8cc0b7820dd44138c5c74d790de69574
findings:
- id: RVW-CORR001-001
  level: Low
  position: 0
  summary: Automatic inheritance's source-root ownership gate accepts a symlinked source marker and adopts identity from outside the Git source root.
  cause: The automatic path resolves the source instance with resolve_local_instance's default follow semantics (create_worktree.py:649) and gates inheritance only on resolved_source.directory == source_root (create_worktree.py:652). A .harpia directory or .harpia/project.yml symlink planted at the source root still yields directory == source_root while the resolved marker bytes are read from an external directory; every sibling instance-bound use case instead resolves with no_follow_metadata=True.
  impact: A default worktree request derives Harpia identity (family_id/instance_id), writes the destination marker, and registers the coordination index from a marker that does not belong to the Git source root, contradicting the ownership requirement of the automatic-inheritance contract. Reachability is limited to locally planted untracked symlinks (a tracked redirect fails closed at the new destination guard) and an actor able to create the symlink could author a real marker directly, so the demonstrated harm is identity provenance rather than privilege gain.
  potential_solution: Pass no_follow_metadata=True when resolving the source instance in the automatic path (and consider the explicit path for consistency), so a symlinked .harpia directory or marker fails closed exactly like the sibling instance-bound use cases; alternatively record the lexical-ownership reading as intended and amend criterion 2/OBJ-003 wording, adding a symlinked-source-marker regression test for whichever behavior is approved.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:649
  - src/harpia/engine/use_cases/create_worktree.py:652
  - src/harpia/config/project_origin.py:53-55
  - src/harpia/config/project_origin.py:93-94
  - src/harpia/engine/use_cases/implement_stack.py:109
  - tests/test_worktree_preparation.py:322
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: RVW-CORR001-002
  level: Low
  position: 1
  summary: The new read_regular_file_bytes safety helper lets '..' components escape its read root.
  cause: Containment is enforced only with a lexical Path.relative_to against the un-normalized root (writer.py:288-294), after which the descriptor walk opens every relative component with dir_fd (writer.py:303-310), including '..'. Unlike the writer's own _validated_files boundary, which explicitly rejects '..' parts (writer.py:189-195), the extracted helper never inspects component names.
  impact: read_regular_file_bytes is exported as a shared root-contained read boundary, but any future caller passing caller-influenced relative inputs can be made to return bytes outside the declared root despite the docstring's 'root-contained' promise. The current sole caller (create_worktree.py:576, fixed path target/.harpia/project.yml under root=target) is unaffected, so the destination-metadata criterion paths remain safe today.
  potential_solution: Reject empty, absolute, and '..' components before opening (mirroring _validated_files' lexical-parent walk), or normalize and re-assert containment against the resolved root, and add a focused unit test asserting that a '..' input raises the same OSError as an absolute escape.
  references:
  - src/harpia/scaffolding/writer.py:285-294
  - src/harpia/scaffolding/writer.py:303-310
  - src/harpia/scaffolding/writer.py:189-195
  - src/harpia/engine/use_cases/create_worktree.py:576
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: RVW-CORR001-003
  level: Informational
  position: 2
  summary: The architect external_directory comment claims project denials remain denials, contradicting the delivered mandatory ask floor.
  cause: The comment added above the architect rendering branch (materialization.py:421-423) states 'Systemic/project denials remain denials', but the accompanying resolver floor (resolver.py:929-930) raises any project filesystem_outside_write value, including deny, to requires_confirmation for the architect profile, which the branch renders as 'ask'.
  impact: No behavioral effect; the comment misdocuments the exact invariant this corrective establishes and could lead a maintainer to believe a project outside-write deny still hard-denies the architect's external_directory, undoing the accepted finding rvw-001 fix in a future change.
  potential_solution: Reword the comment to state that for the architect profile every project outside-write value is raised to the mandatory confirmation floor and rendered as ask, while systemic secret/system/protected-path guards remain denials.
  references:
  - src/harpia/agents/materialization.py:421-423
  - src/harpia/permissions/resolver.py:929-930
  - src/harpia/agents/materialization.py:845-851
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: RVW-CORR001-004
  level: Informational
  position: 3
  summary: Automatic inheritance still reports preparation='copy' when zero harness files were copied, the uncorrected secondary symptom of accepted finding rvw-003.
  cause: effective_preparation is set to 'copy' whenever automatic_inheritance is set (create_worktree.py:717-719), regardless of whether any harness root was copied, preserved, or absent; the corrective contract narrowed outcome reporting to created/preserved paths only ('Report only actual created and preserved paths').
  impact: A receipt consumer can still read preparation='copy' as parent customizations having been transferred when every root was preserved or absent and only the destination marker was written. Created and preserved paths are now truthful, so this is a disclosure-accuracy residual of an accepted finding rather than a paths-reporting defect.
  potential_solution: Either report the preparation value from the actual outcome (for example an explicit inherited/preserved disclosure or 'copy' only when harness bytes were written), or record in the task that the paths-only reporting contract supersedes rvw-003's secondary symptom.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:717-719
  - tests/test_worktree_preparation.py:252
  - tests/test_worktree_preparation.py:225
  - .harpia/tasks/current.md:76
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 3f6d2235a323495250bc605959064d7a8cc0b7820dd44138c5c74d790de69574

## Finding Low — RVW-CORR001-001

- Level: Low
- Position: 0
- Summary: Automatic inheritance's source-root ownership gate accepts a symlinked source marker and adopts identity from outside the Git source root.
- Cause: The automatic path resolves the source instance with resolve_local_instance's default follow semantics (create_worktree.py:649) and gates inheritance only on resolved_source.directory == source_root (create_worktree.py:652). A .harpia directory or .harpia/project.yml symlink planted at the source root still yields directory == source_root while the resolved marker bytes are read from an external directory; every sibling instance-bound use case instead resolves with no_follow_metadata=True.
- Impact: A default worktree request derives Harpia identity (family_id/instance_id), writes the destination marker, and registers the coordination index from a marker that does not belong to the Git source root, contradicting the ownership requirement of the automatic-inheritance contract. Reachability is limited to locally planted untracked symlinks (a tracked redirect fails closed at the new destination guard) and an actor able to create the symlink could author a real marker directly, so the demonstrated harm is identity provenance rather than privilege gain.
- Evidence: Supplemental probe (isolated workspace /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001/rv_probe_p1p2.py, synthetic fixtures): case A (untracked .harpia directory symlink to an external directory with a valid project.yml) and case B (untracked project.yml symlink to an external regular marker) both returned preparation='copy', family 'fam_bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb' and derived_from 'inst_bbbb...' (the external document's identity), harness='OpenCode', coordination='registered', and wrote that external family into the destination marker. Case C (tracked marker symlink) correctly failed closed with 'destination project metadata is unavailable', confirming the destination-side guard covers only tracked redirects. A FIFO-redirect variant (rv_probe_p1d.py) did not block: the followed-stat regular-file check rejects it before reading. tests/test_worktree_preparation.py covers the nested-ancestor case (line 322) but no symlinked source marker case.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:649
  - src/harpia/engine/use_cases/create_worktree.py:652
  - src/harpia/config/project_origin.py:53-55
  - src/harpia/config/project_origin.py:93-94
  - src/harpia/engine/use_cases/implement_stack.py:109
  - tests/test_worktree_preparation.py:322
- Violated criterion: Acceptance criterion 2: 'Automatic inheritance requires the resolved Harpia marker to belong to the Git source root.' The delivered gate enforces only the marker entry's lexical location; the resolved marker content can live outside the Git source root.
- Detail: The corrective's Included work prescribed the narrower remedy from accepted finding reviewer2-001 ('require the automatically inherited source instance to be rooted at the Git source root'), which the directory-equality gate delivers for the ancestor-climb case; the criterion's stronger wording ('the resolved Harpia marker to belong to the Git source root') and OBJ-003's 'a Git source root that owns the valid Harpia project marker' are not enforced in the content-ownership sense demonstrated by the probe. The codebase's own convention points the same way: resolve_local_instance documents that 'the binding path requests the stricter no-follow variant so neither the metadata directory nor its marker can redirect a read outside the instance' (project_origin.py:78-82), and all five sibling instance-bound use cases (implement_stack.py:109, bind_skills.py:123, materialize_agent.py:65, list_agents.py:196, model_configuration.py:189) pass no_follow_metadata=True, while create_worktree's automatic path does not. This is also the same redirection class that accepted findings fs-pre012-identity-nofollow-001 and sec-pre012-worktree-metadata-symlink-001 closed on the destination side of this very request path. Counter-reading: 'belong' may mean the marker path is located in the source root, in which case the delivered gate satisfies the criterion as written and the follow-by-default source semantics are resolve_local_instance's documented behavior; the prior-cycle findings adjudicated only ancestor climbing. Because of that interpretation tension and the weak attacker model (untracked local symlink; tracked redirects fail closed; no leak, no blocking read), this is filed Low rather than Medium.
- Potential solution: Pass no_follow_metadata=True when resolving the source instance in the automatic path (and consider the explicit path for consistency), so a symlinked .harpia directory or marker fails closed exactly like the sibling instance-bound use cases; alternatively record the lexical-ownership reading as intended and amend criterion 2/OBJ-003 wording, adding a symlinked-source-marker regression test for whichever behavior is approved.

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

## Finding Low — RVW-CORR001-002

- Level: Low
- Position: 1
- Summary: The new read_regular_file_bytes safety helper lets '..' components escape its read root.
- Cause: Containment is enforced only with a lexical Path.relative_to against the un-normalized root (writer.py:288-294), after which the descriptor walk opens every relative component with dir_fd (writer.py:303-310), including '..'. Unlike the writer's own _validated_files boundary, which explicitly rejects '..' parts (writer.py:189-195), the extracted helper never inspects component names.
- Impact: read_regular_file_bytes is exported as a shared root-contained read boundary, but any future caller passing caller-influenced relative inputs can be made to return bytes outside the declared root despite the docstring's 'root-contained' promise. The current sole caller (create_worktree.py:576, fixed path target/.harpia/project.yml under root=target) is unaffected, so the destination-metadata criterion paths remain safe today.
- Evidence: Supplemental probe (isolated workspace, disposable fixture, rv_probe_p3.py): read_regular_file_bytes(Path('../outside.txt'), root=<root>) returned b'OUTSIDE-SECRET' from a file created outside the root, instead of raising OSError('Path escapes the read root'). Control runs on the same helper: an absolute path outside the root, a symlinked parent directory, a final symlink, and a real FIFO final component were all rejected, and the FIFO rejection did not block.
- References:
  - src/harpia/scaffolding/writer.py:285-294
  - src/harpia/scaffolding/writer.py:303-310
  - src/harpia/scaffolding/writer.py:189-195
  - src/harpia/engine/use_cases/create_worktree.py:576
- Violated criterion: Included work ('Reuse the bounded filesystem safety boundary or extract a focused helper') and acceptance criterion 5: the extracted no-follow boundary is expected to carry the writer boundary's containment guarantee, which it does not for '..' components.
- Detail: The helper is the focused extraction the corrective is allowed to create in writer.py and is meant to be equivalent to the bounded filesystem safety boundary it reuses. _validated_files walks lexical parents and rejects a '..' that would climb above root; read_regular_file_bytes instead relies on candidate.relative_to(root), which is purely lexical and accepts paths such as root/../outside because pathlib does not normalize before relative_to. The subsequent O_NOFOLLOW/O_NONBLOCK/fstat/samestat discipline is sound (confirmed for symlinked parents, final symlinks, FIFOs, and disappearing regular files), so this is a containment gap in the new generic entry point rather than a defect on the delivered destination-marker path. Severity is Low because the only production call site passes a fixed normalized path built from the resolved target, and no current consumer can inject '..' components.
- Potential solution: Reject empty, absolute, and '..' components before opening (mirroring _validated_files' lexical-parent walk), or normalize and re-assert containment against the resolved root, and add a focused unit test asserting that a '..' input raises the same OSError as an absolute escape.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 895.6224249996012
- Token usage: input: 2013; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.03, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.78; probabilities: evidence_missing=0.07, reachable=0.85, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

## Finding Informational — RVW-CORR001-003

- Level: Informational
- Position: 2
- Summary: The architect external_directory comment claims project denials remain denials, contradicting the delivered mandatory ask floor.
- Cause: The comment added above the architect rendering branch (materialization.py:421-423) states 'Systemic/project denials remain denials', but the accompanying resolver floor (resolver.py:929-930) raises any project filesystem_outside_write value, including deny, to requires_confirmation for the architect profile, which the branch renders as 'ask'.
- Impact: No behavioral effect; the comment misdocuments the exact invariant this corrective establishes and could lead a maintainer to believe a project outside-write deny still hard-denies the architect's external_directory, undoing the accepted finding rvw-001 fix in a future change.
- Evidence: Supplemental probe (rv_probe_p4p5.py) with ProjectPolicy.free_with_git_restrictions().model_copy(update={'filesystem_outside_write': 'deny'}): plan.outside_write_permission == 'requires_confirmation', the OpenCode rule is {'action': 'external_directory', 'resource': '*', 'effect': 'ask'}, and the instruction line is '- `external_directory`: ask'; identical results for an allow policy and no policy. Non-architect control (backend-developer with deny policy) still renders external_directory deny, where the comment's statement is accurate.
- References:
  - src/harpia/agents/materialization.py:421-423
  - src/harpia/permissions/resolver.py:929-930
  - src/harpia/agents/materialization.py:845-851
- Violated criterion: Acceptance criterion 1 (the architect external_directory floor semantics): the delivered comment contradicts the criterion's delivered behavior of keeping the floor at ask even under an explicit project outside-write deny.
- Detail: The comment's first sentence correctly explains why the architect branch exists (bounded write paths do not grant arbitrary outside writes, so the semantic disclosure is a confirmation floor). Its second sentence is only true for the non-architect else-branch, where a project deny stays deny when the outside-write capability is absent and the effect mapping preserves deny. For the architect profile the resolver deliberately raises deny to requires_confirmation per accepted finding rvw-001's approved remedy, so 'project denials remain denials' is false in the very context of the branch it documents. This is a comment-only defect; no test or behavior is affected.
- Potential solution: Reword the comment to state that for the architect profile every project outside-write value is raised to the mandatory confirmation floor and rendered as ask, while systemic secret/system/protected-path guards remain denials.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 1197.643251012778
- Token usage: input: 1859; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.86; probabilities: conflict=0.02, outside=0.06, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.68; probabilities: evidence_missing=0.08, reachable=0.79, unclear=0.02, unreachable=0.11
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.78; margin=0.59; probabilities: aligned=0.78, mismatch=0.19, missing=0.02, unclear=0.01

## Finding Informational — RVW-CORR001-004

- Level: Informational
- Position: 3
- Summary: Automatic inheritance still reports preparation='copy' when zero harness files were copied, the uncorrected secondary symptom of accepted finding rvw-003.
- Cause: effective_preparation is set to 'copy' whenever automatic_inheritance is set (create_worktree.py:717-719), regardless of whether any harness root was copied, preserved, or absent; the corrective contract narrowed outcome reporting to created/preserved paths only ('Report only actual created and preserved paths').
- Impact: A receipt consumer can still read preparation='copy' as parent customizations having been transferred when every root was preserved or absent and only the destination marker was written. Created and preserved paths are now truthful, so this is a disclosure-accuracy residual of an accepted finding rather than a paths-reporting defect.
- Evidence: tests/test_worktree_preparation.py:238-253 (test_default_worktree_keeps_git_materialized_harness_without_inspecting_parent) asserts result.preparation == 'copy' for a source whose .opencode root is fully Git-materialized in the destination and no harness file is copied; the same assertion pattern appears at tests/test_worktree_preparation.py:225. Accepted finding rvw-003 (archived prior-cycle report) listed exactly this symptom: 'WorktreeResult.preparation ... reports copy even when zero harness files were copied, which a consumer can read as customizations having been transferred.'
- References:
  - src/harpia/engine/use_cases/create_worktree.py:717-719
  - tests/test_worktree_preparation.py:252
  - tests/test_worktree_preparation.py:225
  - .harpia/tasks/current.md:76
- Violated criterion: Acceptance criterion 3's truthful-outcome clause read together with accepted finding rvw-003's secondary reporting symptom; the corrective's Included work deliberately narrowed reporting to created/preserved paths, so no corrective criterion is violated by the paths themselves.
- Detail: The corrective fixed the primary and path-reporting halves of rvw-003: each native root is handled independently, non-existent roots are no longer listed as preserved (the test asserts all preserved paths exist), and created files are exactly the writer's created set. The remaining gap is the effective preparation value: the WorktreeResult, the coordination registration, and the CLI presentation (cli/commands/worktree.py) all carry 'copy' for automatic inheritance even when nothing was copied. The corrective's Included work sentence 'Report only actual created and preserved paths' can be read as the operator's deliberate scoping decision superseding the rvw-003 remedy clause about the preparation value, in which case this finding is a record of the consciously retained residual; it is filed Informational for that adjudication, not as a behavior regression.
- Potential solution: Either report the preparation value from the actual outcome (for example an explicit inherited/preserved disclosure or 'copy' only when harness bytes were written), or record in the task that the paths-only reporting contract supersedes rvw-003's secondary symptom.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 513.3289439982036
- Token usage: input: 2019; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.85; margin=0.76; probabilities: aligned=0.85, inconsistent=0.09, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.85; margin=0.76; probabilities: conflict=0.04, outside=0.09, unclear=0.02, within=0.85
  - reachability: choice=reachable; dominant_probability=0.68; margin=0.51; probabilities: evidence_missing=0.17, reachable=0.68, unclear=0.09, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.75; margin=0.55; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.75, scope_expansion=0.2, unclear=0.03
  - criterion_relation: choice=aligned; dominant_probability=0.64; margin=0.36; probabilities: aligned=0.64, mismatch=0.28, missing=0.04, unclear=0.04
