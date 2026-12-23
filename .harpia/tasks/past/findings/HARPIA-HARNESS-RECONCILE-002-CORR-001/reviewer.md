---
participant_id: reviewer
task_id: HARPIA-HARNESS-RECONCILE-002-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 03280e4a6a7f718b51c40276681022401c33c71d06cb149332bf293838c7dfd0
findings:
- id: REV-CORR-001
  level: Medium
  position: 0
  summary: Corrective rollback verification reports a false rollback failure for a pre-existing non-regular harness target in the installer path.
  cause: The corrective lexical-absence block in _restore_targets treats a None snapshot as 'originally absent', but the installer's snapshot producer _snapshot_targets records None for an already-existing non-regular entry (directory, FIFO), so the new verification demands absence of a path that was never absent and classifies its untouched preservation as a failed restoration.
  impact: 'When installation fails with a pre-existing non-regular harness target present, the rollback raises ''MCP registration rollback failed: harness rollback verification failed: <path>'' for an object that was never modified, demoting the actual failure to the exception cause chain and misleading the user about recovery state and what to inspect before retry - the mirror image of accepted finding QA-HARNESS-RECONCILE-001.'
  potential_solution: 'Make snapshot producers and verification agree on absence: have _snapshot_targets skip or distinctly record extant non-regular entries (as it already skips symlinked paths at registration.py:238), or have _restore_targets verify lexical absence only for targets recorded as lstat-absent at snapshot time; keep the reconcile-path snapshot source unchanged so the new non-regular-survivor disclosure stays intact. Add an installer regression (register_installation with a pre-existing directory or FIFO at one adapter target and a failing registration at another) asserting the true failure is reported without a false ''rollback failed'' verdict, alongside the existing register_harnesses regression.'
  references:
  - src/harpia/install/registration.py:240
  - src/harpia/install/registration.py:277
  - src/harpia/install/registration.py:176
  - src/harpia/install/registration.py:185
  - tests/test_harness_detection_install.py:618
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-HARNESS-RECONCILE-002-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 03280e4a6a7f718b51c40276681022401c33c71d06cb149332bf293838c7dfd0

## Finding Medium — REV-CORR-001

- Level: Medium
- Position: 0
- Summary: Corrective rollback verification reports a false rollback failure for a pre-existing non-regular harness target in the installer path.
- Cause: The corrective lexical-absence block in _restore_targets treats a None snapshot as 'originally absent', but the installer's snapshot producer _snapshot_targets records None for an already-existing non-regular entry (directory, FIFO), so the new verification demands absence of a path that was never absent and classifies its untouched preservation as a failed restoration.
- Impact: When installation fails with a pre-existing non-regular harness target present, the rollback raises 'MCP registration rollback failed: harness rollback verification failed: <path>' for an object that was never modified, demoting the actual failure to the exception cause chain and misleading the user about recovery state and what to inspect before retry - the mirror image of accepted finding QA-HARNESS-RECONCILE-001.
- Evidence: Supplemental isolated check in /tmp/opencode/HARPIA-HARNESS-RECONCILE-002-CORR-001/repro_b_install_rollback.py (synthetic adapters, isolated HOME/XDG, copied source trees; no repository suite run). With a pre-existing directory at one harness target and a synthetic failing registration at another, _snapshot_targets recorded None for the directory target and register_installation raised RuntimeError 'MCP registration rollback failed: harness rollback verification failed: <...>/home/cfg/claude.json' with 'No harness registration succeeded: ...' only as __cause__; the directory content 'keep' was preserved. The identical scenario against a copy of registration.py with the 7-line corrective block reverted raised 'No harness registration succeeded: ...' with clean rollback, attributing the misclassification to the corrective block. The added installer regression tests/test_harness_detection_install.py:618 exercises only register_harnesses, whose per-adapter snapshots raise on extant non-regular targets and therefore cannot expose this path.
- References:
  - src/harpia/install/registration.py:240
  - src/harpia/install/registration.py:277
  - src/harpia/install/registration.py:176
  - src/harpia/install/registration.py:185
  - tests/test_harness_detection_install.py:618
- Violated criterion: Acceptance criterion AC-2 of HARPIA-HARNESS-RECONCILE-002-CORR-001 ('retain existing behavior for successfully restored regular files and correct existing-target snapshots ... and check installer/shared rollback consumers as appropriate') and OBJ-002 ('Accurately report incomplete rollback'): rollback classification must remain accurate on shared consumers, and an untouched pre-existing entry is not an incomplete rollback.
- Detail: The corrective change is the 7-line lstat block added to _restore_targets verification (src/harpia/install/registration.py:277-283), the only working-tree delta in that file (git diff vs HEAD). Its semantics are correct wherever snapshots truthfully distinguish 'absent' from 'present': the reconcile path (engine _snapshot, harness_reconcile.py:55-66, uses lstat and _read_regular_bytes and rejects extant non-regular targets as 'configuration could not be safely inspected') and register_harnesses' per-adapter snapshot loop (registration.py:41-47, raises 'Unsafe harness configuration path' for extant non-regular targets). The third producer, _snapshot_targets (registration.py:227-243, called at registration.py:112 for register_installation), records 'target.read_bytes() if target.is_file() else None', i.e. None for an already-existing directory/FIFO/socket target. For such a target the new block appends 'harness rollback verification failed' and raises, so register_installation's rollback (registration.py:173-186) replaces the real error with 'MCP registration rollback failed: ...' even though restoration correctly preserved the pre-existing object. Before the corrective block the same scenario verified clean for that target and surfaced 'No harness registration succeeded: ...' (demonstrated by the src_pre run). This is a behavior regression in exactly the shared installer consumer AC-2 told the implementer to check; the added installer regression (test_installer_reports_surviving_nonregular_registration) covers only register_harnesses and misses the _snapshot_targets-sourced rollback. The preservation half of the operator's disposition holds (unknown objects are not deleted); only the classification is wrong, in the pessimistic direction. Scope notes: the reconcile command itself is fully covered by the fix and by test_nonregular_partial_registration_is_preserved_and_reported (failure and interruption parameterizations, directory/symlink/fifo kinds), which is discriminating (the pre-fix message 'previous configuration restored' lacks 'rollback failed'). Severity is Medium for parity with the accepted mirror finding QA-HARNESS-RECONCILE-001 (same misleading-recovery-disclosure class), reduced likelihood (requires a pre-existing non-regular entry at a supported harness target plus a registration failure).
- Potential solution: Make snapshot producers and verification agree on absence: have _snapshot_targets skip or distinctly record extant non-regular entries (as it already skips symlinked paths at registration.py:238), or have _restore_targets verify lexical absence only for targets recorded as lstat-absent at snapshot time; keep the reconcile-path snapshot source unchanged so the new non-regular-survivor disclosure stays intact. Add an installer regression (register_installation with a pre-existing directory or FIFO at one adapter target and a failing registration at another) asserting the true failure is reported without a false 'rollback failed' verdict, alongside the existing register_harnesses regression.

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
