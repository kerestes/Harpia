---
participant_id: security-reviewer
task_id: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 3073fbf4f5e32df0f81c9a498a0c7388acb29d74c02de12c9901b53623f193e6
findings:
- id: sec-corr001-source-marker-symlink-001
  level: Medium
  position: 0
  summary: Automatic inheritance accepts a Harpia marker redirected outside the Git source root.
  cause: The automatic path calls resolve_local_instance(source_root) with no_follow_metadata=False and then treats resolved_source.directory == source_root as sufficient. The resolver follows a symlinked .harpia directory or project.yml, so that equality does not prove that the loaded marker is owned by the Git source root.
  impact: A repository containing an untracked .harpia symlink or .harpia/project.yml symlink can cause create_worktree to read a valid project configuration from an unrelated directory, derive the new worktree identity from it, and serialize that external metadata into the destination. This crosses the intended source-root ownership boundary and can disclose or contaminate project identity/configuration state when an untrusted repository is processed.
  potential_solution: Resolve the automatic source instance through a no-follow metadata mode and fail closed if .harpia or project.yml is a symlink or other unsafe entry before accepting automatic inheritance. Keep the existing source-root equality check, and add a regression covering both a symlinked .harpia parent and a symlinked final project.yml whose targets are valid external Harpia metadata.
  references:
  - src/harpia/engine/use_cases/create_worktree.py:646-666
  - src/harpia/config/project_origin.py:53-55
  - src/harpia/config/project_origin.py:93-125
  - tests/test_worktree_preparation.py:211-281
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 3073fbf4f5e32df0f81c9a498a0c7388acb29d74c02de12c9901b53623f193e6

## Finding Medium — sec-corr001-source-marker-symlink-001

- Level: Medium
- Position: 0
- Summary: Automatic inheritance accepts a Harpia marker redirected outside the Git source root.
- Cause: The automatic path calls resolve_local_instance(source_root) with no_follow_metadata=False and then treats resolved_source.directory == source_root as sufficient. The resolver follows a symlinked .harpia directory or project.yml, so that equality does not prove that the loaded marker is owned by the Git source root.
- Impact: A repository containing an untracked .harpia symlink or .harpia/project.yml symlink can cause create_worktree to read a valid project configuration from an unrelated directory, derive the new worktree identity from it, and serialize that external metadata into the destination. This crosses the intended source-root ownership boundary and can disclose or contaminate project identity/configuration state when an untrusted repository is processed.
- Evidence: I ran isolated synthetic checks under /tmp/opencode/HARPIA-PRE-012-LIFECYCLE-PREREQUISITES-001-CORR-001 without modifying the repository or rerunning its suite. In one case source/.harpia was an untracked symlink to an external directory containing a valid project.yml; dispatch(CreateWorktreeRequest(..., preparation default 'none')) returned ACCEPTED with automatic preparation 'copy' and the external family_id. In a second case source/.harpia/project.yml was an untracked symlink to an external valid marker; the operation likewise returned ACCEPTED with the external family_id. The destination Git checkout did not contain those untracked links, so the new .harpia/project.yml was created from the externally resolved configuration. The source-side resolver explicitly follows links in its default mode at project_origin.py:93-125, while the automatic caller uses that default at create_worktree.py:649 and only compares the logical ancestor path at :652.
- References:
  - src/harpia/engine/use_cases/create_worktree.py:646-666
  - src/harpia/config/project_origin.py:53-55
  - src/harpia/config/project_origin.py:93-125
  - tests/test_worktree_preparation.py:211-281
- Violated criterion: Automatic inheritance requires the resolved Harpia marker to belong to the Git source root.
- Detail: The correction fixed nested-repository ancestor adoption by checking the returned LocalInstance.directory, but that check is insufficient when the source-root .harpia entry or its final project.yml is a symlink. resolve_local_instance defaults to following both links, then returns LocalInstance(ancestor=source_root, metadata=the external file). Because normal Harpia metadata may be untracked, Git creates a clean destination without the source link; the automatic preparation then writes a new marker containing the externally loaded identity. The destination no-follow reader correctly rejects links in the destination, but it does not prevent this source-side redirection. This is a reachable path through the default create_worktree flow for a local repository with a crafted native-looking Harpia marker.
- Potential solution: Resolve the automatic source instance through a no-follow metadata mode and fail closed if .harpia or project.yml is a symlink or other unsafe entry before accepting automatic inheritance. Keep the existing source-root equality check, and add a regression covering both a symlinked .harpia parent and a symlinked final project.yml whose targets are valid external Harpia metadata.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 434.84073800209444
- Token usage: input: 2052; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.94; margin=0.9; probabilities: evidence_missing=0.04, reachable=0.94, unclear=0.01, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.97, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
