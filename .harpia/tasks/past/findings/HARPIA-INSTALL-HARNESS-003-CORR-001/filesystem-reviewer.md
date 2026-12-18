---
participant_id: filesystem-reviewer
task_id: HARPIA-INSTALL-HARNESS-003-CORR-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 77865ffafd5205bace378ef4ae1d4a40562a15549716feaef2f3df0b1b7f2707
findings:
- id: fs-corr001-outer-rollback-symlinked-parent
  level: Medium
  position: 0
  summary: Integrated register_installation rollback still writes through a pre-existing symlinked harness parent that the per-harness guard rejected unwritten
  cause: register_harnesses correctly rejects any target with a symlinked component and skips _restore_targets for that harness (src/harpia/install/registration.py:40-59), but register_installation first captures _snapshot_targets() for ALL supported adapters checking only the final component (registration.py:218-234), reading bytes through a symlinked parent, and on overall failure (e.g. no registration succeeded, registration.py:164-181) _restore_targets unconditionally mkdir+write_bytes or unlink through that parent (registration.py:249-257). The outer snapshot also covers adapters not selected in harnesses, so rollback scope exceeds attempted writes.
  impact: A pre-existing symlinked config parent (e.g. ~/.codex -> dotfiles/outside dir) rejected before any adapter mutation is nevertheless rewritten (truncated and rewritten with snapshot bytes, mtime updated) outside the lexical home root when the integrated install fails overall; content modified legitimately between snapshot and rollback would be clobbered back, and unselected harnesses' outside files are in rollback scope. This negates FS-INSTALL-003-002 correction in the real entry point while the direct register_harnesses test passes.
  potential_solution: 'Apply the same containment rule at the outer layer: in _snapshot_targets reject (exclude from snapshots, do not read) any target whose final component or any parent is a symlink, distinguishing unsafe/unreadable from absent instead of conflating OSError to None; restrict outer snapshots to the harnesses actually attempted (or record per-target ''attempted/snapshotted safely'' eligibility); in _restore_targets recheck parent+final symlink components immediately before unlink/write and report such targets as rollback-incomplete rather than writing through them. Add an integrated register_installation regression test (symlinked parent, single selected harness, and ideally an unselected symlinked harness) asserting outside target bytes AND mtime unchanged.'
  references:
  - src/harpia/install/registration.py:42
  - src/harpia/install/registration.py:111
  - src/harpia/install/registration.py:164-181
  - src/harpia/install/registration.py:218-234
  - src/harpia/install/registration.py:237-257
  - tests/test_harness_detection_install.py:512-530
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: fs-corr001-launcher-rollback-follows-symlink
  level: Low
  position: 1
  summary: External-launcher snapshot/restore in register_installation follows a final-component symlink and rewrites its outside target on rollback, despite write_launcher preserving symlinked launchers
  cause: _snapshot_external_launchers uses path.is_file() (follows final symlink) and stores target bytes, mapping OSError to None (registration.py:184-191); _restore_external_launchers then path.write_bytes(content) or unlink() through the symlink with no is_symlink recheck (registration.py:194-203), while write_launcher itself returns False for symlinked launcher paths (src/harpia/install/finalization.py:30-31).
  impact: If ~/.local/bin/harpia or harpia-mcp is a pre-existing symlink to an outside file, the launcher is preserved by the write attempt but any later overall failure in register_installation rewrites (truncates+writes) the outside target during rollback, updating mtime and clobbering concurrent legitimate edits; a symlinked ~/.local/bin parent is likewise followed. Bounded to two well-known launcher paths and snapshot-identical bytes absent intervening modification, hence Low.
  potential_solution: 'In _snapshot_external_launchers treat any final-component or parent symlink as unsafe: snapshot a distinct sentinel (not None/absent) and skip restore for that path, reporting it preserved; in _restore_external_launchers recheck is_symlink on the path and parents before unlink/write_bytes and collect a rollback-incomplete error instead of following the link. Add a regression test with a symlinked external launcher plus a later failure asserting the outside target''s bytes and mtime are unchanged.'
  references:
  - src/harpia/install/registration.py:184-215
  - src/harpia/install/finalization.py:30-31
  - src/harpia/install/registration.py:168-177
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: fs-corr001-symlink-regression-test-scope-gap
  level: Low
  position: 2
  summary: FS-INSTALL-003-002 regression test exercises only register_harnesses directly, not the integrated register_installation outer rollback that still rewrites the outside target
  cause: test_symlink_parent_is_not_rewritten_on_rejection calls register_harnesses with a real CodexAdapter (tests/test_harness_detection_install.py:512-530) and asserts outside bytes+mtime unchanged, but never calls register_installation, whose _snapshot_targets/_restore_targets outer layer (registration.py:111,168-181,218-257) is the production entry point used by the installer flow.
  impact: 'The focused/full suites pass (architect: 1651 passed, 116 authorized skips) while the integrated path still violates the acceptance criterion, giving false confidence that FS-INSTALL-003-002 is corrected; the unselected-adapter rollback scope is likewise untested.'
  potential_solution: Keep the unit test and add an integrated regression test driving register_installation (transaction HOME via monkeypatch.setenv HOME as other tests in this file do) with a symlinked selected-harness parent and no successful registration, asserting outside bytes and mtime_ns unchanged and the failure is reported; add a variant where the symlinked harness is not selected to bound rollback scope to attempted harnesses.
  references:
  - tests/test_harness_detection_install.py:512-530
  - src/harpia/install/registration.py:83-181
  - .harpia/tasks/current.md:43
  - .harpia/tasks/current.md:69
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-INSTALL-HARNESS-003-CORR-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 77865ffafd5205bace378ef4ae1d4a40562a15549716feaef2f3df0b1b7f2707

## Finding Medium — fs-corr001-outer-rollback-symlinked-parent

- Level: Medium
- Position: 0
- Summary: Integrated register_installation rollback still writes through a pre-existing symlinked harness parent that the per-harness guard rejected unwritten
- Cause: register_harnesses correctly rejects any target with a symlinked component and skips _restore_targets for that harness (src/harpia/install/registration.py:40-59), but register_installation first captures _snapshot_targets() for ALL supported adapters checking only the final component (registration.py:218-234), reading bytes through a symlinked parent, and on overall failure (e.g. no registration succeeded, registration.py:164-181) _restore_targets unconditionally mkdir+write_bytes or unlink through that parent (registration.py:249-257). The outer snapshot also covers adapters not selected in harnesses, so rollback scope exceeds attempted writes.
- Impact: A pre-existing symlinked config parent (e.g. ~/.codex -> dotfiles/outside dir) rejected before any adapter mutation is nevertheless rewritten (truncated and rewritten with snapshot bytes, mtime updated) outside the lexical home root when the integrated install fails overall; content modified legitimately between snapshot and rollback would be clobbered back, and unselected harnesses' outside files are in rollback scope. This negates FS-INSTALL-003-002 correction in the real entry point while the direct register_harnesses test passes.
- Evidence: Supplemental custom check in /tmp/opencode/HARPIA-INSTALL-HARNESS-003-CORR-001/check_outer.py (HOME=synthetic home, ~/.codex symlinked to synthetic outside dir containing config.toml=b'original', supported_adapters patched to real CodexAdapter): register_installation(harnesses=('Codex',)) raised RuntimeError 'No harness registration succeeded: Codex MCP registration failed: Harness configuration could not be safely inspected', content remained b'original' but st_mtime_ns changed (1797548468560173592 -> 1797548468677442289), proving a write through the symlink. Code inspection: _snapshot_targets at registration.py:229 checks only target.is_symlink(), not parents, unlike registration.py:42; _restore_targets write branch at registration.py:256-257 has no symlink recheck for parent or final component (delete branch 251 guards only final component).
- References:
  - src/harpia/install/registration.py:42
  - src/harpia/install/registration.py:111
  - src/harpia/install/registration.py:164-181
  - src/harpia/install/registration.py:218-234
  - src/harpia/install/registration.py:237-257
  - tests/test_harness_detection_install.py:512-530
- Violated criterion: current.md acceptance: 'A pre-existing symlinked configuration parent rejected before adapter mutation is not written by the per-harness rollback' and 'Real partial writes still trigger bounded recovery'; scope 'Avoid rollback on rejected unsafe unwritten paths'
- Detail: Trace: inputs are Path.home()-derived adapter targets. (1) register_harnesses snapshot loop (registration.py:41-46) rejects any (target, *parents) symlink and continues without restore — correct for that layer. (2) register_installation snapshots BEFORE the try via _snapshot_targets (registration.py:111, 218-234): only final-component symlink raises; a symlinked parent is silently followed by target.is_file()/read_bytes(), capturing outside bytes as the snapshot, and any OSError is conflated to None (absent). It iterates supported_adapters(home).values() — all harnesses, not the requested harnesses tuple. (3) When no registration completes owned, RuntimeError at registration.py:166 enters except (168-181) calling _restore_targets(snapshots) for every captured target. (4) _restore_targets (237-279) for content-not-None does parent.mkdir(parents=True, exist_ok=True) + target.write_bytes(content) with no parent/final symlink check (verification branch does guard final symlink, treating it as None, but the write already happened); for content-None it unlinks when is_file and not is_symlink, which still follows a symlinked parent to delete an outside file. My integrated custom check reproduced the write (mtime change) via the public register_installation entry point with a single selected harness, so this is not merely the accepted concurrent-substitution residual: the symlink pre-exists before any operation, no race is needed. Architect full-suite evidence (1651 passed) does not cover this because the regression test calls register_harnesses directly, bypassing register_installation's outer snapshot/restore.
- Potential solution: Apply the same containment rule at the outer layer: in _snapshot_targets reject (exclude from snapshots, do not read) any target whose final component or any parent is a symlink, distinguishing unsafe/unreadable from absent instead of conflating OSError to None; restrict outer snapshots to the harnesses actually attempted (or record per-target 'attempted/snapshotted safely' eligibility); in _restore_targets recheck parent+final symlink components immediately before unlink/write and report such targets as rollback-incomplete rather than writing through them. Add an integrated register_installation regression test (symlinked parent, single selected harness, and ideally an unselected symlinked harness) asserting outside target bytes AND mtime unchanged.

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

## Finding Low — fs-corr001-launcher-rollback-follows-symlink

- Level: Low
- Position: 1
- Summary: External-launcher snapshot/restore in register_installation follows a final-component symlink and rewrites its outside target on rollback, despite write_launcher preserving symlinked launchers
- Cause: _snapshot_external_launchers uses path.is_file() (follows final symlink) and stores target bytes, mapping OSError to None (registration.py:184-191); _restore_external_launchers then path.write_bytes(content) or unlink() through the symlink with no is_symlink recheck (registration.py:194-203), while write_launcher itself returns False for symlinked launcher paths (src/harpia/install/finalization.py:30-31).
- Impact: If ~/.local/bin/harpia or harpia-mcp is a pre-existing symlink to an outside file, the launcher is preserved by the write attempt but any later overall failure in register_installation rewrites (truncates+writes) the outside target during rollback, updating mtime and clobbering concurrent legitimate edits; a symlinked ~/.local/bin parent is likewise followed. Bounded to two well-known launcher paths and snapshot-identical bytes absent intervening modification, hence Low.
- Evidence: Supplemental custom check /tmp/opencode/HARPIA-INSTALL-HARNESS-003-CORR-001/check_launcher.py: synthetic HOME with ~/.local/bin/harpia symlinked to outside victim file; register_installation raised (invalid harnesses) after launcher handling; victim content unchanged but st_mtime_ns changed and link still points at victim, proving rollback write_bytes followed the final symlink. Code: registration.py:188 snapshot via is_file/read_bytes; registration.py:199-203 restore unlink/write_bytes without symlink check; contrast finalization.py:30-31 write_launcher symlink preservation.
- References:
  - src/harpia/install/registration.py:184-215
  - src/harpia/install/finalization.py:30-31
  - src/harpia/install/registration.py:168-177
- Violated criterion: current.md scope 'Correct unsafe pre-existing symlink rollback when an adapter rejects the target without writing; preserve recovery for actual partial writes' and bounded-recovery acceptance criterion (rollback only paths actually written/replaced)
- Detail: register_installation snapshots external launchers at registration.py:112 before writing ~/.local/bin/harpia and harpia-mcp via write_launcher (126-140). write_launcher correctly preserves a final-symlink launcher (returns False, warning appended). However _snapshot_external_launchers (184-191) captures the symlink target's bytes as if it were the launcher file (is_file follows links; OSError -> None conflates dangling/unreadable with absent). On any exception, _restore_external_launchers (194-215) write_bytes(content) through the final symlink (or unlink through a symlinked parent / final link when content is None and is_file true), and its verification read also follows the link. My synthetic check confirmed an mtime-changing rewrite of the outside victim with no concurrent swap required — the link pre-existed. Impact is narrower than the harness-config finding (two launcher paths, same-byte rewrite absent intervening edits), but it is the same 'rollback writes paths the attempt never wrote' defect class in the same corrected function.
- Potential solution: In _snapshot_external_launchers treat any final-component or parent symlink as unsafe: snapshot a distinct sentinel (not None/absent) and skip restore for that path, reporting it preserved; in _restore_external_launchers recheck is_symlink on the path and parents before unlink/write_bytes and collect a rollback-incomplete error instead of following the link. Add a regression test with a symlinked external launcher plus a later failure asserting the outside target's bytes and mtime are unchanged.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 201.91274900025746
- Token usage: input: 2276; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.88; margin=0.82; probabilities: evidence_missing=0.06, reachable=0.88, unclear=0.04, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — fs-corr001-symlink-regression-test-scope-gap

- Level: Low
- Position: 2
- Summary: FS-INSTALL-003-002 regression test exercises only register_harnesses directly, not the integrated register_installation outer rollback that still rewrites the outside target
- Cause: test_symlink_parent_is_not_rewritten_on_rejection calls register_harnesses with a real CodexAdapter (tests/test_harness_detection_install.py:512-530) and asserts outside bytes+mtime unchanged, but never calls register_installation, whose _snapshot_targets/_restore_targets outer layer (registration.py:111,168-181,218-257) is the production entry point used by the installer flow.
- Impact: The focused/full suites pass (architect: 1651 passed, 116 authorized skips) while the integrated path still violates the acceptance criterion, giving false confidence that FS-INSTALL-003-002 is corrected; the unselected-adapter rollback scope is likewise untested.
- Evidence: Test at tests/test_harness_detection_install.py:525-527 invokes register_harnesses directly. My supplemental integrated check (/tmp/opencode/HARPIA-INSTALL-HARNESS-003-CORR-001/check_outer.py) via register_installation with the same symlinked-parent setup showed st_mtime_ns changing on the outside target, demonstrating the uncovered layer. Architect evidence in current.md:69 records 1651 passed, so the gap is in test placement/scope, not suite execution.
- References:
  - tests/test_harness_detection_install.py:512-530
  - src/harpia/install/registration.py:83-181
  - .harpia/tasks/current.md:43
  - .harpia/tasks/current.md:69
- Violated criterion: current.md acceptance: 'an isolated regression test observes the target and reports outcome accurately' (isolated at unit level but not representative of the integrated rollback) and 'Focused tests pass; the architect runs the full suite and transparently reports...'
- Detail: The direct register_harnesses test is well-formed for the per-harness layer (real CodexAdapter, symlinked ~/.codex parent, asserts status failed plus outside bytes and mtime unchanged) and that layer is correct. However production registration flows through register_installation (registration.py:83-181), which adds a second snapshot/restore layer over all supported adapters before/around the per-harness loop. Because the test bypasses that layer, the passing suite cannot distinguish 'per-harness rollback fixed' from 'rollback scope fixed'. The custom integrated check proves the distinction matters. This is a test-evidence finding companion to fs-corr001-outer-rollback-symlinked-parent, not a claim that the existing test is wrong.
- Potential solution: Keep the unit test and add an integrated regression test driving register_installation (transaction HOME via monkeypatch.setenv HOME as other tests in this file do) with a symlinked selected-harness parent and no successful registration, asserting outside bytes and mtime_ns unchanged and the failure is reported; add a variant where the symlinked harness is not selected to bound rollback scope to attempted harnesses.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 180.3826380000828
- Token usage: input: 2033; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.76; probabilities: aligned=0.86, inconsistent=0.03, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.56; margin=0.3; probabilities: evidence_missing=0.26, reachable=0.56, unclear=0.08, unreachable=0.1
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0
