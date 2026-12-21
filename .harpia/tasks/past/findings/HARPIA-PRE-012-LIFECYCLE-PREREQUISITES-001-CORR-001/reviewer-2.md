---
participant_id: reviewer-2
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: b7f2f43bc336259752cc49e4c2cd4ca34ebadf16beb26cc6d230dd927bcbc7c9
findings:
- id: reviewer2-corr-001
  level: Medium
  position: 0
  summary: Automatic inheritance accepts a source project-marker symlink as source-root-owned and silently adopts the foreign project identity
  cause: 'The automatic branch resolves the source instance with resolve_local_instance(source_root) using the permissive default no_follow_metadata=False (src/harpia/engine/use_cases/create_worktree.py:649) and gates inheritance only on resolved_source.directory == source_root (create_worktree.py:652). That equality validates the instance directory, not the marker itself: resolve_local_instance follows a symlinked .harpia/ directory or .harpia/project.yml (src/harpia/config/project_origin.py:113-125) and returns bytes read from outside the Git source root while the marker entry still sits lexically under the source root, so the ownership gate passes.'
  impact: When the source working tree's .harpia/project.yml is a symlink to another project's configuration (untracked, as init leaves it, or an uncommitted replacement of a tracked marker), automatic inheritance derives the destination identity from the foreign config, copies the native harness, and registers a coordination-index edge under the foreign family. This repeats the reviewer2-001 impact class (identity and coordination claimed from a project the source does not belong to) through a marker-symlink vector the corrective's ownership check does not close, and it follows an identity-marker symlink even though fs-pre012-identity-nofollow-001 established marker-symlink non-follow as the accepted safety boundary, which the correction hardens only on the destination side. A fully tracked hostile marker symlink fails safely at the destination snapshot, but only after Git side effects and with a 'destination project metadata is unavailable' message that misattributes the cause, leaving a worktree and branch behind.
  potential_solution: Call resolve_local_instance(source_root, no_follow_metadata=True) in the automatic branch, or require the resolved marker's real path to be contained in the Git source root before setting automatic_inheritance, and add a regression test where the source marker is a symlink to an external valid config asserting no derived identity, no harness copy, and no coordination registration. First confirm no legitimate flow depends on symlinked source markers; if one does, record that operator decision and scope criterion 2's ownership wording accordingly.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:649
  - src/harpia/engine/use_cases/create_worktree.py:652
  - src/harpia/config/project_origin.py:113
  - src/harpia/config/project_origin.py:125
  - src/harpia/scaffolding/writer.py:285
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: reviewer2-corr-002
  level: Low
  position: 1
  summary: Ambiguous zero-harness source declaration combined with a project policy silently produces a generic worktree instead of failing explicitly
  cause: 'The automatic branch collapses every source-resolution failure into the generic fallback (create_worktree.py:649-650 catches LocalInstanceInvalidError alongside LocalInstanceNotFoundError), while the explicit refusal checks for zero, multiple, and unsupported harness declarations run only after successful resolution (create_worktree.py:653-664). A marker declaring harnesses: [] together with a non-null policy is rejected as invalid metadata by ProjectConfig (''A project policy requires a selected harness'', src/harpia/config/project_config.py:366-367), so that zero-harness state reaches the generic fallback instead of the explicit refusal; the repository test only exercises the zero-harness state after rewriting policy to None (tests/test_worktree_preparation.py:389) to make the marker valid.'
  impact: A source whose harness declarations are self-contradictory (zero persisted harnesses plus a policy) silently becomes a generic worktree with full Git side effects, no derived identity, and no error, while the identical zero-harness declaration with policy null fails explicitly and multiple or unsupported declarations fail explicitly. Whether the declared explicit refusal happens for the zero-harness state therefore depends on an unrelated field, and the corrective risk statement that invalid-harness states change 'the previous silent generic fallback into an explicit refusal' is not met for this state.
  potential_solution: 'Distinguish LocalInstanceInvalidError from LocalInstanceNotFoundError in the automatic branch: when the failing marker sits at the Git source root, raise an explicit WorktreeError before Git side effects instead of falling back to generic, and add a zero-harness-with-policy regression test asserting the approved outcome. Alternatively, record an operator decision that invalid source metadata is intentionally treated as generic and amend criterion 4 and the risk wording to match.'
  references:
  - src/harpia/engine/use_cases/create_worktree.py:650
  - src/harpia/engine/use_cases/create_worktree.py:655
  - src/harpia/config/project_config.py:366
  - tests/test_worktree_preparation.py:389
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: b7f2f43bc336259752cc49e4c2cd4ca34ebadf16beb26cc6d230dd927bcbc7c9

## Finding Medium — reviewer2-corr-001

- Level: Medium
- Position: 0
- Summary: Automatic inheritance accepts a source project-marker symlink as source-root-owned and silently adopts the foreign project identity
- Cause: The automatic branch resolves the source instance with resolve_local_instance(source_root) using the permissive default no_follow_metadata=False (src/harpia/engine/use_cases/create_worktree.py:649) and gates inheritance only on resolved_source.directory == source_root (create_worktree.py:652). That equality validates the instance directory, not the marker itself: resolve_local_instance follows a symlinked .harpia/ directory or .harpia/project.yml (src/harpia/config/project_origin.py:113-125) and returns bytes read from outside the Git source root while the marker entry still sits lexically under the source root, so the ownership gate passes.
- Impact: When the source working tree's .harpia/project.yml is a symlink to another project's configuration (untracked, as init leaves it, or an uncommitted replacement of a tracked marker), automatic inheritance derives the destination identity from the foreign config, copies the native harness, and registers a coordination-index edge under the foreign family. This repeats the reviewer2-001 impact class (identity and coordination claimed from a project the source does not belong to) through a marker-symlink vector the corrective's ownership check does not close, and it follows an identity-marker symlink even though fs-pre012-identity-nofollow-001 established marker-symlink non-follow as the accepted safety boundary, which the correction hardens only on the destination side. A fully tracked hostile marker symlink fails safely at the destination snapshot, but only after Git side effects and with a 'destination project metadata is unavailable' message that misattributes the cause, leaving a worktree and branch behind.
- Evidence: Supplemental isolated probes in /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001 (synthetic fixtures, repository imported read-only; probe_p1_marker_symlink.py and probe_p3_mixed_marker.py): (1) an untracked .harpia/project.yml symlink to an external valid config produced preparation=copy, family_id=fam_bbbb..., derived_from_instance_id=inst_bbbb... (the external instance), the harness copied, coordination=registered, and a derived destination project.yml carrying the external family; (2) a tracked regular marker with an uncommitted working-tree symlink replacement completed identically (derived_from=inst_cccc..., destination family=fam_cccc..., coordination=registered); (3) a fully tracked marker symlink raised WorktreeError 'destination project metadata is unavailable' with the created worktree and branch left in place.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:649
  - src/harpia/engine/use_cases/create_worktree.py:652
  - src/harpia/config/project_origin.py:113
  - src/harpia/config/project_origin.py:125
  - src/harpia/scaffolding/writer.py:285
- Violated criterion: Acceptance criterion 2: 'Automatic inheritance requires the resolved Harpia marker to belong to the Git source root', and OBJ-003: 'Restrict automatic inheritance to a Git source root that owns the valid Harpia project marker'.
- Detail: The corrective closes the reviewer2-001 ancestor-climb vector by requiring the resolved instance directory to equal the Git source root, but the requirement is about the marker belonging to the source root and the implementation never inspects where the marker's bytes actually live. resolve_local_instance documents and implements a stricter no_follow_metadata variant precisely so 'neither the metadata directory nor its marker can redirect a read outside the instance', yet the new automatic call site uses the permissive default that follows both a symlinked .harpia directory and a symlinked project.yml final component. The gate therefore passes for a marker that is a symlink out of the repository, and every downstream effect of automatic inheritance fires on foreign metadata: family/instance derivation (derived_from_instance_id names the foreign instance), agent inventory copying into the destination config, harness copying, and coordination registration under the foreign family. Reachability is narrower than the reviewer2-001 nested-repository trigger: completion requires the source working tree's marker to be a symlink at request time (the untracked default state left by init, or an uncommitted replacement of a tracked marker); a fully tracked marker symlink is stopped by the corrective's own destination no-follow snapshot, which is the fixed behavior, though the refusal happens after the Git worktree and branch are created and reports the destination marker as the problem rather than the source marker. The demonstrated completion cases are still ordinary repository states rather than exotic races, and the fix direction is small: resolve with no_follow_metadata=True in the automatic branch (a symlinked marker then fails resolution and the source stays generic, matching criterion 6) or additionally require the marker's resolved path to be inside the source root before setting automatic_inheritance.
- Potential solution: Call resolve_local_instance(source_root, no_follow_metadata=True) in the automatic branch, or require the resolved marker's real path to be contained in the Git source root before setting automatic_inheritance, and add a regression test where the source marker is a symlink to an external valid config asserting no derived identity, no harness copy, and no coordination registration. First confirm no legitimate flow depends on symlinked source markers; if one does, record that operator decision and scope criterion 2's ownership wording accordingly.
- position: 0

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

## Finding Low — reviewer2-corr-002

- Level: Low
- Position: 1
- Summary: Ambiguous zero-harness source declaration combined with a project policy silently produces a generic worktree instead of failing explicitly
- Cause: The automatic branch collapses every source-resolution failure into the generic fallback (create_worktree.py:649-650 catches LocalInstanceInvalidError alongside LocalInstanceNotFoundError), while the explicit refusal checks for zero, multiple, and unsupported harness declarations run only after successful resolution (create_worktree.py:653-664). A marker declaring harnesses: [] together with a non-null policy is rejected as invalid metadata by ProjectConfig ('A project policy requires a selected harness', src/harpia/config/project_config.py:366-367), so that zero-harness state reaches the generic fallback instead of the explicit refusal; the repository test only exercises the zero-harness state after rewriting policy to None (tests/test_worktree_preparation.py:389) to make the marker valid.
- Impact: A source whose harness declarations are self-contradictory (zero persisted harnesses plus a policy) silently becomes a generic worktree with full Git side effects, no derived identity, and no error, while the identical zero-harness declaration with policy null fails explicitly and multiple or unsupported declarations fail explicitly. Whether the declared explicit refusal happens for the zero-harness state therefore depends on an unrelated field, and the corrective risk statement that invalid-harness states change 'the previous silent generic fallback into an explicit refusal' is not met for this state.
- Evidence: Supplemental isolated probe probe_p2_zero_harness_policy.py in /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001 (synthetic fixtures): a marker with harnesses=[] and policy=null resolved as VALID and raised WorktreeError 'Source Harpia instance must declare exactly one harness for automatic worktree inheritance'; the same zero-harness declaration with ProjectPolicy.free_with_git_restrictions() as policy raised LocalInstanceInvalidError at resolution and create_worktree then succeeded with preparation=none and family_id=None, leaving a generic worktree; multi-harness with a policy raised the explicit error as expected.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:650
  - src/harpia/engine/use_cases/create_worktree.py:655
  - src/harpia/config/project_config.py:366
  - tests/test_worktree_preparation.py:389
- Violated criterion: Acceptance criterion 4: 'Multiple, unsupported, or otherwise ambiguous source harness declarations fail explicitly before Git side effects in the automatic path', and OBJ-003: 'make unsupported or ambiguous harness states fail explicitly rather than silently becoming generic'.
- Detail: There is a real wording tension to adjudicate: the Included work section scopes the explicit failure to 'a valid Harpia source with zero, multiple, or unsupported persisted harnesses', and an invalid config is not a valid source, while the acceptance criterion speaks of 'otherwise ambiguous source harness declarations' without that qualifier and the recorded risk explicitly promises an explicit refusal for invalid-harness states. The demonstrated inconsistency supports the broader reading: the harness declaration (zero persisted harnesses) is identical in the two probe cases and only the presence of a policy flips the outcome from explicit refusal to silent generic worktree creation, and the policy field is not a harness declaration. The same silent fallback also swallows any other invalid marker at the source root (corrupt YAML, bad schema version), treating a repository that carries its own failing Harpia marker exactly like a non-Harpia repository. If the intended boundary is 'invalid source metadata is intentionally generic', that decision should be recorded and criterion 4 narrowed; as written, the criterion's explicit-failure promise is not uniformly honored for ambiguous harness states.
- Potential solution: Distinguish LocalInstanceInvalidError from LocalInstanceNotFoundError in the automatic branch: when the failing marker sits at the Git source root, raise an explicit WorktreeError before Git side effects instead of falling back to generic, and add a zero-harness-with-policy regression test asserting the approved outcome. Alternatively, record an operator decision that invalid source metadata is intentionally treated as generic and amend criterion 4 and the risk wording to match.
- position: 1

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 669.9068650050322
- Token usage: input: 2326; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.88; margin=0.83; probabilities: evidence_missing=0.05, reachable=0.88, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.97; margin=0.94; probabilities: aligned=0.97, mismatch=0.03, missing=0.0, unclear=0.0
