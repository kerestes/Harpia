---
participant_id: reviewer-2
task_id: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 9a72682882975d9e7669ea7e2ce944576d5c100d22e65f275455045035f0639f
findings:
- id: R2-CORR-001
  level: Low
  position: 0
  summary: Interrupted apply reports 'Current result is uncertain' even when no write began or the bounded rollback fully restored the target.
  cause: 'apply_approved_agent wraps pre-write revalidation and the write call in one except KeyboardInterrupt handler returning a fixed ''Current result is uncertain'' failure text regardless of where the interrupt landed: before write_project_files is entered, or inside it when the opt-in rollback cleared every path and the writer raised ProjectWriteInterrupted with an empty recovery_paths tuple. The CLI then appends ''If the interrupted update left a changed definition, verify it before restarting the harness.'' unconditionally.'
  impact: 'In the two determinate cases the per-item outcome claim is inaccurate: an interrupt during revalidation or renderer refresh reports uncertainty although no write was attempted, and a fully cleaned-up interrupted write is reported as uncertain although the bounded rollback restored the original bytes. Users are told to inspect the target and warned of a possible changed definition that does not exist. The deviation is conservative: no success, atomicity, or durability guarantee is overstated, later items are correctly stopped, prior completed items stay truthful, and surviving recovery paths are reported accurately when non-empty.'
  potential_solution: 'Select the message from the recorded state: report ''interrupted before any write; nothing was changed, rerun --check to confirm'' when the interrupt is caught before the write phase begins (for example by narrowing the except window or setting a write-started flag before write_project_files), report ''interrupted; the bounded rollback restored the previous content'' when ProjectWriteInterrupted.recovery_paths is empty, and keep the current uncertainty wording only when recovery paths survive or the pending-link state could not be verified. Extend the focused interruption test with a pre-write interrupt case and assert state-appropriate wording for the clean-rollback variant. If the operator prefers uniform conservative wording for all interrupt outcomes, record that as an explicit accepted disposition so the accuracy requirement is consciously waived rather than left implicit.'
  references:
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/engine/use_cases/project_agents_update.py:211
  - src/harpia/engine/use_cases/project_agents_update.py:222
  - src/harpia/scaffolding/writer.py:459
  - src/harpia/adapters/cli/commands/project_agents.py:173
  - tests/test_cli_project_agents_update.py:447
  - tests/test_cli_project_agents_update.py:458
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 9a72682882975d9e7669ea7e2ce944576d5c100d22e65f275455045035f0639f

## Finding Low — R2-CORR-001

- Level: Low
- Position: 0
- Summary: Interrupted apply reports 'Current result is uncertain' even when no write began or the bounded rollback fully restored the target.
- Cause: apply_approved_agent wraps pre-write revalidation and the write call in one except KeyboardInterrupt handler returning a fixed 'Current result is uncertain' failure text regardless of where the interrupt landed: before write_project_files is entered, or inside it when the opt-in rollback cleared every path and the writer raised ProjectWriteInterrupted with an empty recovery_paths tuple. The CLI then appends 'If the interrupted update left a changed definition, verify it before restarting the harness.' unconditionally.
- Impact: In the two determinate cases the per-item outcome claim is inaccurate: an interrupt during revalidation or renderer refresh reports uncertainty although no write was attempted, and a fully cleaned-up interrupted write is reported as uncertain although the bounded rollback restored the original bytes. Users are told to inspect the target and warned of a possible changed definition that does not exist. The deviation is conservative: no success, atomicity, or durability guarantee is overstated, later items are correctly stopped, prior completed items stay truthful, and surviving recovery paths are reported accurately when non-empty.
- Evidence: tests/test_cli_project_agents_update.py:453-458 asserts for the clean-rollback variant that the final tree equals the pre-run snapshot with the target absent (rollback verified complete) while line 447 simultaneously asserts 'Current result is uncertain' in stderr; src/harpia/engine/use_cases/project_agents_update.py:211-228 returns the same fixed message for ProjectWriteInterrupted with empty recovery_paths and for interrupts raised before the write call; no focused test injects an interrupt in the pre-write window.
- References:
  - src/harpia/engine/use_cases/project_agents_update.py:218
  - src/harpia/engine/use_cases/project_agents_update.py:211
  - src/harpia/engine/use_cases/project_agents_update.py:222
  - src/harpia/scaffolding/writer.py:459
  - src/harpia/adapters/cli/commands/project_agents.py:173
  - tests/test_cli_project_agents_update.py:447
  - tests/test_cli_project_agents_update.py:458
- Violated criterion: Acceptance criterion 3 of HARPIA-PROJECT-AGENTS-UPDATE-001-CORR-001 (catchable interruption during an approved write must report completed/uncertain state and bounded recovery truthfully) and OBJ-003 (report interrupted application outcomes accurately).
- Detail: Three sub-cases share one hard-coded outcome. First, a catchable interrupt raised during _revalidate_instance, inventory lookup, or the refreshed _inspect_agent render is caught by the same handler as a write interruption even though write_project_files was never entered, so nothing on disk could have changed; the user still receives 'Current result is uncertain; inspect the target and its directory' plus the CLI warning about a possibly changed definition. Second, when the interrupt lands inside the write and the opt-in rollback completes, the writer raises ProjectWriteInterrupted with recovery_paths equal to the union of unverified link targets and rollback failures; an empty tuple is the code's own accounting that every path was cleared or restored, yet the same uncertainty text is returned. The delivered test proves this determinate state by asserting the restored tree and the uncertainty message in the same case. Third, when recovery paths survive, the uncertainty text is accurate and the recovery paths are listed truthfully. The scope sentence 'report the current result or uncertainty and surviving recovery paths truthfully' requires whichever of the two is reported to be truthful; OBJ-003 requires accuracy. Since the outcome object carries recovery_paths and interrupted flags, the information needed for a precise report is already present but is not used to select the message. Severity is Low because the error direction is conservative (understating certainty rather than overstating safety), the stop-later-items and recovery-path behaviors meet their criteria, and the practical trigger is a signal landing in a narrow pre-write or post-cleanup window. What I verified: code paths and message selection in project_agents_update.py, writer.py, and project_agents.py; the clean-rollback assertions in tests/test_cli_project_agents_update.py; unchanged default behavior of write_project_files for all other callers. What I did not run: no repository tests or suites were executed by me; conclusions rest on static reading of the frozen tree plus the architect's recorded suite evidence.
- Potential solution: Select the message from the recorded state: report 'interrupted before any write; nothing was changed, rerun --check to confirm' when the interrupt is caught before the write phase begins (for example by narrowing the except window or setting a write-started flag before write_project_files), report 'interrupted; the bounded rollback restored the previous content' when ProjectWriteInterrupted.recovery_paths is empty, and keep the current uncertainty wording only when recovery paths survive or the pending-link state could not be verified. Extend the focused interruption test with a pre-write interrupt case and assert state-appropriate wording for the clean-rollback variant. If the operator prefers uniform conservative wording for all interrupt outcomes, record that as an explicit accepted disposition so the accuracy requirement is consciously waived rather than left implicit.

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
