---
participant_id: qa-regression-reviewer
task_id: HARPIA-INSTALL-HARNESS-003-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 8acbdba7628d35bd221fb1a258c2c883eedf2d48daa963976f3821928b03c0d6
findings:
- id: qa-corr001-001
  level: Medium
  position: 0
  summary: Symlink-parent rejection is only proven unwritten at the per-harness helper; the public install rollback still writes through the symlinked parent
  cause: register_harnesses pre-checks every ancestor for symlinks and skips the adapter, but register_installation's outer snapshot in _snapshot_targets checks only target.is_symlink() (not ancestors), reads the outside file through the symlinked parent, and _restore_targets then write_bytes() it back when registration ultimately fails. The committed regression test calls only register_harnesses, so it cannot observe this outer-boundary write.
  impact: In the all-harnesses-failed install path a pre-existing file outside the harness configuration tree, which the adapter rejected without writing, is truncated/rewritten by rollback (same bytes in the observed run, changed mtime). A stale snapshot could therefore clobber content changed after snapshotting, and the test's 'not rewritten / reports outcome accurately' claim is false at the public boundary even though bytes survived in the simple case.
  potential_solution: 'Make the outer snapshot/restore boundary consistent with the per-harness pre-check: record targets with symlinked ancestors as unsafe/excluded (or skip-and-report in restore) instead of snapshotting and writing through them, and add a register_installation-level regression (sole rejected harness, and rejected-plus-later-success) asserting the outside target''s bytes and mtime are unchanged. If identical-byte rewrite through the symlink is intended to be accepted, the criterion and test name must be narrowed to say so explicitly rather than claiming no-write.'
  references:
  - src/harpia/install/registration.py:218
  - src/harpia/install/registration.py:229
  - src/harpia/install/registration.py:237
  - src/harpia/install/registration.py:255
  - src/harpia/install/registration.py:168
  - tests/test_harness_detection_install.py:512
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: qa-corr001-002
  level: Low
  position: 1
  summary: Maintained current-state context still reports pre-correction evidence (1645 passed, correction not implemented) contradicting the architect's recorded 1651-pass corrective verification
  cause: current_state.md was not updated after the corrective implementation and architect verification recorded in the active task; it retains the earlier trail counts and states the approved corrective cycle has not yet been implemented.
  impact: A reader relying on maintained context for promotion/merge decisions sees stale pass counts and a direct contradiction with the frozen-code architect evidence in current.md, weakening evidence integrity for the disclosed 116 skipped checks and 22 mypy errors that must be restored before main merge.
  potential_solution: During the pending context-reviewer pass, update current_state.md to the architect's recorded corrective-cycle facts (1651 passed, 116 disclosed skips not passing evidence, 22 mypy errors deferred to card 005/reconciliation before main merge, code frozen at that evidence) or explicitly date-stamp the paragraph as a pre-correction snapshot superseded by current.md verification.
  references:
  - .harpia/context/current_state.md:12
  - .harpia/tasks/current.md:69
  - .harpia/tasks/current.md:71
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-INSTALL-HARNESS-003-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 8acbdba7628d35bd221fb1a258c2c883eedf2d48daa963976f3821928b03c0d6

## Finding Medium — qa-corr001-001

- Level: Medium
- Position: 0
- Summary: Symlink-parent rejection is only proven unwritten at the per-harness helper; the public install rollback still writes through the symlinked parent
- Cause: register_harnesses pre-checks every ancestor for symlinks and skips the adapter, but register_installation's outer snapshot in _snapshot_targets checks only target.is_symlink() (not ancestors), reads the outside file through the symlinked parent, and _restore_targets then write_bytes() it back when registration ultimately fails. The committed regression test calls only register_harnesses, so it cannot observe this outer-boundary write.
- Impact: In the all-harnesses-failed install path a pre-existing file outside the harness configuration tree, which the adapter rejected without writing, is truncated/rewritten by rollback (same bytes in the observed run, changed mtime). A stale snapshot could therefore clobber content changed after snapshotting, and the test's 'not rewritten / reports outcome accurately' claim is false at the public boundary even though bytes survived in the simple case.
- Evidence: Custom isolated QA test (not repository suite) in /tmp/opencode/HARPIA-INSTALL-HARNESS-003-CORR-001/test_debug.py: HOME=.codex symlinked to outside dir containing config.toml=b'original', sole Codex harness via register_installation raised 'No harness registration succeeded: Codex MCP registration failed: Harness configuration could not be safely inspected'; instrumented _restore_targets was CALLED with snapshot {home/.codex/config.toml: b'original'} and target mtime changed 1797548477648367660 -> 1797548477673332464 while bytes stayed b'original'. A companion run without artificial delay showed identical mtime_ns (same-tick write), confirming the write is timing-masked rather than absent. Repository test tests/test_harness_detection_install.py:512-530 asserts bytes+mtime only for register_harnesses.
- References:
  - src/harpia/install/registration.py:218
  - src/harpia/install/registration.py:229
  - src/harpia/install/registration.py:237
  - src/harpia/install/registration.py:255
  - src/harpia/install/registration.py:168
  - tests/test_harness_detection_install.py:512
- Violated criterion: A pre-existing symlinked configuration parent rejected before adapter mutation is not written by the per-harness rollback; an isolated regression test observes the target and reports outcome accurately (acceptance criterion 1), read at the observable install boundary.
- Detail: register_harnesses (registration.py:40-59) correctly refuses snapshots/adapter when any ancestor is a symlink, and test_symlink_parent_is_not_rewritten_on_rejection proves that helper leaves bytes and mtime untouched. But production installs go through register_installation/continuation.finalize_installation. When no harness completes, the except path (registration.py:168-181) calls _restore_targets(_snapshot_targets()). _snapshot_targets (218-234) only rejects a symlinked final component, so for a symlinked parent it happily snapshots the outside file's bytes; _restore_targets (249-257) mkdirs parents and write_bytes(content) through the symlink, and its verification (266-277) also follows the parent, so verification passes. Content preservation in the simple static case is therefore accidental (writing back identical bytes), not non-write. The QA custom tests are supplemental evidence only and were run outside the repository suite per gate policy; the architect full-suite result was not rerun.
- Potential solution: Make the outer snapshot/restore boundary consistent with the per-harness pre-check: record targets with symlinked ancestors as unsafe/excluded (or skip-and-report in restore) instead of snapshotting and writing through them, and add a register_installation-level regression (sole rejected harness, and rejected-plus-later-success) asserting the outside target's bytes and mtime are unchanged. If identical-byte rewrite through the symlink is intended to be accepted, the criterion and test name must be narrowed to say so explicitly rather than claiming no-write.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 188.09129699911864
- Token usage: input: 2329; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.02, outside=0.01, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.71; margin=0.52; probabilities: evidence_missing=0.07, reachable=0.71, unclear=0.03, unreachable=0.19
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.92; margin=0.85; probabilities: aligned=0.92, mismatch=0.07, missing=0.01, unclear=0.0

## Finding Low — qa-corr001-002

- Level: Low
- Position: 1
- Summary: Maintained current-state context still reports pre-correction evidence (1645 passed, correction not implemented) contradicting the architect's recorded 1651-pass corrective verification
- Cause: current_state.md was not updated after the corrective implementation and architect verification recorded in the active task; it retains the earlier trail counts and states the approved corrective cycle has not yet been implemented.
- Impact: A reader relying on maintained context for promotion/merge decisions sees stale pass counts and a direct contradiction with the frozen-code architect evidence in current.md, weakening evidence integrity for the disclosed 116 skipped checks and 22 mypy errors that must be restored before main merge.
- Evidence: .harpia/context/current_state.md:12-16 states '1645 passed and 116 skipped' and 'The approved installer corrective cycle has not yet been implemented'; .harpia/tasks/current.md:69-73 records the corrective cycle complete suite as '1651 passed, 116 skipped', mypy exit 1 with 22 errors, and application/test files frozen after that point. The two records cannot both describe the same code state.
- References:
  - .harpia/context/current_state.md:12
  - .harpia/tasks/current.md:69
  - .harpia/tasks/current.md:71
- Violated criterion: Focused tests pass; the architect runs the full suite and transparently reports all operator-authorized skipped checks and their safety coverage gaps (acceptance criterion 8) — maintained context must not contradict that recorded evidence at handoff.
- Detail: This is an evidence-integrity/context-currency observation, not a claim that the suite result is wrong: I did not rerun the repository suite (per gate policy, architect evidence in current.md:69-73 is the recorded result: exit 0, 1651 passed, 116 skipped operator-authorized and explicitly not passing evidence, ruff exit 0, git diff --check exit 0, mypy exit 1 with 22 deferred errors). The context-reviewer final pass is still pending in this lifecycle, so the stale paragraph may be scheduled for correction there; until it is corrected, current_state.md misstates both the count and the implementation state. No downstream limitation (init/model-privacy/diagnostics/reviewer-resolution/skill-binding/stack-integration skips, mypy consumers) should be read as repaired from either record.
- Potential solution: During the pending context-reviewer pass, update current_state.md to the architect's recorded corrective-cycle facts (1651 passed, 116 disclosed skips not passing evidence, 22 mypy errors deferred to card 005/reconciliation before main merge, code frozen at that evidence) or explicitly date-stamp the paragraph as a pre-correction snapshot superseded by current.md verification.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 177.80744599986065
- Token usage: input: 1940; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.61; margin=0.29; probabilities: aligned=0.61, inconsistent=0.32, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.58; margin=0.2; probabilities: conflict=0.03, outside=0.38, unclear=0.01, within=0.58
  - reachability: choice=reachable; dominant_probability=0.51; margin=0.33; probabilities: evidence_missing=0.18, reachable=0.51, unclear=0.16, unreachable=0.15
  - solution_proportionality: choice=proportionate; dominant_probability=0.79; margin=0.63; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.79, scope_expansion=0.16, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.79; margin=0.62; probabilities: aligned=0.79, mismatch=0.17, missing=0.03, unclear=0.01
