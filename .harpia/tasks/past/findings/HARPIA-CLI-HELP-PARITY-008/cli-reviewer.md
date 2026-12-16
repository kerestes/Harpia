---
participant_id: cli-reviewer
task_id: HARPIA-CLI-HELP-PARITY-008
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 6f390a2cd2e84c0a4e9dfab470da798b34d9284d344889666ba3e3f6e66b237e
findings:
- id: CLI-008-001
  level: High
  position: 0
  summary: Uninstall help falsely promises preservation of the Harpia global configuration.
  cause: The new help says global config is preserved even though the default global config lives inside the disposable managed root deleted by the uninstaller.
  impact: A user relying on the help can authorize uninstall believing configuration will survive, then lose the configuration including provider and model settings.
  potential_solution: State explicitly that the disposable managed root, including Harpia's global config.yml, is removed; distinguish any other preserved harness configuration and add an isolated behavioral help assertion.
  references:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:37
  - src/harpia/config/global_config.py:119
  - src/harpia/config/paths.py:23
  - src/harpia/install/uninstaller.py:340
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: CLI-008-002
  level: Medium
  position: 1
  summary: The new uninstall preview omits removable external launchers from its displayed plan.
  cause: The adapter forwards dry-run to the existing planner, whose presenter prints the root and registrations but does not print the removable external launcher entries that apply later deletes.
  impact: Operators cannot discover all paths slated for deletion before running the destructive command, although the new option is described as a preview of removal.
  potential_solution: Within the permitted boundary, clearly disclose that the existing preview does not enumerate removable launchers, or seek authorization for a complete preview presenter and an isolated recognized-launcher regression check.
  references:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:28
  - src/harpia/install/uninstaller.py:134
  - src/harpia/install/uninstaller.py:321
  - src/harpia/install/uninstaller.py:367
  - tests/test_cli.py:107
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: CLI-008-003
  level: Low
  position: 2
  summary: Uninstall mode errors are emitted on stdout rather than stderr.
  cause: The new mutual-exclusion validation calls typer.echo without err=True before exiting with code 2.
  impact: Scripts redirecting stdout receive a usage diagnostic as command output while stderr remains empty, making incorrect invocation harder to distinguish from preview data.
  potential_solution: Send the mode-selection diagnostic to stderr and assert stdout/stderr separately for both invalid combinations.
  references:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:42
  - tests/test_cli.py:54
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-HELP-PARITY-008
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 6f390a2cd2e84c0a4e9dfab470da798b34d9284d344889666ba3e3f6e66b237e

## Finding High — CLI-008-001

- Level: High
- Position: 0
- Summary: Uninstall help falsely promises preservation of the Harpia global configuration.
- Cause: The new help says global config is preserved even though the default global config lives inside the disposable managed root deleted by the uninstaller.
- Impact: A user relying on the help can authorize uninstall believing configuration will survive, then lose the configuration including provider and model settings.
- Evidence: install_lifecycle.uninstall says 'Apply asks for confirmation and preserves global config'; global_config_path returns user_config_path('harpia') / 'config.yml', while managed_installation_path returns the same user_config_path('harpia') and apply_uninstall removes that entire directory with shutil.rmtree.
- References:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:37
  - src/harpia/config/global_config.py:119
  - src/harpia/config/paths.py:23
  - src/harpia/install/uninstaller.py:340
- Violated criterion: Acceptance criterion 1: command help accurately documents effects; criterion 3: apply remains unchanged.
- Detail: The documented preservation is not qualified to exclude Harpia's own global configuration. On the normal Linux platformdirs layout, the file is <user config>/harpia/config.yml and is a child of the exact root that confirmed apply recursively removes. This is a new misleading user-facing statement, independent of whether the underlying preexisting uninstall behavior is in scope. Correct the help without changing the existing apply semantics.
- Potential solution: State explicitly that the disposable managed root, including Harpia's global config.yml, is removed; distinguish any other preserved harness configuration and add an isolated behavioral help assertion.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 276.37825498823076
- Token usage: input: 1482; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.67; probabilities: evidence_missing=0.03, reachable=0.81, unclear=0.02, unreachable=0.14
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Medium — CLI-008-002

- Level: Medium
- Position: 1
- Summary: The new uninstall preview omits removable external launchers from its displayed plan.
- Cause: The adapter forwards dry-run to the existing planner, whose presenter prints the root and registrations but does not print the removable external launcher entries that apply later deletes.
- Impact: Operators cannot discover all paths slated for deletion before running the destructive command, although the new option is described as a preview of removal.
- Evidence: _external_plan adds recognized harpia and harpia-mcp launchers to plan.removable; _print_plan prints only managed_root, plan.preserved and registration_removable; apply_uninstall loops through plan.removable and unlinks each non-root target.
- References:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:28
  - src/harpia/install/uninstaller.py:134
  - src/harpia/install/uninstaller.py:321
  - src/harpia/install/uninstaller.py:367
  - tests/test_cli.py:107
- Violated criterion: Acceptance criteria 1 and 3: accurately document effects and provide an uninstall preview.
- Detail: A recognized user-local launcher may be outside the managed root and will be removed during apply, yet the newly exposed preview lists neither its path nor even the fact that recognized external launchers can be removed. The new subprocess test seeds an unrelated launcher and checks it is preserved; it does not exercise a recognized removable launcher or compare preview output to apply targets. The underlying presenter predates this task and uninstaller-internal changes are explicitly excluded, so any correction must respect scope or be separately authorized.
- Potential solution: Within the permitted boundary, clearly disclose that the existing preview does not enumerate removable launchers, or seek authorization for a complete preview presenter and an isolated recognized-launcher regression check.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 227.10127400932834
- Token usage: input: 1531; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.51; margin=0.25; probabilities: conflict=0.17, outside=0.26, unclear=0.06, within=0.51
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.7; probabilities: evidence_missing=0.09, reachable=0.79, unclear=0.04, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.71; margin=0.48; probabilities: defensive_only=0.23, overengineering=0.0, proportionate=0.71, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

## Finding Low — CLI-008-003

- Level: Low
- Position: 2
- Summary: Uninstall mode errors are emitted on stdout rather than stderr.
- Cause: The new mutual-exclusion validation calls typer.echo without err=True before exiting with code 2.
- Impact: Scripts redirecting stdout receive a usage diagnostic as command output while stderr remains empty, making incorrect invocation harder to distinguish from preview data.
- Evidence: When apply == dry_run, uninstall calls typer.echo('Choose exactly one of --dry-run or --apply.') with default output stream and raises typer.Exit(code=2); this covers both flags together and neither flag.
- References:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:42
  - tests/test_cli.py:54
- Violated criterion: CLI gate output-stream contract: diagnostics belong on stderr; acceptance criterion 3 requires rejection of combined flags and no mode.
- Detail: Both rejected argument combinations emit their corrective message via Typer's default stdout. The new tests assert exit status only and do not check stream routing. This is particularly relevant to the newly supported conflicting-flags path; preserve the required exit status while placing diagnostics on stderr.
- Potential solution: Send the mode-selection diagnostic to stderr and assert stdout/stderr separately for both invalid combinations.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 254.40251899999566
- Token usage: input: 1354; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.02, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.77; margin=0.59; probabilities: evidence_missing=0.18, reachable=0.77, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.82; margin=0.69; probabilities: aligned=0.82, mismatch=0.13, missing=0.04, unclear=0.01
