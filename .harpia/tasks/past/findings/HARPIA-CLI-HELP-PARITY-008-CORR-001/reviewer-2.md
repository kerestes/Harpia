---
participant_id: reviewer-2
task_id: HARPIA-CLI-HELP-PARITY-008-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: e11ef7e6b49df39345606224494379d76f990354e6777061bddd55d10fa1c56b
findings:
- id: CLI-CORR-001
  level: Low
  position: 0
  summary: Uninstall help overstates that every --apply invocation asks for confirmation
  cause: The command docstring says "Apply asks for confirmation" without the present-root/safe-plan condition, while the uninstaller returns before _confirm when the root is absent or unsafe.
  impact: Users invoking --apply against an absent or rejected installation receive no confirmation prompt, contrary to the documented CLI interaction; scripts and operators may rely on a prompt that is intentionally skipped on these paths.
  potential_solution: 'Qualify the help text, for example: "Apply asks for confirmation when a safe managed root is present; absent or unsafe roots are reported without removal." Add isolated CLI assertions for absent-root and unsafe-root --apply help/interaction behavior if the acceptance perimeter permits.'
  references:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:33
  - src/harpia/adapters/cli/commands/install_lifecycle.py:41
  - src/harpia/install/uninstaller.py:429
  - src/harpia/install/uninstaller.py:431
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-HELP-PARITY-008-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: e11ef7e6b49df39345606224494379d76f990354e6777061bddd55d10fa1c56b

## Finding Low — CLI-CORR-001

- Level: Low
- Position: 0
- Summary: Uninstall help overstates that every --apply invocation asks for confirmation
- Cause: The command docstring says "Apply asks for confirmation" without the present-root/safe-plan condition, while the uninstaller returns before _confirm when the root is absent or unsafe.
- Impact: Users invoking --apply against an absent or rejected installation receive no confirmation prompt, contrary to the documented CLI interaction; scripts and operators may rely on a prompt that is intentionally skipped on these paths.
- Evidence: install_lifecycle.uninstall documents "Apply asks for confirmation" at line 41. uninstaller.main prints the plan and returns at line 429 when plan.root_safe is false, dry_run is true, or root_present is false; _confirm is only reached at lines 431-432 for a present safe root.
- References:
  - src/harpia/adapters/cli/commands/install_lifecycle.py:33
  - src/harpia/adapters/cli/commands/install_lifecycle.py:41
  - src/harpia/install/uninstaller.py:429
  - src/harpia/install/uninstaller.py:431
- Violated criterion: Acceptance criterion 1: uninstall help must accurately state the command's effects and behavior.
- Detail: The corrective help correctly explains that the managed root and its config.yml are removed and that durable data is preserved, but its unconditional interaction statement is broader than the executable path. For a missing root, main() exits successfully before asking; for an unsafe root, it exits with failure before asking. The existing apply behavior is not itself a defect here, and changing it would violate the frozen apply contract. The documentation should describe confirmation as conditional on a present safe removable root. This is a directly reachable discrepancy in the newly corrected help, not a request to alter deletion semantics.
- Potential solution: Qualify the help text, for example: "Apply asks for confirmation when a safe managed root is present; absent or unsafe roots are reported without removal." Add isolated CLI assertions for absent-root and unsafe-root --apply help/interaction behavior if the acceptance perimeter permits.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 279.4565100048203
- Token usage: input: 1597; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.82; probabilities: aligned=0.89, inconsistent=0.07, insufficient=0.03, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.86; margin=0.74; probabilities: conflict=0.02, outside=0.12, unclear=0.0, within=0.86
  - reachability: choice=reachable; dominant_probability=0.91; margin=0.86; probabilities: evidence_missing=0.05, reachable=0.91, unclear=0.01, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.79; margin=0.61; probabilities: defensive_only=0.0, overengineering=0.03, proportionate=0.79, scope_expansion=0.18, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.88; margin=0.78; probabilities: aligned=0.88, mismatch=0.1, missing=0.02, unclear=0.0
