---
participant_id: reviewer-2
task_id: HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: 941e54ac35dde0c5096da0ab1c59f73b2d923f63b7370e0be0aedbcfa617ef91
findings:
- id: R2-002-01-reviewer-table-markup-sink
  level: High
  position: 0
  summary: 'Reviewer slot table parses rich markup in model values: uncaught MarkupError crash on bracketed strings and silent corruption of rendered values, including dropping the engine''s [redacted] marker.'
  cause: The new human renderer routes engine slot values into presentation.render_reviewer_slots, whose cells are added as plain str via Table.add_row; rich parses str cells as console markup. Model identifiers are deliberately unvalidated opaque strings (reviewer_models.py states they are not re-validated or normalized), and the engine's own redaction marker [redacted] contains brackets, so bracketed values reach the markup parser on ordinary runs.
  impact: harpia status and harpia doctor crash with an uncaught MarkupError traceback on schema-accepted model strings such as evil[/]model (global config model_preferences or project-declared models); balanced markup such as a[red]b[/red]c silently renders as abc (text dropped plus attacker-chosen styling); and on the routine redaction path the Model column shows https://example.com/ instead of the engine value https://example.com/[redacted], losing the visible redaction marker while label rows show the correct value. The flagship feature of this task (the reviewer table) displays corrupted data or fails outright.
  potential_solution: Render reviewer table cells as rich.text.Text literals in presentation.render_reviewer_slots (mirroring render_findings) or escape bracket sequences at the diagnostics.py call site; per the task this touches presentation.py and needs review agreement. Add regression tests with bracket-containing model values (evil[/]model, a[red]b[/red]c, and the [redacted] marker) asserting literal table cells and no crash.
  references:
  - src/harpia/adapters/cli/commands/diagnostics.py:218
  - src/harpia/adapters/cli/shared/presentation.py:178
  - src/harpia/agents/reviewer_models.py:11
  - tests/test_cli_diagnostics.py:433
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
- id: R2-002-02-redaction-assertions-not-discriminating
  level: Low
  position: 1
  summary: Redaction assertions pass via the label row while the reviewer table corrupts the same value; no test covers markup-like table cells, so the suite cannot detect the table rendering defect.
  cause: The human-path redaction assertions check the substring https://example.com/[redacted] against the whole output, which the Model preferences label row satisfies even when the reviewer table drops the marker, and the only table-content test pins cells with a bracket-free model (provider/model#opaque).
  impact: The full suite passed while the Model column silently dropped [redacted] and the crash path existed untested; the recorded green evidence cannot distinguish correct table rendering from corrupted rendering, and a regression in table value fidelity would not be caught.
  potential_solution: Add a focused test that renders a bracket-containing model (for example the redacted URL itself) and asserts the exact reviewer table cell text, plus a test that a model containing [/] renders literally without raising; alternatively scope the redaction-literal assertion to the table rows so it cannot be satisfied by label rows alone.
  references:
  - tests/test_cli_diagnostics.py:429
  - tests/test_cli_diagnostics.py:433
  - tests/test_cli_diagnostics.py:571
  - tests/test_diagnostics.py:156
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: R2-002-03-reconciliation-diagnostic-row-beyond-approval
  level: Informational
  position: 2
  summary: Reconciliation summary renders a Diagnostic row that is not in the operator-enumerated Q2 row set (state plus per-category entry counts plus anomaly count).
  cause: _reconciliation_rows appends a Diagnostic row from reconciliation.get('diagnostic') at diagnostics.py:127, while approved rendering decision 2 enumerates only state, per-category entry counts, and anomaly count for the reconciliation summary.
  impact: 'The section shows a row the approved rendering decision did not enumerate (for example Diagnostic: none in the common healthy case). The row is benign and consistent with the Coordination index section, but the task''s risk note requires rendering deviations to go through review.'
  potential_solution: Either ratify the Diagnostic row as an approved micro-detail in the task record (and ideally show it for the unavailable shape too), or drop the row to match the enumerated Q2 row set exactly.
  references:
  - src/harpia/adapters/cli/commands/diagnostics.py:127
  - .harpia/tasks/current.md:99
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: 941e54ac35dde0c5096da0ab1c59f73b2d923f63b7370e0be0aedbcfa617ef91

## Finding High — R2-002-01-reviewer-table-markup-sink

- Level: High
- Position: 0
- Summary: Reviewer slot table parses rich markup in model values: uncaught MarkupError crash on bracketed strings and silent corruption of rendered values, including dropping the engine's [redacted] marker.
- Cause: The new human renderer routes engine slot values into presentation.render_reviewer_slots, whose cells are added as plain str via Table.add_row; rich parses str cells as console markup. Model identifiers are deliberately unvalidated opaque strings (reviewer_models.py states they are not re-validated or normalized), and the engine's own redaction marker [redacted] contains brackets, so bracketed values reach the markup parser on ordinary runs.
- Impact: harpia status and harpia doctor crash with an uncaught MarkupError traceback on schema-accepted model strings such as evil[/]model (global config model_preferences or project-declared models); balanced markup such as a[red]b[/red]c silently renders as abc (text dropped plus attacker-chosen styling); and on the routine redaction path the Model column shows https://example.com/ instead of the engine value https://example.com/[redacted], losing the visible redaction marker while label rows show the correct value. The flagship feature of this task (the reviewer table) displays corrupted data or fails outright.
- Evidence: Isolated probes in /tmp/opencode/HARPIA-CLI-EXPERIENCE-002-STATUS-DOCTOR-PRESENTATION/ against the working tree (uv run python, isolated HOME/XDG tmp roots, no repo writes): CliRunner status with model_preferences ['evil[/]model'] exits 1 with exception MarkupError: closing tag '[/]' at position 4 has nothing to close; ['a[red]b[/red]c'] renders the Model cell abc while the label row shows a[red]b[/red]c; ['https://example.com/x[1]'] renders the Model cell https://example.com/ while the label row shows https://example.com/[redacted]. Direct render_reviewer_slots probes show the same for styled and plain consoles.
- References:
  - src/harpia/adapters/cli/commands/diagnostics.py:218
  - src/harpia/adapters/cli/shared/presentation.py:178
  - src/harpia/agents/reviewer_models.py:11
  - tests/test_cli_diagnostics.py:433
- Violated criterion: OBJ-001 and acceptance criterion 1: status/doctor must render the reviewer slot table from the engine result; the table must faithfully show each slot's model. Also the engine-redaction contract on the human path (task Q5 redaction preservation; tests/test_diagnostics.py:160 intent) and the risk-2 rule that rendering deviations from the approved standard require review.
- Detail: The defect is newly introduced by this diff even though the sink lives in card-001 shared code: the pre-change human path serialized values with json.dumps and never parsed markup, and the reviewer table did not exist in diagnostics output before this task. The call site added at diagnostics.py:218 passes engine-controlled strings (model comes from global config model_preferences or project native reviewer definitions, both caller- or contributor-controlled) into render_reviewer_slots, which builds cells with str() and Table.add_row; rich's table rendering parses str cells as console markup, unlike render_findings and the label-row path which use rich.text.Text and are literal-safe. Demonstrated consequences: (1) any unbalanced bracket sequence such as [/] raises MarkupError that escapes _run's (ValueError, OSError) handler and crashes the command with a traceback instead of rendered output; (2) balanced markup is consumed, dropping text and applying caller-chosen styles, a presentation-spoofing vector; (3) the engine's [redacted] marker is silently stripped in the Model column on the standard redaction path (any URL model with credentials, path, query, or fragment), so the table shows a value that differs from the --json payload and no longer visibly signals redaction. No secret is leaked by the corruption, and the JSON path is unaffected. The fix most naturally belongs in render_reviewer_slots (render cells as Text literals), which per the task requires review agreement since presentation.py is outside the permitted files unless a standard addition is agreed; alternatively the diagnostics call site could escape bracket sequences before rendering.
- Potential solution: Render reviewer table cells as rich.text.Text literals in presentation.render_reviewer_slots (mirroring render_findings) or escape bracket sequences at the diagnostics.py call site; per the task this touches presentation.py and needs review agreement. Add regression tests with bracket-containing model values (evil[/]model, a[red]b[/red]c, and the [redacted] marker) asserting literal table cells and no crash.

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

## Finding Low — R2-002-02-redaction-assertions-not-discriminating

- Level: Low
- Position: 1
- Summary: Redaction assertions pass via the label row while the reviewer table corrupts the same value; no test covers markup-like table cells, so the suite cannot detect the table rendering defect.
- Cause: The human-path redaction assertions check the substring https://example.com/[redacted] against the whole output, which the Model preferences label row satisfies even when the reviewer table drops the marker, and the only table-content test pins cells with a bracket-free model (provider/model#opaque).
- Impact: The full suite passed while the Model column silently dropped [redacted] and the crash path existed untested; the recorded green evidence cannot distinguish correct table rendering from corrupted rendering, and a regression in table value fidelity would not be caught.
- Evidence: tests/test_cli_diagnostics.py:433 and tests/test_diagnostics.py:160 assert the redacted literal on the full stdout; isolated probes show the assertion is satisfied by the Model preferences row while the table cell renders https://example.com/. The styled table test at tests/test_cli_diagnostics.py:571 uses only bracket-free model strings, and no test feeds a bracket-containing model through the table.
- References:
  - tests/test_cli_diagnostics.py:429
  - tests/test_cli_diagnostics.py:433
  - tests/test_cli_diagnostics.py:571
  - tests/test_diagnostics.py:156
- Violated criterion: Acceptance criterion 6 and OBJ-004: focused tests must cover the styled TTY rendering with discriminating assertions and preserve redaction coverage; an assertion that passes while the observed behavior is wrong does not discharge the criterion.
- Detail: The preserved redaction assertions do prove the secret never appears in either path, which is the core redaction property, so this is an evidence-strength gap rather than a lost guarantee. However, the test comments claim the human path renders the redacted identifier, and the reviewer table is the one place it does not; because both redaction tests observe whole-output substrings satisfied by the label row, and the table-cell test uses bracket-free fixtures, the suite green result is consistent with the corrupted and crashing table behavior demonstrated in R2-002-01. Tightening the oracle to assert the Model column content specifically (or asserting table cell values for a bracket-containing model) would make the suite able to detect the defect.
- Potential solution: Add a focused test that renders a bracket-containing model (for example the redacted URL itself) and asserts the exact reviewer table cell text, plus a test that a model containing [/] renders literally without raising; alternatively scope the redaction-literal assertion to the table rows so it cannot be satisfied by label rows alone.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 277.69463599997835
- Token usage: input: 1833; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.84; margin=0.72; probabilities: aligned=0.84, inconsistent=0.03, insufficient=0.12, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.67; margin=0.46; probabilities: evidence_missing=0.21, reachable=0.67, unclear=0.06, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.91; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.95, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.9; margin=0.84; probabilities: aligned=0.9, mismatch=0.06, missing=0.03, unclear=0.01

## Finding Informational — R2-002-03-reconciliation-diagnostic-row-beyond-approval

- Level: Informational
- Position: 2
- Summary: Reconciliation summary renders a Diagnostic row that is not in the operator-enumerated Q2 row set (state plus per-category entry counts plus anomaly count).
- Cause: _reconciliation_rows appends a Diagnostic row from reconciliation.get('diagnostic') at diagnostics.py:127, while approved rendering decision 2 enumerates only state, per-category entry counts, and anomaly count for the reconciliation summary.
- Impact: The section shows a row the approved rendering decision did not enumerate (for example Diagnostic: none in the common healthy case). The row is benign and consistent with the Coordination index section, but the task's risk note requires rendering deviations to go through review.
- Evidence: diagnostics.py:117-128 renders State, Entries, Anomalies, and Diagnostic rows for full reports; current.md approved rendering decision 2 lists state plus per-category entry counts plus anomaly count, with no diagnostic row.
- References:
  - src/harpia/adapters/cli/commands/diagnostics.py:127
  - .harpia/tasks/current.md:99
- Violated criterion: Approved rendering decision 2 (Q2 reconciliation summary row set) together with risk 2: section layout deviations from the approved standard require review.
- Detail: The diagnostic value shown (for example index_corrupt when the index load degraded) is genuinely informative and mirrors the Diagnostic row of the Coordination index section, so this is likely an intended micro-detail that was never ratified rather than a functional problem. It is reported because the approved decision explicitly enumerates the summary rows and the delegated micro-details cover only none/words/None-row/ID-wrapping; leaving an unratified row in the flagship rendering makes the reviewed layout diverge from the operator-approved specification. The same conditional also suppresses the Diagnostic row exactly when it would be most useful (the engine's reconciliation unavailable shape carries only state), though that shape matches the minimal-summary intent.
- Potential solution: Either ratify the Diagnostic row as an approved micro-detail in the task record (and ideally show it for the unavailable shape too), or drop the row to match the enumerated Q2 row set exactly.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 259.1317189999245
- Token usage: input: 1720; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.89; margin=0.83; probabilities: aligned=0.89, inconsistent=0.04, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.67; margin=0.4; probabilities: conflict=0.04, outside=0.27, unclear=0.02, within=0.67
  - reachability: choice=reachable; dominant_probability=0.62; margin=0.32; probabilities: evidence_missing=0.3, reachable=0.62, unclear=0.05, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.57; margin=0.18; probabilities: defensive_only=0.01, overengineering=0.02, proportionate=0.57, scope_expansion=0.39, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.5; margin=0.19; probabilities: aligned=0.5, mismatch=0.31, missing=0.15, unclear=0.04
