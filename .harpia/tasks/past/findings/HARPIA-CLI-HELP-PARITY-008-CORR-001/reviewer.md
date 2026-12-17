---
participant_id: reviewer
task_id: HARPIA-CLI-HELP-PARITY-008-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 4e94e3d12f9310c23829403b59ca80b161916b70859fdf2d9f089836f4566488
findings:
- id: REVIEW-CLI-008-CORR-001
  level: High
  position: 0
  summary: 'Corrected uninstall help still misstates preserved data: global reviewer model settings and decider provider/model settings are removed by apply although the help claims models are preserved.'
  cause: The corrected help lists 'models' among preserved data without qualification, but Harpia's global reviewer model preferences (harness.model_preferences) and decider provider/model settings are stored in global config.yml inside the managed root that confirmed apply recursively removes; only project-level model declarations and externally hosted model artifacts survive.
  impact: A user reading the corrected help can again authorize destructive uninstall believing their `harpia models set --global` selections and provider/model settings survive, then lose exactly those settings — the harm named in accepted finding CLI-008-001 (High), persisting in narrowed wording.
  potential_solution: Qualify or replace 'models' in the preserved list, e.g. 'Projects, credentials, externally hosted models, and unrelated harness settings are preserved; Harpia's global reviewer model settings in config.yml are removed', and update test_uninstall_help_describes_removed_config_and_preserved_data to assert the qualified wording including the removal of global model settings. Do not change apply behavior.
  references:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:39
  - src/harpia/config/global_config.py:119
  - src/harpia/config/paths.py:23
  - src/harpia/engine/use_cases/model_configuration.py:129
  - src/harpia/install/uninstaller.py:346
  - tests/test_cli.py:76
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEW-CLI-008-CORR-002
  level: Low
  position: 1
  summary: 'Uninstall preview prints ''Would remove: <registration file>'' although apply only deletes the reserved entry and keeps the file and its other entries.'
  cause: 'The dry-run presenter prints each registration_removable target as ''Would remove: <file>'', while the plan''s own description is ''Reserved Harpia entry can be removed'' and every harness adapter''s remove() rewrites the file deleting only the reserved ''harpia'' entry (opencode.py deletes servers[name] then _write_config; no adapter unlinks the file).'
  impact: 'The preview overstates deletion for the removable-registration line: an operator is told the whole OpenCode (or Codex/Claude Code) configuration file would be removed although the file and its non-Harpia entries survive apply; the corrective''s new test cements this wording as expected output.'
  potential_solution: 'Reword the dry-run registration line to name the removable unit, e.g. ''Would remove registration: harpia (entry in <file>)'' or append the plan description ''(Reserved Harpia entry can be removed)'', and update the tests/test_cli.py assertion accordingly; or explicitly record the label as a pre-existing limitation pending the operator''s disposition of QA-001 and keep the assertion as a disclosed known wording.'
  references:
  - src/harpia/install/uninstaller.py:390
  - src/harpia/install/uninstaller.py:299
  - src/harpia/adapters/harness/opencode.py:754
  - tests/test_cli.py:147
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-HELP-PARITY-008-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 4e94e3d12f9310c23829403b59ca80b161916b70859fdf2d9f089836f4566488

## Finding High — REVIEW-CLI-008-CORR-001

- Level: High
- Position: 0
- Summary: Corrected uninstall help still misstates preserved data: global reviewer model settings and decider provider/model settings are removed by apply although the help claims models are preserved.
- Cause: The corrected help lists 'models' among preserved data without qualification, but Harpia's global reviewer model preferences (harness.model_preferences) and decider provider/model settings are stored in global config.yml inside the managed root that confirmed apply recursively removes; only project-level model declarations and externally hosted model artifacts survive.
- Impact: A user reading the corrected help can again authorize destructive uninstall believing their `harpia models set --global` selections and provider/model settings survive, then lose exactly those settings — the harm named in accepted finding CLI-008-001 (High), persisting in narrowed wording.
- Evidence: install_lifecycle.py:39-40 states 'Projects, credentials, models and unrelated harness settings are preserved.' global_config_path() returns user_config_path('harpia')/config.yml (global_config.py:119-122), which equals managed_installation_path()/config.yml (paths.py:23-33); change_models with scope 'global' saves harness.model_preferences to that file (model_configuration.py:129-133); apply removes the entire root via shutil.rmtree (uninstaller.py:340-356). Supplemental sandbox demo (isolated HOME/XDG under /tmp/opencode/HARPIA-CLI-HELP-PARITY-008-CORR-001/) applied uninstall against a synthetic root whose config.yml carried model_preferences and showed the file deleted (apply_uninstall reported applied=True and config.yml did not survive).
- References:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:39
  - src/harpia/config/global_config.py:119
  - src/harpia/config/paths.py:23
  - src/harpia/engine/use_cases/model_configuration.py:129
  - src/harpia/install/uninstaller.py:346
  - tests/test_cli.py:76
- Violated criterion: Acceptance criterion 1: uninstall help must accurately state config.yml removal while accurately identifying what is preserved; apply behavior unchanged.
- Detail: The primary correction is present: the help now says the managed root, including Harpia's global config.yml, is removed. However the immediately following preserved list remains inaccurate for the category named 'models'. In this CLI's vocabulary 'models' is the reviewer-model configuration managed by `harpia models show/set/clear` (models.py:17-29), whose --global scope writes exactly the removed config.yml, and whose --local scope writes project .harpia/project.yml (preserved). The only reading under which 'models are preserved' holds is downloaded model artifacts hosted in the external Ollaya server (contracts.py), which never live in Harpia-managed paths; the help does not distinguish the two. The adjacent sentences therefore contradict each other for global model settings, and the blanket preserved claim is false for them. The new focused test tests/test_cli.py:76-92 asserts only that the phrases 'including Harpia's global config.yml', 'removed', and 'Projects, credentials, models and unrelated harness settings' appear in the help output; it cannot detect the preserved-list inaccuracy and instead cements it as expected behavior. A secondary completeness note, not raised as a separate finding because the criterion text does not require it: the help frames removal around the managed root and never states that recognized external launchers and the reserved harness registration entry are also removed (the preview now discloses those). Supplemental RED honesty checks on disposable sandbox copies (see limitations) confirmed the help test fails when the removal sentence is reverted, so the test does protect the correction it does cover.
- Potential solution: Qualify or replace 'models' in the preserved list, e.g. 'Projects, credentials, externally hosted models, and unrelated harness settings are preserved; Harpia's global reviewer model settings in config.yml are removed', and update test_uninstall_help_describes_removed_config_and_preserved_data to assert the qualified wording including the removal of global model settings. Do not change apply behavior.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 271.5254480135627
- Token usage: input: 2268; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.86; probabilities: aligned=0.92, inconsistent=0.06, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.01, outside=0.03, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.87; margin=0.81; probabilities: evidence_missing=0.05, reachable=0.87, unclear=0.02, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Low — REVIEW-CLI-008-CORR-002

- Level: Low
- Position: 1
- Summary: Uninstall preview prints 'Would remove: <registration file>' although apply only deletes the reserved entry and keeps the file and its other entries.
- Cause: The dry-run presenter prints each registration_removable target as 'Would remove: <file>', while the plan's own description is 'Reserved Harpia entry can be removed' and every harness adapter's remove() rewrites the file deleting only the reserved 'harpia' entry (opencode.py deletes servers[name] then _write_config; no adapter unlinks the file).
- Impact: The preview overstates deletion for the removable-registration line: an operator is told the whole OpenCode (or Codex/Claude Code) configuration file would be removed although the file and its non-Harpia entries survive apply; the corrective's new test cements this wording as expected output.
- Evidence: uninstaller.py:390-394 prints f"{'Would remove' if dry_run else 'Reserved registration'}: {registration_item.target}" where target is the adapter's whole config file; OpenCodeAdapter.remove deletes only servers[ownership.name] and rewrites the document (opencode.py:754-765), and apply_uninstall touches registrations exclusively through adapter.remove (uninstaller.py:299-319), unlinking only removable non-root paths (uninstaller.py:324-338). tests/test_cli.py:147 asserts f"Would remove: {registration}" for a fixture file that also contains a preserved 'other' server entry, i.e. a file whose content apply preserves except the reserved entry.
- References:
  - src/harpia/install/uninstaller.py:390
  - src/harpia/install/uninstaller.py:299
  - src/harpia/adapters/harness/opencode.py:754
  - tests/test_cli.py:147
- Violated criterion: Acceptance criterion 3: the tests must verify output reflects the plan; with criterion 2's preview accuracy intent (present only what is actually removable).
- Detail: The label predates this corrective task — the corrective's uninstaller.py diff adds only the removable-external-launcher loop and leaves the registration print unchanged — so this is not a regression introduced by the correction. It is reported because the corrective's task-criterion 3 requires verifying that 'output reflects the plan', and the newly added in-scope assertion tests/test_cli.py:147 certifies 'Would remove: <file>' as expected preview output for a file that apply demonstrably does not remove: the plan entry itself describes removable 'Reserved Harpia entry', not the file. For the removable-launcher and managed-root lines the preview is accurate (targets are unlinked / rmtree'd). The mismatch is the mirror image of CLI-008-002's class (preview must disclose the true deletion surface) and sits in the plan-presentation code the operator explicitly authorized editing. It can alternatively be recorded as a pre-existing presenter limitation and folded into the pending disposition of QA-001 rather than corrected here.
- Potential solution: Reword the dry-run registration line to name the removable unit, e.g. 'Would remove registration: harpia (entry in <file>)' or append the plan description '(Reserved Harpia entry can be removed)', and update the tests/test_cli.py assertion accordingly; or explicitly record the label as a pre-existing limitation pending the operator's disposition of QA-001 and keep the assertion as a disclosed known wording.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 276.74795102211647
- Token usage: input: 2007; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, inconsistent=0.05, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.43; margin=0.06; probabilities: conflict=0.18, outside=0.37, unclear=0.02, within=0.43
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.7; probabilities: evidence_missing=0.1, reachable=0.8, unclear=0.05, unreachable=0.05
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.51; margin=0.05; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.46, scope_expansion=0.51, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.56; margin=0.16; probabilities: aligned=0.56, mismatch=0.4, missing=0.03, unclear=0.01
