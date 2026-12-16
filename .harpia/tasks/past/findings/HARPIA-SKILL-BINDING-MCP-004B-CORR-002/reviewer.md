---
participant_id: reviewer
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: eae13193a5a07a1d0344eb22fbb95c0a1ef51a2e16e147ac46ce53c93f6efac4
findings:
- id: corr002-fs-special-block-001
  level: Low
  position: 0
  summary: Two binding-path reads open their targets without O_NONBLOCK, so a special file swapped in after the type check blocks the operation indefinitely instead of failing closed
  cause: writer._write_file's replace branch lstat-checks the target and then opens it with only O_RDONLY|O_NOFOLLOW (src/harpia/scaffolding/writer.py:283-292), and _read_project_config_bytes opens the project marker with O_RDONLY|O_NOFOLLOW|O_CLOEXEC (src/harpia/config/project_config.py:384-388); neither open carries O_NONBLOCK, although the sibling no-follow reader _read_native_regular_bytes adds it specifically so a FIFO cannot block before the fstat rejection (src/harpia/agents/materialization.py:722-730).
  impact: A target swapped to a FIFO (or other blocking special file) between the type check and the open hangs the binding — or any bounded write through the shared writer — indefinitely inside open(2), leaving already-applied plan entries on disk with no error, no rollback, and no completion. Deterministic special files are rejected correctly; only the check-to-open interleaving hangs, and it is the same race class the corrected reader was hardened against.
  potential_solution: Add O_NONBLOCK alongside O_NOFOLLOW at writer.py:292 and project_config.py:384 and reject non-regular descriptors via fstat before reading, mirroring _read_native_regular_bytes; regular-file reads ignore O_NONBLOCK, so correct behavior is unchanged.
  references:
  - src/harpia/scaffolding/writer.py:292
  - src/harpia/config/project_config.py:384
  - src/harpia/agents/materialization.py:722
  - src/harpia/agents/materialization.py:726
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: corr002-diagnostic-conflict-path-001
  level: Informational
  position: 1
  summary: A write-boundary conflict on the native agent target is reported as a project-config write failure naming project.yml
  cause: '_replace_config_if_unchanged wraps any ProjectWriteError from the combined native-plus-config transaction as ValueError(''Project config conflict: write failed for {path}'') with path fixed to .harpia/project.yml (src/harpia/engine/use_cases/bind_skills.py:44-67), even when the failing entry is the agent-file replacement rejected by the new expected-byte check (src/harpia/scaffolding/writer.py:307-308).'
  impact: The deterministic late-user-edit conflict that this cycle's expected-byte boundary closes is surfaced with a message naming a file whose write never failed and a conflict category that is wrong, misdirecting operator recovery in the same way the corrected marker-inconsistent diagnostic did. Behavior itself remains fail closed and the user's bytes are preserved.
  potential_solution: Propagate the failing path from ProjectWriteError (its cause already names the true target) into the raised ValueError, or raise an agent-target conflict when the failing entry is the native replacement; tighten the late-user-edit test to assert the message names the failing file. The non-regular-target wording in _read_native_regular_bytes can be split from the changed-target case in the same pass.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:67
  - src/harpia/scaffolding/writer.py:307
  - tests/test_skill_binding_mcp.py:484
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: corr002-receipt-changed-paths-001
  level: Informational
  position: 2
  summary: The bind receipt omits changed paths entirely, so rewritten files are reported in no field
  cause: created_files reports only transaction._created_files (creations), preserved_files only materialization.preserved (unchanged paths), and the replaced native agent target and the rewritten project.yml live in ProjectWriteTransaction._replaced_files, which no result or payload field exposes (src/harpia/engine/use_cases/bind_skills.py:243-256, src/harpia/scaffolding/writer.py:58-76, src/harpia/adapters/mcp/translator.py:331-345).
  impact: 'The named defect is fixed — the rewritten project.yml is no longer reported as preserved and every listed path is accurate — but the acceptance criterion''s ''distinguish changed'' half is only observable by omission: an MCP client cannot tell which paths the operation changed, including the rewritten native agent target, which the contract text in docs/mcp-interface.md does not mention.'
  potential_solution: Either add a closed updated_files field populated from the transaction's replaced paths (native target and project.yml) with focused payload assertions, or extend the documented receipt contract to state that rewritten paths appear in neither array; if the operator accepts the omission-only reading, no code change is required and only the documentation sentence needs the agent-target case added.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:255
  - src/harpia/scaffolding/writer.py:58
  - src/harpia/adapters/mcp/translator.py:331
  - docs/mcp-interface.md:70
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-SKILL-BINDING-MCP-004B-CORR-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: eae13193a5a07a1d0344eb22fbb95c0a1ef51a2e16e147ac46ce53c93f6efac4

## Finding Low — corr002-fs-special-block-001

- Level: Low
- Position: 0
- Summary: Two binding-path reads open their targets without O_NONBLOCK, so a special file swapped in after the type check blocks the operation indefinitely instead of failing closed
- Cause: writer._write_file's replace branch lstat-checks the target and then opens it with only O_RDONLY|O_NOFOLLOW (src/harpia/scaffolding/writer.py:283-292), and _read_project_config_bytes opens the project marker with O_RDONLY|O_NOFOLLOW|O_CLOEXEC (src/harpia/config/project_config.py:384-388); neither open carries O_NONBLOCK, although the sibling no-follow reader _read_native_regular_bytes adds it specifically so a FIFO cannot block before the fstat rejection (src/harpia/agents/materialization.py:722-730).
- Impact: A target swapped to a FIFO (or other blocking special file) between the type check and the open hangs the binding — or any bounded write through the shared writer — indefinitely inside open(2), leaving already-applied plan entries on disk with no error, no rollback, and no completion. Deterministic special files are rejected correctly; only the check-to-open interleaving hangs, and it is the same race class the corrected reader was hardened against.
- Evidence: Supplemental probes on synthetic fixtures in /tmp/opencode/HARPIA-SKILL-BINDING-MCP-004B-CORR-002/reviewer-supplemental (repository package imported read-only; repository suite not rerun). supp_writer_swap2.py: a FIFO renamed over the target between _write_file's own lstat gate and its os.open (swap triggered on the second lstat, plan validation being the first) blocked the child process until the 6 s harness timeout — the writer never failed closed. supp_fs_probes.py p5: load_project_config_with_bytes(marker, no_follow=True) on a FIFO marker blocked until timeout at project_config.py:384. Probes p1, p2, p3, p6 confirm the deterministic cases fail closed quickly: FIFO agent target rejected by _read_native_regular_bytes, FIFO marker rejected by resolve_local_instance before any open, FIFO replace target rejected at the writer's lstat gate, and the hardened native reader rejecting a FIFO without blocking.
- References:
  - src/harpia/scaffolding/writer.py:292
  - src/harpia/config/project_config.py:384
  - src/harpia/agents/materialization.py:722
  - src/harpia/agents/materialization.py:726
- Violated criterion: Axis 2: Keep symlink, special-file, user-edit, and deterministic conflict behavior fail closed (acceptance criterion: agent and project metadata reads do not follow unsafe symlink targets, and expected-byte checks reach the actual replacement boundary).
- Detail: The cycle corrected exactly this failure mode in the binding's native-target reader: _read_native_regular_bytes opens the final component with O_NONBLOCK and comments that a FIFO would otherwise block in open before the fstat rejection can run (materialization.py:722-730), and the architect's FIFO analysis named that requirement explicitly. The two sibling reads of the same binding flow were left without the flag. At the writer side the window is the single-syscall gap between the lstat regular-file gate (writer.py:284-291) and os.open (writer.py:292); at the config side it is the gap between project_origin's S_ISREG marker check (project_origin.py:122-128) and the no-follow open (project_config.py:384). Both deterministic cases fail closed (supplemental probes p2 and p3), so the deviation is confined to the swap interleaving — the same interleaving that accepted findings corr001-review2-fs-race-001 and corr-symlink-read-001 targeted and this cycle accepted for correction, not for documentation. The documented concurrency/interruption limitation covers phase overlap and process-kill recovery; a blocking open is neither a lost update nor an interruption, and the axis requires special-file behavior to fail closed. The writer's replace branch is the write boundary this cycle added expected_bytes to and is shared by init, implement_stack, and binding writes, so the hang wedges any bounded replacement mid-transaction after earlier plan entries have already been applied. Severity is kept Low because the deterministic paths are correctly fail closed, the window is one syscall wide, and a concurrent local actor with write access to the target directory is required. The dedicated FIFO deadline test was removed by recorded operator decision while production O_NONBLOCK hardening was retained as the guarantee; these two sites lack that hardening.
- Potential solution: Add O_NONBLOCK alongside O_NOFOLLOW at writer.py:292 and project_config.py:384 and reject non-regular descriptors via fstat before reading, mirroring _read_native_regular_bytes; regular-file reads ignore O_NONBLOCK, so correct behavior is unchanged.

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

## Finding Informational — corr002-diagnostic-conflict-path-001

- Level: Informational
- Position: 1
- Summary: A write-boundary conflict on the native agent target is reported as a project-config write failure naming project.yml
- Cause: _replace_config_if_unchanged wraps any ProjectWriteError from the combined native-plus-config transaction as ValueError('Project config conflict: write failed for {path}') with path fixed to .harpia/project.yml (src/harpia/engine/use_cases/bind_skills.py:44-67), even when the failing entry is the agent-file replacement rejected by the new expected-byte check (src/harpia/scaffolding/writer.py:307-308).
- Impact: The deterministic late-user-edit conflict that this cycle's expected-byte boundary closes is surfaced with a message naming a file whose write never failed and a conflict category that is wrong, misdirecting operator recovery in the same way the corrected marker-inconsistent diagnostic did. Behavior itself remains fail closed and the user's bytes are preserved.
- Evidence: Supplemental probe p7 (/tmp/opencode/HARPIA-SKILL-BINDING-MCP-004B-CORR-002/reviewer-supplemental/supp_fs_probes.py): injecting a user edit of .opencode/agents/planner.md between planning and write_project_files makes bind_skills raise ValueError 'Project config conflict: write failed for .../.harpia/project.yml' while planner.md retains the user content and project.yml was never the conflicting path. tests/test_skill_binding_mcp.py:484-487 asserts only match='conflict', so the repository test cannot observe the misattribution.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:67
  - src/harpia/scaffolding/writer.py:307
  - tests/test_skill_binding_mcp.py:484
- Violated criterion: Axis 3 receipts/diagnostics correctness, carrying CORR-001 Axis 3 'Preserve and report a closed conflict for user-modified or unowned files': the conflict is preserved and closed, but the report names the wrong file and category.
- Detail: The cycle's named diagnostic fix is correct: the one-time binding refusal now reports 'Project skill binding is a one-time action; binding a different target agent is not supported' (bind_skills.py:139-144) and is tested. This finding concerns the sibling diagnostic on the new write-boundary failure path created by the expected_bytes work: when the agent target's write-boundary comparison fails, ProjectWriteError already carries the true failing target in its cause ('Replacement target changed: <agent path>'), but _replace_config_if_unchanged discards it from the surfaced message and substitutes the config path. The failure is deterministic whenever a user edit lands between planning and the write — the exact scenario test_agent_write_boundary_expected_bytes_rejects_late_user_edit covers — so the wrong name is not an exotic path. Related cosmetic wording at the same class of boundary: _read_native_regular_bytes reports 'Agent target conflict: target changed' for a merely non-regular target (materialization.py:740-743), where nothing changed. No behavior violates a fail-closed requirement; the deviation is diagnostic accuracy only.
- Potential solution: Propagate the failing path from ProjectWriteError (its cause already names the true target) into the raised ValueError, or raise an agent-target conflict when the failing entry is the native replacement; tighten the late-user-edit test to assert the message names the failing file. The non-regular-target wording in _read_native_regular_bytes can be split from the changed-target case in the same pass.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 361.75064999770257
- Token usage: input: 2103; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.02, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.74; probabilities: evidence_missing=0.11, reachable=0.85, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, mismatch=0.03, missing=0.02, unclear=0.0

## Finding Informational — corr002-receipt-changed-paths-001

- Level: Informational
- Position: 2
- Summary: The bind receipt omits changed paths entirely, so rewritten files are reported in no field
- Cause: created_files reports only transaction._created_files (creations), preserved_files only materialization.preserved (unchanged paths), and the replaced native agent target and the rewritten project.yml live in ProjectWriteTransaction._replaced_files, which no result or payload field exposes (src/harpia/engine/use_cases/bind_skills.py:243-256, src/harpia/scaffolding/writer.py:58-76, src/harpia/adapters/mcp/translator.py:331-345).
- Impact: The named defect is fixed — the rewritten project.yml is no longer reported as preserved and every listed path is accurate — but the acceptance criterion's 'distinguish changed' half is only observable by omission: an MCP client cannot tell which paths the operation changed, including the rewritten native agent target, which the contract text in docs/mcp-interface.md does not mention.
- Evidence: Supplemental probes p8 (supp_fs_probes.py) and the real-init scenarios (supp_init_bind_e2e.py): after binding against an init-generated planner.md, created_files contains only the new fastmcp skill package and preserved_files only the unchanged project-discovery skill package; the rewritten .opencode/agents/planner.md and .harpia/project.yml appear in neither array. The identical-retry fast path returns both arrays empty (bind_skills.py:145-156). Repository tests assert only that project.yml is absent from preserved_files (tests/test_skill_binding_mcp.py:218-222) and that retry.created_files is empty (tests/test_skill_binding_mcp.py:240).
- References:
  - src/harpia/engine/use_cases/bind_skills.py:255
  - src/harpia/scaffolding/writer.py:58
  - src/harpia/adapters/mcp/translator.py:331
  - docs/mcp-interface.md:70
- Violated criterion: Acceptance criterion 'Receipts distinguish changed and preserved paths accurately' (partially: preserved reporting is accurate and the rewritten config is correctly excluded, but changed paths are distinguished by no receipt field).
- Detail: The accepted remediation for mcp-bind-receipt-preserved-path-001 explicitly allowed the omission-only option ('omit it from preserved_files if those arrays are intended only for native materialization'), and that option is delivered: preserved contains only unchanged paths, created only newly created ones, and docs/mcp-interface.md:70-72 documents the two arrays as covering only newly created and unchanged paths and calls out project.yml as intentionally not preserved. The residual is shape completeness rather than inaccuracy: rewritten paths (the replaced agent definition and project.yml) fall into a third, unreported category, and the documentation names only project.yml, not the rewritten native target. The identical-retry receipt (created_files=(), preserved_files=()) likewise reports nothing while the binding state is preserved. Whether the criterion requires an explicit updated category or is satisfied by accurate non-overlapping claims is a reading the architect/operator should settle; this finding records the observable shape so that decision is explicit.
- Potential solution: Either add a closed updated_files field populated from the transaction's replaced paths (native target and project.yml) with focused payload assertions, or extend the documented receipt contract to state that rewritten paths appear in neither array; if the operator accepts the omission-only reading, no code change is required and only the documentation sentence needs the agent-target case added.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 291.4168199968117
- Token usage: input: 2055; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.77; margin=0.63; probabilities: evidence_missing=0.14, reachable=0.77, unclear=0.06, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.89; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.94, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.93; probabilities: aligned=0.95, mismatch=0.02, missing=0.01, unclear=0.02
