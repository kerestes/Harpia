---
participant_id: cli-reviewer
task_id: HARPIA-CLI-DIAGNOSTICS-007
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: b9f13fea0c0ed1ba0a456ca82a3004560105859d5e144f3f560e6d3ec7e6b097
findings:
- id: CLI-DIAGNOSTICS-007-CLI-001
  level: Low
  position: 0
  summary: Reconciliation remedy targets the working directory rather than the diagnosed project
  cause: The warning remedy hard-codes `harpia reconcile --check` without passing the selected project directory.
  impact: When doctor is run with --directory for another project, the suggested command checks an unrelated family or fails to find a project.
  potential_solution: Make the remedy explicitly direct the user to run `harpia reconcile --check` against the resolved project root as its positional directory, with shell-safe presentation or clear instructions to select that directory.
  references:
  - src/harpia/adapters/cli/commands/diagnostics.py:43
  - src/harpia/engine/use_cases/diagnostics.py:220
  - src/harpia/engine/use_cases/diagnostics.py:240
  - src/harpia/adapters/cli/commands/reconcile.py:21
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): cli-reviewer
- Task: HARPIA-CLI-DIAGNOSTICS-007
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: b9f13fea0c0ed1ba0a456ca82a3004560105859d5e144f3f560e6d3ec7e6b097

## Finding Low — CLI-DIAGNOSTICS-007-CLI-001

- Level: Low
- Position: 0
- Summary: Reconciliation remedy targets the working directory rather than the diagnosed project
- Cause: The warning remedy hard-codes `harpia reconcile --check` without passing the selected project directory.
- Impact: When doctor is run with --directory for another project, the suggested command checks an unrelated family or fails to find a project.
- Evidence: Diagnostics accepts --directory and resolves that project, but every non-matched reconciliation entry emits `Inspect the family with harpia reconcile --check.` The reconcile command defaults its positional directory to `Path(".")` and dispatches that value. These operations therefore select different instances whenever the current directory and selected project differ.
- References:
  - src/harpia/adapters/cli/commands/diagnostics.py:43
  - src/harpia/engine/use_cases/diagnostics.py:220
  - src/harpia/engine/use_cases/diagnostics.py:240
  - src/harpia/adapters/cli/commands/reconcile.py:21
- Violated criterion: Healthy, missing, invalid, unavailable and partial states produce correct classifications, documented remedies and requested exit status; reconciliation is scoped to the current family.
- Detail: For example, invoking `harpia doctor --directory /some/other/project` from an unrelated directory can produce `instance_pending`, `instance_moved`, `instance_stale`, or `instance_duplicate` and advise `harpia reconcile --check`. Copying that command examines the caller's current directory instead of /some/other/project. If the current directory is another Harpia instance it may present a clean report for the wrong family; if it is not an instance it fails. The structured JSON carries the same misleading remedy.
- Potential solution: Make the remedy explicitly direct the user to run `harpia reconcile --check` against the resolved project root as its positional directory, with shell-safe presentation or clear instructions to select that directory.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 331.84251400234643
- Token usage: input: 1593; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.65; probabilities: evidence_missing=0.16, reachable=0.81, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.98, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0
