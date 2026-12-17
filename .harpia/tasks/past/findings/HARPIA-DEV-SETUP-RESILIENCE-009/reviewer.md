---
participant_id: reviewer
task_id: HARPIA-DEV-SETUP-RESILIENCE-009
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 809a6a4920228139c26b173ae2c208e49a657f5ad1c8556e057828181a42b60d
findings:
- id: HARPIA-DEV-SETUP-RESILIENCE-009-REV-001
  level: Medium
  position: 0
  summary: Failed repair rollback deletes the byte-exact backup when the metadata replacement precondition fails, destroying the only remaining copy of the original identity-bearing metadata.
  cause: ProjectWriteTransaction.rollback() retains a retain_on_rollback_failure file only when a rollback step has already failed (writer.py:110-113). A replacement-precondition mismatch raises OSError at writer.py:298-321 before the target is recorded in _replaced_files, so rollback has nothing to restore and no failures recorded, and therefore unlinks the freshly created backup first written by dev_setup (dev_setup.py:724-729).
  impact: 'When .harpia/project.yml changes or is deleted on disk between classification and write (concurrent editor or external writer), a failed --repair leaves no backup anywhere: the pre-run bytes carrying the valid identity are unrecoverable, and the failure message only says generated project files were rolled back without disclosing the loss.'
  potential_solution: Retain any retain_on_rollback_failure file whenever the transaction did not restore the replaced target (i.e., when its expected_bytes replacement was never recorded into _replaced_files, or its restore failed), and report the retained backup path in the failure/recovery output; update test_repair_rejects_changed_metadata_snapshot_and_rolls_back_backup to assert retention instead of removal. If removal on clean rollback is kept by design, the operator should record that decision and the failure output must at least disclose that the original bytes are unrecoverable.
  references:
  - src/harpia/scaffolding/writer.py:110
  - src/harpia/scaffolding/writer.py:298
  - src/harpia/engine/use_cases/dev_setup.py:724
  - tests/test_dev_setup.py:590
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
- id: HARPIA-DEV-SETUP-RESILIENCE-009-REV-002
  level: Low
  position: 1
  summary: Duplicate-key YAML metadata that the strict runtime loader accepts is classified invalid, regressing plain dev setup on such files and contradicting doctor's project state.
  cause: classify_checkout_metadata pre-parses raw bytes with a duplicate-key-rejecting YAML loader (dev_setup.py:211-213) before _validate_project_config runs; a mapping key collision raises ValueError and is reported as classification 'invalid' (dev_setup.py:277-291), while the strict runtime loader uses yaml.safe_load (project_config.py:410) where the last duplicate key wins silently and the file validates.
  impact: Plain 'harpia dev setup' (no flags) now refuses metadata that load_project_config accepts and that set up normally before this change; --repair is refused as well ('cannot repair safely'), and doctor can simultaneously report project state 'valid' (strict loader) and developer_setup classification 'invalid' on the same file. The remedy text asks the user to restore metadata the runtime loader already deems valid.
  potential_solution: 'Make one owner decide the duplicate-key policy: either teach the strict loader (_validate_project_config / ProjectConfig) to reject duplicate keys so runtime and setup agree the file is invalid, or validate with the strict loader first and treat files it accepts as valid/repairable, downgrading duplicate-key detection to a reported diagnostic.'
  references:
  - src/harpia/engine/use_cases/dev_setup.py:211
  - src/harpia/engine/use_cases/dev_setup.py:494
  - src/harpia/config/project_config.py:408
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-DEV-SETUP-RESILIENCE-009-REV-003
  level: Informational
  position: 2
  summary: Identity extraction refuses hand-authored unquoted YAML timestamp created_at values whose text matches the documented format; recorded as a limitation of repair resilience, not a criterion violation.
  cause: YAML implicit typing resolves a plain scalar such as 2026-01-01T12:00:00Z to a datetime object; ProjectIdentity.created_at is a strict string field (project_config.py:132, validator at 163-174), so ProjectIdentity.model_validate(identity_data) at dev_setup.py:223 fails and the metadata classifies as 'invalid' instead of 'repairable'.
  impact: Repair of stale metadata whose identity block was hand-authored with unquoted timestamps fails closed with a generic remedy even though the identity text is well-formed; machine-written files are unaffected because yaml.safe_dump quotes the value (verified). The strict runtime loader rejects the same bytes, so setup and runtime remain consistent; the user impact is limited to manually authored identity blocks.
  potential_solution: If wider repair resilience is wanted, normalize datetime-typed scalars in the identity subtree back to canonical 'YYYY-MM-DDTHH:MM:SSZ' text before validation, or document the quoting requirement in the remedy text; both options touch the declared identity-validation contract and need operator sign-off.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:223
  - src/harpia/config/project_config.py:163
  - src/harpia/config/project_config.py:408
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-DEV-SETUP-RESILIENCE-009-REV-004
  level: Informational
  position: 3
  summary: Check preview populates backup_path even when its own diagnostic states repair would be refused because a backup already exists.
  cause: The DevSetupPreview backup_path argument is populated whenever classification is repairable and --repair is set (dev_setup.py:659-663), without conditioning on the earlier existing-backup branch that sets diagnostic 'Backup already exists; repair would be refused.' (dev_setup.py:647-648).
  impact: A --check consumer (JSON or text) receives a backup_path implying the backup would be created at that path while the same payload states repair would be refused; identity_decision also remains 'preserved' although the apply run would fail before writes at dev_setup.py:722-723.
  potential_solution: Null out backup_path (or switch identity_decision to 'refused') when the existing-backup or repair-required diagnostic is produced, or add an explicit would_refuse field to the preview payload and document its precedence.
  references:
  - src/harpia/engine/use_cases/dev_setup.py:644
  - src/harpia/engine/use_cases/dev_setup.py:659
  - src/harpia/engine/use_cases/dev_setup.py:722
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-DEV-SETUP-RESILIENCE-009
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 809a6a4920228139c26b173ae2c208e49a657f5ad1c8556e057828181a42b60d

## Finding Medium — HARPIA-DEV-SETUP-RESILIENCE-009-REV-001

- Level: Medium
- Position: 0
- Summary: Failed repair rollback deletes the byte-exact backup when the metadata replacement precondition fails, destroying the only remaining copy of the original identity-bearing metadata.
- Cause: ProjectWriteTransaction.rollback() retains a retain_on_rollback_failure file only when a rollback step has already failed (writer.py:110-113). A replacement-precondition mismatch raises OSError at writer.py:298-321 before the target is recorded in _replaced_files, so rollback has nothing to restore and no failures recorded, and therefore unlinks the freshly created backup first written by dev_setup (dev_setup.py:724-729).
- Impact: When .harpia/project.yml changes or is deleted on disk between classification and write (concurrent editor or external writer), a failed --repair leaves no backup anywhere: the pre-run bytes carrying the valid identity are unrecoverable, and the failure message only says generated project files were rolled back without disclosing the loss.
- Evidence: Supplemental reproduction in the isolated workspace (/tmp/opencode/HARPIA-DEV-SETUP-RESILIENCE-009/supp/check2.py case E): a ProjectWritePlan with a ProjectBinaryFile backup plus a ProjectFile replacement carrying expected_bytes, with the target changed after plan validation, raised ProjectWriteError 'Replacement target changed'; afterwards project.yml.bak did not exist and the external bytes were the only copy on disk. The committed test tests/test_dev_setup.py:590 (test_repair_rejects_changed_metadata_snapshot_and_rolls_back_backup) asserts the backup is gone after this failure, enshrining the behavior. The complementary path is covered: writer.py retains the backup when the metadata restore fails (tests/test_dev_setup.py:531).
- References:
  - src/harpia/scaffolding/writer.py:110
  - src/harpia/scaffolding/writer.py:298
  - src/harpia/engine/use_cases/dev_setup.py:724
  - tests/test_dev_setup.py:590
- Violated criterion: Preserve exact original bytes in a non-overwriting backup; validate write ordering, rollback and recovery reporting, symlinks, non-regular files, unsafe paths, and changed snapshots. Protect metadata that cannot be parsed; no backup or writes on graph conflicts. (Also the objective clause: do not silently discard identity.)
- Detail: The task mandates a byte-exact non-overwriting backup of the original metadata and safe handling of collision and failure, and the objective forbids silently discarding identity. In the changed-snapshot path the tool itself deletes the backup it just created while the original bytes exist nowhere else on disk. Concretely: classify_checkout_metadata captures raw bytes R; the backup write creates project.yml.bak with R; the config replacement then reads the target and finds bytes != R (or finds the target gone/non-regular) and raises before transaction._replaced_files records anything; rollback sees zero replaces and zero failures, so the retention guard at writer.py:110-113 evaluates false and _remove_created_file deletes the backup (writer.py:115). The CLI message 'Generated project files were rolled back.' neither reports that the backup was removed nor that the pre-run metadata is unrecoverable. The same hole exists for a target deleted after validation (writer.py:298-299). The design is deliberate (the test at tests/test_dev_setup.py:590 asserts removal), but it conflicts with the stated acceptance criterion: the run fails, and in failing it silently discards exactly the bytes the backup exists to protect. Normal failure paths are sound (native write failure with successful restore removes the backup after restoring the original; failed restore retains it and reports recovery paths), so the exposure is limited to the concurrent-modification/deletion race window between snapshot and write.
- Potential solution: Retain any retain_on_rollback_failure file whenever the transaction did not restore the replaced target (i.e., when its expected_bytes replacement was never recorded into _replaced_files, or its restore failed), and report the retained backup path in the failure/recovery output; update test_repair_rejects_changed_metadata_snapshot_and_rolls_back_backup to assert retention instead of removal. If removal on clean rollback is kept by design, the operator should record that decision and the failure output must at least disclose that the original bytes are unrecoverable.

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

## Finding Low — HARPIA-DEV-SETUP-RESILIENCE-009-REV-002

- Level: Low
- Position: 1
- Summary: Duplicate-key YAML metadata that the strict runtime loader accepts is classified invalid, regressing plain dev setup on such files and contradicting doctor's project state.
- Cause: classify_checkout_metadata pre-parses raw bytes with a duplicate-key-rejecting YAML loader (dev_setup.py:211-213) before _validate_project_config runs; a mapping key collision raises ValueError and is reported as classification 'invalid' (dev_setup.py:277-291), while the strict runtime loader uses yaml.safe_load (project_config.py:410) where the last duplicate key wins silently and the file validates.
- Impact: Plain 'harpia dev setup' (no flags) now refuses metadata that load_project_config accepts and that set up normally before this change; --repair is refused as well ('cannot repair safely'), and doctor can simultaneously report project state 'valid' (strict loader) and developer_setup classification 'invalid' on the same file. The remedy text asks the user to restore metadata the runtime loader already deems valid.
- Evidence: Supplemental reproduction in the isolated workspace (/tmp/opencode/HARPIA-DEV-SETUP-RESILIENCE-009/supp/check5.py): a fully valid schema-version-2 document plus a duplicated 'libraries: {}' key yields classify=invalid with diagnostic 'Duplicate metadata key' while load_project_config accepts the same bytes and returns the instance. Pre-change behavior is visible in the diff: the removed _existing_identity called load_project_config and proceeded (old code in the diff for src/harpia/engine/use_cases/dev_setup.py).
- References:
  - src/harpia/engine/use_cases/dev_setup.py:211
  - src/harpia/engine/use_cases/dev_setup.py:494
  - src/harpia/config/project_config.py:408
- Violated criterion: Report fields that would be discarded where reliably known; do not claim a complete list for unreadable structure. Preserve existing behavior for fully valid metadata and normal setup; apply current dev policy and harness. (The 'Preserve existing behavior for fully valid metadata and normal setup' clause is regressed for the duplicate-key input class.)
- Detail: The stricter unique-key parse is safety-positive in one respect the task cares about: a duplicated 'identity' key would otherwise resolve last-wins and could silently discard one identity during a rewrite, so failing closed is defensible. The confirmed defect is the inconsistency and regression: bytes the strict runtime loader (the declared contract owner) accepts are refused by dev setup in every mode, changing previously working normal-setup behavior for hand-edited or externally generated metadata, and producing contradictory doctor signals (project 'valid' vs developer_setup 'invalid'). The trigger class is narrow (duplicate YAML mapping keys), the direction is fail-closed with a named cause in the diagnostic, and recovery is a manual edit, so the severity is Low rather than Medium.
- Potential solution: Make one owner decide the duplicate-key policy: either teach the strict loader (_validate_project_config / ProjectConfig) to reject duplicate keys so runtime and setup agree the file is invalid, or validate with the strict loader first and treat files it accepts as valid/repairable, downgrading duplicate-key detection to a reported diagnostic.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 250.19366800552234
- Token usage: input: 2040; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.86; margin=0.75; probabilities: aligned=0.86, inconsistent=0.11, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.9; margin=0.84; probabilities: conflict=0.06, outside=0.04, unclear=0.0, within=0.9
  - reachability: choice=reachable; dominant_probability=0.73; margin=0.54; probabilities: evidence_missing=0.19, reachable=0.73, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.8; margin=0.65; probabilities: defensive_only=0.03, overengineering=0.01, proportionate=0.8, scope_expansion=0.15, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.85; margin=0.74; probabilities: aligned=0.85, mismatch=0.11, missing=0.03, unclear=0.01

## Finding Informational — HARPIA-DEV-SETUP-RESILIENCE-009-REV-003

- Level: Informational
- Position: 2
- Summary: Identity extraction refuses hand-authored unquoted YAML timestamp created_at values whose text matches the documented format; recorded as a limitation of repair resilience, not a criterion violation.
- Cause: YAML implicit typing resolves a plain scalar such as 2026-01-01T12:00:00Z to a datetime object; ProjectIdentity.created_at is a strict string field (project_config.py:132, validator at 163-174), so ProjectIdentity.model_validate(identity_data) at dev_setup.py:223 fails and the metadata classifies as 'invalid' instead of 'repairable'.
- Impact: Repair of stale metadata whose identity block was hand-authored with unquoted timestamps fails closed with a generic remedy even though the identity text is well-formed; machine-written files are unaffected because yaml.safe_dump quotes the value (verified). The strict runtime loader rejects the same bytes, so setup and runtime remain consistent; the user impact is limited to manually authored identity blocks.
- Evidence: Supplemental reproduction (/tmp/opencode/HARPIA-DEV-SETUP-RESILIENCE-009/supp/check4.py case b_v1_unquoted): classify=invalid with '1 validation error for ProjectIdentity'; check1.py shows PyYAML resolves the unquoted scalar to datetime(2026,1,1,12,0,tzinfo=utc) while safe_dump emits the single-quoted string form, and _validate_project_config rejects the same file (ProjectConfigError).
- References:
  - src/harpia/engine/use_cases/dev_setup.py:223
  - src/harpia/config/project_config.py:163
  - src/harpia/config/project_config.py:408
- Violated criterion: Existing identity survives field-for-field, with older/equal source versions accepted only under explicit repair and newer/unorderable versions refused; runtime loader remains strict. (Criterion examined; this entry records a limitation of identity extraction under that criterion, not an established violation.)
- Detail: The declared contract says repair proceeds only when the identity independently validates, and refuses with a remedy otherwise. Under YAML implicit typing the created_at value never reaches the format validator as text, so the identity does not validate and fail-closed refusal is contract-compliant; the same typing also means such a value could not round-trip through the serialized identity re-emission, so refusing is the safe outcome. The limitation worth recording is that a textually correct 'YYYY-MM-DDTHH:MM:SSZ' scalar written unquoted (natural when hand-editing) yields classification 'invalid' and the diagnostic 'Restore valid metadata with its original identity', which a user can only satisfy by quoting or otherwise reformatting the value. All Harpia-written files quote the scalar, so real stale machine-written metadata is unaffected.
- Potential solution: If wider repair resilience is wanted, normalize datetime-typed scalars in the identity subtree back to canonical 'YYYY-MM-DDTHH:MM:SSZ' text before validation, or document the quoting requirement in the remedy text; both options touch the declared identity-validation contract and need operator sign-off.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 252.68654400133528
- Token usage: input: 2053; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.78; margin=0.61; probabilities: evidence_missing=0.17, reachable=0.78, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.64; margin=0.35; probabilities: defensive_only=0.04, overengineering=0.02, proportionate=0.29, scope_expansion=0.64, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.8; margin=0.63; probabilities: aligned=0.8, mismatch=0.17, missing=0.02, unclear=0.01

## Finding Informational — HARPIA-DEV-SETUP-RESILIENCE-009-REV-004

- Level: Informational
- Position: 3
- Summary: Check preview populates backup_path even when its own diagnostic states repair would be refused because a backup already exists.
- Cause: The DevSetupPreview backup_path argument is populated whenever classification is repairable and --repair is set (dev_setup.py:659-663), without conditioning on the earlier existing-backup branch that sets diagnostic 'Backup already exists; repair would be refused.' (dev_setup.py:647-648).
- Impact: A --check consumer (JSON or text) receives a backup_path implying the backup would be created at that path while the same payload states repair would be refused; identity_decision also remains 'preserved' although the apply run would fail before writes at dev_setup.py:722-723.
- Evidence: Code path inspection: dev_setup.py:644-663 sets the refusal diagnostic and still fills backup_path; the apply path confirms the refusal with raise 'Backup already exists' at dev_setup.py:722-723. Text and JSON derive from the same payload (CLI presenter asdict/json.dumps), so both surfaces carry the same mixed signal.
- References:
  - src/harpia/engine/use_cases/dev_setup.py:644
  - src/harpia/engine/use_cases/dev_setup.py:659
  - src/harpia/engine/use_cases/dev_setup.py:722
- Violated criterion: --check covers all mode combinations with unchanged checkout/index snapshots; text/JSON agree. (Internal consistency of the preview payload; text/JSON parity itself holds and no write-safety criterion is violated.)
- Detail: This is a reporting inconsistency in the new preview surface only: nothing is written, the diagnostic correctly states the refusal, and text/JSON agree with each other because they render one payload. But the backup_path field semantics ('the backup that would be written') are contradicted by the accompanying diagnostic in the existing-backup case, which is precisely the backup-collision scenario the acceptance list asks to validate, so a machine consumer keying on backup_path could plan against a backup that will never be created.
- Potential solution: Null out backup_path (or switch identity_decision to 'refused') when the existing-backup or repair-required diagnostic is produced, or add an explicit would_refuse field to the preview payload and document its precedence.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 258.28879000619054
- Token usage: input: 1811; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, inconsistent=0.03, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.58; probabilities: evidence_missing=0.18, reachable=0.76, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.88; margin=0.77; probabilities: aligned=0.88, mismatch=0.11, missing=0.01, unclear=0.0
