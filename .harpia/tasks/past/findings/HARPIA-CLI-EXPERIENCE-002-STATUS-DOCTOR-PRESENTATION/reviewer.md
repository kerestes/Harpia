---
participant_id: reviewer
task_id: HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 6811642493969a64b4c8f4653f2b51b9ae777c62ee6593dc0dae68f10e7d7fe3
findings:
- id: rev-reconciliation-diagnostic-row
  level: Low
  position: 0
  summary: Reconciliation summary renders an extra Diagnostic row beyond the approved row enumeration
  cause: _reconciliation_rows appends a 'Diagnostic' label row to the Reconciliation section whenever the payload carries entries, but approved rendering decision 2 enumerates the reconciliation summary rows as state + per-category entry counts + anomaly count only; the Q2 disposition likewise sanctions only state + per-category counts.
  impact: 'The doctor human output (and any full-report render) shows one label row the operator-approved rendering decision list does not sanction. The impact is cosmetic and informational only: no machine-readable output, exit code, or engine-payload invariant is affected.'
  potential_solution: 'Either remove the (''Diagnostic'', ...) row from _reconciliation_rows (src/harpia/adapters/cli/commands/diagnostics.py:127) and update the assertion at tests/test_cli_diagnostics.py:614 accordingly, or have the operator explicitly ratify the extra row and record it in the approved rendering decisions in .harpia/tasks/current.md. Whichever path is chosen, also confirm whether the ''Entries: N — ...'' total prefix belongs to the delegated micro-details.'
  references:
  - src/harpia/adapters/cli/commands/diagnostics.py:127
  - src/harpia/adapters/cli/commands/diagnostics.py:117-128
  - tests/test_cli_diagnostics.py:614
  - .harpia/tasks/current.md:99-101
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: rev-hint-placement-style-untested
  level: Informational
  position: 1
  summary: Debug hint placement and dim style (and reviewers unavailable-state no-table) are implemented correctly but not test-protected
  cause: The focused tests assert the debug hint's presence/absence across the four output paths but never its position relative to the Findings section nor its dim styling, even though approved rendering decision 4 declares a 'dim line after Findings'; likewise the decision-5 no-table rule is tested only for the reviewers 'not_checked' state, not for 'unavailable'.
  impact: A regression that moved the hint above Findings, dropped its dim style, or rendered an empty slot table for the reviewers 'unavailable' state would pass the current suite. The delivered behavior is currently correct (independently observed), so this is a gap in regression protection rather than a delivered-behavior defect.
  potential_solution: Extend the styled-TTY tests to assert the hint line appears after the Findings content and carries the dim attribute in the forced-terminal capture, and add one case with reviewers state 'unavailable' asserting no slot table renders. No production-code change is needed.
  references:
  - tests/test_cli_diagnostics.py:442
  - tests/test_cli_diagnostics.py:469
  - tests/test_cli_diagnostics.py:382
  - src/harpia/adapters/cli/commands/diagnostics.py:266-268
  - .harpia/tasks/current.md:104-108
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 6811642493969a64b4c8f4653f2b51b9ae777c62ee6593dc0dae68f10e7d7fe3

## Finding Low — rev-reconciliation-diagnostic-row

- Level: Low
- Position: 0
- Summary: Reconciliation summary renders an extra Diagnostic row beyond the approved row enumeration
- Cause: _reconciliation_rows appends a 'Diagnostic' label row to the Reconciliation section whenever the payload carries entries, but approved rendering decision 2 enumerates the reconciliation summary rows as state + per-category entry counts + anomaly count only; the Q2 disposition likewise sanctions only state + per-category counts.
- Impact: The doctor human output (and any full-report render) shows one label row the operator-approved rendering decision list does not sanction. The impact is cosmetic and informational only: no machine-readable output, exit code, or engine-payload invariant is affected.
- Evidence: Supplemental isolated run (repo venv, TERM=xterm, forced-terminal console, synthetic engine-shaped payload with reconciliation.diagnostic='some_diag' and entries [matched, moved, weird_cat]) observed the Reconciliation section rows exactly: 'State: ok', 'Entries: 3 — 1 matched, 1 moved, 1 weird_cat', 'Anomalies: 0', 'Diagnostic: some_diag'. The repository suite locks the row in rather than merely tolerating it: tests/test_cli_diagnostics.py:614 asserts "Diagnostic: none" among the rendered detail rows. For the status command the deviation does not appear (reconciliation has no entries key, so only 'State: not_checked' renders).
- References:
  - src/harpia/adapters/cli/commands/diagnostics.py:127
  - src/harpia/adapters/cli/commands/diagnostics.py:117-128
  - tests/test_cli_diagnostics.py:614
  - .harpia/tasks/current.md:99-101
- Violated criterion: Approved rendering decision 2 (Reconciliation summary rows: state + per-category entry counts + anomaly count) and OBJ-001 rendering fidelity to the approved decisions
- Detail: The task's approved rendering decisions define the Reconciliation summary as rows '(state + per-category entry counts + anomaly count)' and the Q2 operator disposition as '(state + per-category counts); per-entry detail remains in findings and --json'. The delivered renderer _reconciliation_rows builds three sanctioned rows (State, Entries, Anomalies) and additionally appends ('Diagnostic', reconciliation.get('diagnostic'), False) at diagnostics.py:127 whenever 'entries' is present. The row is engine-faithful (the reconciliation report carries a diagnostic field) and harmless, but it is a row-level addition, not one of the delegated formatting micro-details (empty lists -> 'none', booleans -> present/missing, IDs full with wrapping, empty Findings -> 'None' row), and it is not enumerated in decision 2. Two readings are possible: the enumeration is exhaustive (the row is unapproved) or it is a minimum (the row is fine); the stricter reading matches how decision 3 enumerates the Developer setup trio exactly. The same inspection notes a lesser aspect: the Entries row renders 'N — <counts>' with a total-count prefix, whereas the decision says 'per-category entry counts'; that is a formatting embellishment of a sanctioned row and closer to delegated micro-detail territory, so it is recorded here only as context. All other rendered content was traced to approved decisions or delegated micro-details and found conforming: section order/titles, state-color local mapping (every engine state vocabulary word — global_config not_checked/missing/invalid/valid; project not_checked/absent/invalid/valid; index and reconciliation ok/missing/unavailable/not_checked; reviewers not_checked/installation_only/unavailable/checked; developer_setup valid/absent/unsafe/repairable/invalid — is mapped, unknown words render plain), reviewer semantics/materialized_drift label rows above the exact four-column table, no table for not_checked/unavailable (no slots key), severity-ordered findings without dedup, and the doctor-only hint wording.
- Potential solution: Either remove the ('Diagnostic', ...) row from _reconciliation_rows (src/harpia/adapters/cli/commands/diagnostics.py:127) and update the assertion at tests/test_cli_diagnostics.py:614 accordingly, or have the operator explicitly ratify the extra row and record it in the approved rendering decisions in .harpia/tasks/current.md. Whichever path is chosen, also confirm whether the 'Entries: N — ...' total prefix belongs to the delegated micro-details.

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

## Finding Informational — rev-hint-placement-style-untested

- Level: Informational
- Position: 1
- Summary: Debug hint placement and dim style (and reviewers unavailable-state no-table) are implemented correctly but not test-protected
- Cause: The focused tests assert the debug hint's presence/absence across the four output paths but never its position relative to the Findings section nor its dim styling, even though approved rendering decision 4 declares a 'dim line after Findings'; likewise the decision-5 no-table rule is tested only for the reviewers 'not_checked' state, not for 'unavailable'.
- Impact: A regression that moved the hint above Findings, dropped its dim style, or rendered an empty slot table for the reviewers 'unavailable' state would pass the current suite. The delivered behavior is currently correct (independently observed), so this is a gap in regression protection rather than a delivered-behavior defect.
- Evidence: tests/test_cli_diagnostics.py:442-451 (test_debug_hint_is_doctor_human_path_only) assert DEBUG_HINT present/absent only; test_styled_tty_renders_sections_in_approved_order (tests/test_cli_diagnostics.py:469) orders section title lines only and ignores the hint line; the styled tests assert dim/color attributes for state and boolean rows but never for the hint; test_reviewers_without_slots_render_no_table (tests/test_cli_diagnostics.py:382) exercises only 'State: not_checked', while decision 5 names not_checked/unavailable. A supplemental isolated forced-terminal render confirmed the current implementation prints '\x1b[2mDebug logging: set HARPIA_LOG_LEVEL=DEBUG to include debug records on stderr.\x1b[0m' after the Findings section and before Developer setup, and that the engine emits reviewers {'state': 'unavailable'} without a slots key so the guard renders no table.
- References:
  - tests/test_cli_diagnostics.py:442
  - tests/test_cli_diagnostics.py:469
  - tests/test_cli_diagnostics.py:382
  - src/harpia/adapters/cli/commands/diagnostics.py:266-268
  - .harpia/tasks/current.md:104-108
- Violated criterion: OBJ-004 (focused tests cover the hint) read against approved rendering decisions 4 and 5: the declared hint placement/style and the unavailable-state no-table rule lack any assertion
- Detail: Approved rendering decision 4 declares the hint as a 'dim line after Findings', doctor-only, human-path-only, with exact wording. The tests fully cover the scoping half (doctor/status x human/JSON presence matrix, plus presence checks in the styled and plain renders) and the wording, but two declared attributes — the 'dim' style and the 'after Findings' placement — have no assertion. test_styled_tty_renders_sections_in_approved_order filters output lines to exact section titles and orders those, so a hint relocation above Findings or a style change from dim to plain would be invisible to the suite. Similarly, decision 5's 'no empty table for not_checked/unavailable states' is protected only for not_checked; the 'unavailable' path shares the same `if slots:` guard and the engine emits no slots key in that state, so the behavior is structurally safe today, but no test pins it. No production change is required; this finding records that parts of the approved rendering contract are verified by inspection and supplemental observation only, and would not be caught by the repository suite if they regressed.
- Potential solution: Extend the styled-TTY tests to assert the hint line appears after the Findings content and carries the dim attribute in the forced-terminal capture, and add one case with reviewers state 'unavailable' asserting no slot table renders. No production-code change is needed.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 262.9694780002865
- Token usage: input: 2144; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.84; probabilities: conflict=0.0, outside=0.08, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.71; probabilities: evidence_missing=0.1, reachable=0.81, unclear=0.05, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.74; margin=0.57; probabilities: defensive_only=0.08, overengineering=0.01, proportionate=0.74, scope_expansion=0.17, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.82; margin=0.72; probabilities: aligned=0.82, mismatch=0.1, missing=0.07, unclear=0.01
