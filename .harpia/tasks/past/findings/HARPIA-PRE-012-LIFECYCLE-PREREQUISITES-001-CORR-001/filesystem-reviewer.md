---
participant_id: filesystem-reviewer
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 178fbd98b17818a99abe64c81e71eb5c687739531d3f18b1b0a9760af1e42553
findings:
- id: FS-CORR-001-SOURCE-MARKER-SYMLINK-001
  level: Medium
  position: 0
  summary: Automatic inheritance trusts a symlinked source marker outside the Git root
  cause: The automatic path calls resolve_local_instance(source_root) with its default follow-symlinks behavior and then checks only that the returned instance directory equals source_root. The resolver follows a symlinked .harpia directory or project.yml marker, so the equality check does not establish that the marker bytes belong to the Git source root.
  impact: A source repository can cause automatic preparation to read a valid Harpia configuration from outside the source root and use its identity, harness, policy, and inventory for the new worktree. This breaks source-root ownership and can copy externally sourced metadata into the destination.
  potential_solution: Use the no-follow metadata resolution for automatic inheritance and treat a symlinked .harpia directory or marker, a non-directory parent, or a non-regular marker as an invalid automatic source. Keep the resolved marker and its parent descriptor-relative to the Git source root if a stronger concurrent guarantee is required.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:646-666
  - src/harpia/config/project_origin.py:53-125
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: FS-CORR-001-READER-DOTDOT-001
  level: Medium
  position: 1
  summary: read_regular_file_bytes can escape its root through dot-dot components
  cause: The helper checks candidate.relative_to(root) lexically but does not normalize or reject relative.parts containing .. before opening components. Its descriptor loop then opens .. with dir_fd, allowing multiple upward traversals beyond the root descriptor.
  impact: A caller-supplied path can make the supposedly root-contained reader open and disclose a regular file outside the requested root, defeating the no-follow containment boundary. The current automatic caller uses a fixed marker path, but the exported shared helper is unsafe for any future or existing caller that passes an untrusted relative path.
  potential_solution: Canonicalize the root to the intended directory, parse the candidate lexically, and normalize its relative components with an explicit stack that rejects any .. attempting to pop above the root (or reject .. entirely for this helper). Open only the validated normalized components descriptor-relatively, retaining O_NOFOLLOW and the regular-file/nonblocking checks.
  references:
  - src/harpia/scaffolding/writer.py:285-315
  - src/harpia/scaffolding/writer.py:320-330
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 178fbd98b17818a99abe64c81e71eb5c687739531d3f18b1b0a9760af1e42553

## Finding Medium — FS-CORR-001-SOURCE-MARKER-SYMLINK-001

- Level: Medium
- Position: 0
- Summary: Automatic inheritance trusts a symlinked source marker outside the Git root
- Cause: The automatic path calls resolve_local_instance(source_root) with its default follow-symlinks behavior and then checks only that the returned instance directory equals source_root. The resolver follows a symlinked .harpia directory or project.yml marker, so the equality check does not establish that the marker bytes belong to the Git source root.
- Impact: A source repository can cause automatic preparation to read a valid Harpia configuration from outside the source root and use its identity, harness, policy, and inventory for the new worktree. This breaks source-root ownership and can copy externally sourced metadata into the destination.
- Evidence: An isolated disposable check created a Git source whose .harpia/project.yml was a symlink to a valid configuration outside the source root, then invoked the real dispatch path. The request completed with preparation=copy, harness=OpenCode, and the external configuration's family_id, proving that automatic inheritance accepted the external marker instead of remaining generic or rejecting it. No repository files were changed by the check.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:646-666
  - src/harpia/config/project_origin.py:53-125
- Violated criterion: OBJ-003 and acceptance criterion 2: automatic inheritance must require the resolved Harpia marker to belong to the Git source root.
- Detail: The automatic branch resolves the source using resolve_local_instance(source_root) without no_follow_metadata=True. project_origin.py first lstat-checks presence, but when no_follow_metadata is false it replaces the lstat result with os.stat() for both .harpia and project.yml and loads the marker through the normal following read. create_worktree.py then accepts the result when resolved_source.directory == source_root. A symlink marker therefore satisfies the directory equality while its target can be outside the Git root. The subsequent native-root copy boundary does not repair this provenance error because the untrusted metadata has already selected the identity and harness behavior.
- Potential solution: Use the no-follow metadata resolution for automatic inheritance and treat a symlinked .harpia directory or marker, a non-directory parent, or a non-regular marker as an invalid automatic source. Keep the resolved marker and its parent descriptor-relative to the Git source root if a stronger concurrent guarantee is required.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 690.2360899985069
- Token usage: input: 1782; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.9; margin=0.83; probabilities: evidence_missing=0.07, reachable=0.9, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Medium — FS-CORR-001-READER-DOTDOT-001

- Level: Medium
- Position: 1
- Summary: read_regular_file_bytes can escape its root through dot-dot components
- Cause: The helper checks candidate.relative_to(root) lexically but does not normalize or reject relative.parts containing .. before opening components. Its descriptor loop then opens .. with dir_fd, allowing multiple upward traversals beyond the root descriptor.
- Impact: A caller-supplied path can make the supposedly root-contained reader open and disclose a regular file outside the requested root, defeating the no-follow containment boundary. The current automatic caller uses a fixed marker path, but the exported shared helper is unsafe for any future or existing caller that passes an untrusted relative path.
- Evidence: A supplemental isolated check created /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001/root/a and an external sibling out/secret. Calling read_regular_file_bytes(root / 'a/../../out/secret', root=root) returned the external bytes 'outside' rather than rejecting the path.
- References:
  - src/harpia/scaffolding/writer.py:285-315
  - src/harpia/scaffolding/writer.py:320-330
- Violated criterion: Filesystem path-containment requirement and the task's bounded writer/read_regular_file_bytes safety boundary: .. inputs must be normalized and rejected when they escape the intended root.
- Detail: candidate.relative_to(root) accepts a lexical descendant containing dot-dot components. The loop opens each component relative to the current descriptor; for a/../../out/secret it opens a, then .. back to root, then .. to root's parent, and finally out/secret outside the root. O_NOFOLLOW protects each named component from symlink following but does not prevent .. from moving the descriptor outside the boundary, so no-follow alone is insufficient.
- Potential solution: Canonicalize the root to the intended directory, parse the candidate lexically, and normalize its relative components with an explicit stack that rejects any .. attempting to pop above the root (or reject .. entirely for this helper). Open only the validated normalized components descriptor-relatively, retaining O_NOFOLLOW and the regular-file/nonblocking checks.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 337.49041400733404
- Token usage: input: 1712; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.91; margin=0.86; probabilities: evidence_missing=0.05, reachable=0.91, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, mismatch=0.04, missing=0.03, unclear=0.0
