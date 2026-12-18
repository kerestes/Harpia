---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-HARNESS-003-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: dd174980e498c387c35674a85411eeef270a58b606f6a92aaceea9cb54025d9d
findings:
- id: sec-corr-001-001
  level: Medium
  position: 0
  summary: Global installation rollback still writes through a pre-existing symlinked harness config parent that the per-harness check rejected without writing
  cause: 'register_harnesses correctly refuses unsafe paths, but register_installation separately snapshots every supported adapter with _snapshot_targets, which checks only the final component for a symlink, reads through a symlinked parent, and stores the outside bytes (or None on error). On any later failure, including the guaranteed ''no harness registration succeeded'' RuntimeError for a sole symlinked harness, its except handler calls _restore_targets on that global snapshot. _restore_targets has no parent-symlink check: for stored bytes it does target.parent.mkdir(parents=True, exist_ok=True) and target.write_bytes(content) through the symlink; for None it can unlink a regular file reached through the link. The regression test only exercises register_harnesses directly, never the integrated register_installation/continuation path, so it passes while the production path violates the criterion.'
  impact: 'A pre-existing symlinked configuration parent (for example ~/.codex -> an outside directory chosen by the user or planted before install) is written by Harpia rollback even though Harpia judged the path unsafe and never mutated it through the adapter. In the static case this rewrites identical snapshot bytes through the link (observable as mtime/content write to the outside file), breaking the fail-closed invariant that rejected unsafe paths are never written; files/intervening state reached through the link are also subject to unlink/write_bytes by the global restore, which additionally snapshots and restores harnesses that were never attempted. No concurrent-swap race is claimed: this is the accepted non-race aspect of SEC-001 and it remains open in the integrated flow.'
  potential_solution: Exclude symlinked-component targets from _snapshot_targets (record them as unsafe/no-restore rather than None-bytes) and/or add the same any-component-is_symlink guard at the top of _restore_targets for both write and unlink branches, so rejected paths are never written by global rollback. Prefer one snapshot authority (per-harness) to avoid divergence. Add an integrated test through register_installation with a symlinked parent and pre-existing outside file asserting content and mtime_ns unchanged after the no-success failure. Re-run the architect full suite after the fix since code will change.
  references:
  - src/harpia/install/registration.py:218
  - src/harpia/install/registration.py:237
  - src/harpia/install/registration.py:164
  - src/harpia/install/registration.py:40
  - tests/test_harness_detection_install.py:512
  - .harpia/tasks/current.md:43
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: sec-corr-001-002
  level: Low
  position: 1
  summary: 116 skipped tests and 22 mypy errors leave security-relevant surfaces without passing evidence; suite pass must not be read as security coverage
  cause: The architect recorded 1651 passed / 116 skipped (operator-authorized) and mypy exit 1 with 22 errors deferred to card 005/reconciliation. The skipped set includes safety checks across init, skill binding, diagnostics, reviewer/model resolution, and model-configuration privacy (e.g. dozens of '@pytest.mark.skip(reason="No global harness; ... restores safety checks")' in tests/test_init.py, tests/test_skill_binding_mcp.py, tests/test_diagnostics.py, tests/test_reviewer_model_resolution.py, tests/test_cli_models.py), while the mypy errors are in harness.name consumers (init, dev_setup, implement_stack, bind_skills, diagnostics, model_configuration, resolve_reviewer_models) that cannot currently be type-verified end to end.
  impact: Security-sensitive behavior in those downstream workflows (symlink/rollback handling, secret/model privacy, skill-binding safety, diagnostics redaction) has no passing evidence in this cycle and the broken typing means those consumers are not verified against the new HarnessSettings shape. Treating '1651 passed' as a security pass would silently promote unexercised surfaces; the task itself states restoration is required before main merge.
  potential_solution: Keep the disclosure verbatim in the promotion record; gate main merge on card 005/reconciliation restoring the skipped safety tests, resolving the 22 mypy errors, and a fresh architect full-suite run with zero unauthorized skips in the security-relevant files. Do not downgrade this to a pass in the meantime; no code correction is obvious within this corrective task's scope.
  references:
  - .harpia/tasks/current.md:50
  - .harpia/tasks/current.md:69
  - .harpia/tasks/current.md:71
  - tests/test_skill_binding_mcp.py:90
  - tests/test_diagnostics.py:54
  - tests/test_init.py:163
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-HARNESS-003-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: dd174980e498c387c35674a85411eeef270a58b606f6a92aaceea9cb54025d9d

## Finding Medium — sec-corr-001-001

- Level: Medium
- Position: 0
- Summary: Global installation rollback still writes through a pre-existing symlinked harness config parent that the per-harness check rejected without writing
- Cause: register_harnesses correctly refuses unsafe paths, but register_installation separately snapshots every supported adapter with _snapshot_targets, which checks only the final component for a symlink, reads through a symlinked parent, and stores the outside bytes (or None on error). On any later failure, including the guaranteed 'no harness registration succeeded' RuntimeError for a sole symlinked harness, its except handler calls _restore_targets on that global snapshot. _restore_targets has no parent-symlink check: for stored bytes it does target.parent.mkdir(parents=True, exist_ok=True) and target.write_bytes(content) through the symlink; for None it can unlink a regular file reached through the link. The regression test only exercises register_harnesses directly, never the integrated register_installation/continuation path, so it passes while the production path violates the criterion.
- Impact: A pre-existing symlinked configuration parent (for example ~/.codex -> an outside directory chosen by the user or planted before install) is written by Harpia rollback even though Harpia judged the path unsafe and never mutated it through the adapter. In the static case this rewrites identical snapshot bytes through the link (observable as mtime/content write to the outside file), breaking the fail-closed invariant that rejected unsafe paths are never written; files/intervening state reached through the link are also subject to unlink/write_bytes by the global restore, which additionally snapshots and restores harnesses that were never attempted. No concurrent-swap race is claimed: this is the accepted non-race aspect of SEC-001 and it remains open in the integrated flow.
- Evidence: Code: src/harpia/install/registration.py:218-234 (_snapshot_targets checks only target.is_symlink(), reads via target.is_file()/read_bytes() through parents, collapses OSError to None); registration.py:237-279 (_restore_targets writes/unlinks/reads through path parents with no symlink check on any component); registration.py:164-181 (no-success RuntimeError enters except handler that restores global snapshots); registration.py:40-59 (per-harness path correctly rejects any symlinked component and continues without restore). Test gap: tests/test_harness_detection_install.py:512-530 calls register_harnesses only. Personally verified with an isolated supplemental probe in /tmp/opencode/HARPIA-INSTALL-HARNESS-003-CORR-001/prove_symlink_rollback.py (not a repository-suite rerun): HOME with .codex symlinked to an outside dir containing config.toml=b'original' with mtime pinned to 946684800s; register_installation(..., harnesses=('Codex',)) raised RuntimeError 'No harness registration succeeded: Codex MCP registration failed: Harness configuration could not be safely inspected', content stayed b'original' but mtime changed from 946684800000000000 to 1797548478114377356, proving rollback wrote through the symlinked parent.
- References:
  - src/harpia/install/registration.py:218
  - src/harpia/install/registration.py:237
  - src/harpia/install/registration.py:164
  - src/harpia/install/registration.py:40
  - tests/test_harness_detection_install.py:512
  - .harpia/tasks/current.md:43
- Violated criterion: Acceptance criterion: 'A pre-existing symlinked configuration parent rejected before adapter mutation is not written by the per-harness rollback; an isolated regression test observes the target and reports outcome accurately.' The integrated register_installation rollback writes the target, and the regression test observes only the inner register_harnesses helper.
- Detail: The corrective change fixed the inner helper: register_harnesses (registration.py:40-59) checks (target, *target.parents) for symlinks before snapshotting and, on rejection, appends a failed result without calling the adapter or restoring. Production, however, goes through continuation.finalize_installation -> register_installation (src/harpia/install/continuation.py:120-126), which pre-snapshots ALL supported adapters at registration.py:111 via _snapshot_targets. That snapshot misses parent symlinks, so the outside file's bytes are captured as if owned. When registration then fails overall (sole symlinked harness necessarily yields no completed+owned result, raising at registration.py:164-166), the except block at lines 168-181 restores the global snapshot, and _restore_targets writes those bytes back through the symlinked parent (lines 256-257) — the first and only write to that rejected target, performed by rollback itself. My isolated probe confirms the write via mtime change with content unchanged, exactly the static non-race scenario in scope; I make no claim about concurrent symlink swaps, which the task accepts as residual. The same global snapshot also covers harnesses not in the requested tuple, widening rollback writes beyond attempted adapters. A correct fix must make _snapshot_targets/_restore_targets refuse (exclude and never write/unlink) any target with a symlinked component — mirroring the per-harness check — or eliminate the duplicate global snapshot in favor of the per-harness snapshots, and add an integrated register_installation regression test asserting the outside target's bytes and mtime are untouched.
- Potential solution: Exclude symlinked-component targets from _snapshot_targets (record them as unsafe/no-restore rather than None-bytes) and/or add the same any-component-is_symlink guard at the top of _restore_targets for both write and unlink branches, so rejected paths are never written by global rollback. Prefer one snapshot authority (per-harness) to avoid divergence. Add an integrated test through register_installation with a symlinked parent and pre-existing outside file asserting content and mtime_ns unchanged after the no-success failure. Re-run the architect full suite after the fix since code will change.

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

## Finding Low — sec-corr-001-002

- Level: Low
- Position: 1
- Summary: 116 skipped tests and 22 mypy errors leave security-relevant surfaces without passing evidence; suite pass must not be read as security coverage
- Cause: The architect recorded 1651 passed / 116 skipped (operator-authorized) and mypy exit 1 with 22 errors deferred to card 005/reconciliation. The skipped set includes safety checks across init, skill binding, diagnostics, reviewer/model resolution, and model-configuration privacy (e.g. dozens of '@pytest.mark.skip(reason="No global harness; ... restores safety checks")' in tests/test_init.py, tests/test_skill_binding_mcp.py, tests/test_diagnostics.py, tests/test_reviewer_model_resolution.py, tests/test_cli_models.py), while the mypy errors are in harness.name consumers (init, dev_setup, implement_stack, bind_skills, diagnostics, model_configuration, resolve_reviewer_models) that cannot currently be type-verified end to end.
- Impact: Security-sensitive behavior in those downstream workflows (symlink/rollback handling, secret/model privacy, skill-binding safety, diagnostics redaction) has no passing evidence in this cycle and the broken typing means those consumers are not verified against the new HarnessSettings shape. Treating '1651 passed' as a security pass would silently promote unexercised surfaces; the task itself states restoration is required before main merge.
- Evidence: Task disclosure: .harpia/tasks/current.md:50-53 and Architect verification lines 68-73 (1651 passed, 116 skipped 'not passing evidence', mypy 22 errors deferred, must be repaired before merge to main). Repository: grep found skip markers reasoned 'No global harness; card 005/reconciliation restores safety checks' across tests/test_init.py (many), tests/test_skill_binding_mcp.py:90-627, tests/test_diagnostics.py:54-418, tests/test_reviewer_model_resolution.py:192-335, tests/test_cli_models.py:55-487, tests/test_stack_integration_phase4.py:178. I did not rerun any repository suite per instructions; this finding rests on the architect's recorded evidence and the in-tree skip markers, personally inspected.
- References:
  - .harpia/tasks/current.md:50
  - .harpia/tasks/current.md:69
  - .harpia/tasks/current.md:71
  - tests/test_skill_binding_mcp.py:90
  - tests/test_diagnostics.py:54
  - tests/test_init.py:163
- Violated criterion: Acceptance/verification criterion: skipped checks are transparently reported and 'No downstream limitation is claimed repaired without evidence'; residuals state the skips and mypy failures 'must be restored before main merge'. This finding records that the security gate cannot pass those surfaces on this evidence.
- Detail: This is an evidence finding, not a demonstrated exploit. The disclosure itself is accurate and complete, which is why severity is Low: the risk is downstream misreading. The 116 skips are not random: they concentrate in exactly the workflows the HarnessSettings redesign touched (init, skill binding, diagnostics, reviewer model resolution, stack integration), several guarded by symlink/privacy assertions when enabled. Until card 005 / the post-correction reconciliation restores the global harness consumers, removes the skips, clears the 22 mypy errors, and the architect reruns the full suite, no security claim should attach to those surfaces, and this corrective branch must not merge to main on the strength of the current 1651-passed result. The installer-harness paths exercised by the focused perimeter (registration, detection, InstallRequest rejection) are covered separately and are not impugned by this finding.
- Potential solution: Keep the disclosure verbatim in the promotion record; gate main merge on card 005/reconciliation restoring the skipped safety tests, resolving the 22 mypy errors, and a fresh architect full-suite run with zero unauthorized skips in the security-relevant files. Do not downgrade this to a pass in the meantime; no code correction is obvious within this corrective task's scope.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 235.94440899978508
- Token usage: input: 2245; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.74; margin=0.56; probabilities: aligned=0.74, inconsistent=0.07, insufficient=0.18, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.52; margin=0.08; probabilities: conflict=0.03, outside=0.44, unclear=0.01, within=0.52
  - reachability: choice=evidence_missing; dominant_probability=0.44; margin=0.06; probabilities: evidence_missing=0.44, reachable=0.38, unclear=0.07, unreachable=0.11
  - solution_proportionality: choice=proportionate; dominant_probability=0.5; margin=0.22; probabilities: defensive_only=0.28, overengineering=0.01, proportionate=0.5, scope_expansion=0.21, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0
