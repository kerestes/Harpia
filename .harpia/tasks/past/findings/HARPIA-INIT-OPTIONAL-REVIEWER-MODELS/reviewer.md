---
participant_id: reviewer
task_id: HARPIA-INIT-OPTIONAL-REVIEWER-MODELS
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 504d172c716eef4e4661a370db9cda24646adb82cad69522a6233524f599da40
findings:
- id: REV1-01-SUMMARY-ASSERT-TAUTOLOGY
  level: Low
  position: 0
  summary: Init optional-model test asserts fallback phrases that the static explanatory text always satisfies.
  cause: tests/test_init_optional_models.py:53-54 match the phrases 'harness default' and 'shared by both reviewers' against the entire CLI output, which always contains the fixed pre-prompt explanation at src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:327-332 ('...or the harness default if none exist. One model is shared by both reviewers...').
  impact: The two assertions cannot fail if the effective-fallback summary regresses or disappears. In the parametrized case ('one','two',['one','two']) the summary actually prints '(assigned in order)' and 'harness default' appears nowhere in the summary, yet both assertions pass via the static text, so this test provides no evidence for the summary behavior it appears to check.
  potential_solution: 'Scope lines 53-54 to the post-prompt output region the way test_suggestions_and_choice_summary does (split at ''Second reviewer model:'') or assert the exact summary sentences (''Effective fallback: harness default; no model is passed.'' / ''Effective reviewer models from ...'').'
  references:
  - tests/test_init_optional_models.py:53
  - tests/test_init_optional_models.py:54
  - tests/test_init_optional_models.py:118
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:327
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REV1-02-MODELS-SET-CONTRACT-UNPINNED
  level: Low
  position: 1
  summary: New models set tests do not pin the documented exit-code contract or the show help note.
  cause: tests/test_cli_models.py:118 asserts only 'rejected.exit_code != 0' for mixed forms, invalid counts, and invalid identifiers, while the command docstring (src/harpia/adapters/cli/commands/models.py:169-171) documents 'Exit 0 on success, 1 on failure, 2 for invalid usage'; and the help assertion at tests/test_cli_models.py:127-128 covers only 'models set --help', while the acceptance criterion 'show/help explains syntax and ordering' also depends on the note added to the 'models show' docstring (models.py:93-94).
  impact: 'A regression that rejected usage errors with exit 1 instead of the documented 2 (or that dropped the syntax/ordering note from models show --help) would pass the repository tests. Current behavior is correct: isolated supplemental probes confirmed exit code 2 with no config writes for mixed forms, zero values, and three --model values, exit code 1 for invalid identifiers (matching pre-change failure semantics), and both models show --help and models set --help containing the --model syntax and ordering text.'
  potential_solution: Pin 'assert rejected.exit_code == 2' for the mixed-form and invalid-count cases (exit 1 for the invalid-identifier case), and add the syntax/ordering assertion for 'models show --help' alongside the existing 'models set --help' check.
  references:
  - tests/test_cli_models.py:118
  - tests/test_cli_models.py:127
  - src/harpia/adapters/cli/commands/models.py:169
  - src/harpia/adapters/cli/commands/models.py:93
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REV1-03-PRIVATE-HELPER-IMPORT
  level: Informational
  position: 2
  summary: Init interaction imports the module-private _safe redaction helper from the models command module.
  cause: The new init summary needed URL-credential redaction consistent with models show; the existing redaction logic (_safe) is a private helper of src/harpia/adapters/cli/commands/models.py and no shared redaction helper exists, so interactions.py imports it by its private name (line 9).
  impact: 'Ownership coupling between two command modules: any rename or refactor of models.py internals now breaks the init interaction at import time, and the redaction contract is shared implicitly rather than through a declared helper. No behavioral defect: redaction of URL-like identifiers works in the init summary and is tested (tests/test_init_optional_models.py:135-151).'
  potential_solution: 'Optional: promote _safe/_safe_endpoint to a declared shared redaction helper (shared module or exported name) used by both commands/models.py and project_lifecycle/interactions.py; not required for acceptance and would need the corresponding narrow perimeter allowance.'
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:9
  - src/harpia/adapters/cli/commands/models.py:32
  - tests/test_init_optional_models.py:135
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REV1-04-POLICY-HEADER-EMPTY-VALUE-ROW
  level: Informational
  position: 3
  summary: 'Policy header is rendered as an empty-value label row, producing ''Selected repository policy: '' with a dangling colon-space.'
  cause: 'render_section emits rows as ''label: value'' lines (src/harpia/adapters/cli/shared/presentation.py:132-133); src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:227 passes [(''Selected repository policy'', '''')] to obtain a header line, so the rendered line is ''Selected repository policy: '' with an empty value in every environment.'
  impact: 'Cosmetic only: a trailing '': '' appears in init output (styled dim on a real TTY); the old header string ''Selected repository policy:'' remains a prefix of the new line, so scripted matchers on the old text still match. No functional or contract break.'
  potential_solution: Render the header as a title-only section (render_section(..., 'Project', ())) and echo the 'Selected repository policy' line separately, or pass a meaningful value instead of an empty string.
  references:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:227
  - src/harpia/adapters/cli/shared/presentation.py:133
  - src/harpia/adapters/cli/commands/harness.py:79
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-INIT-OPTIONAL-REVIEWER-MODELS
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 504d172c716eef4e4661a370db9cda24646adb82cad69522a6233524f599da40

## Finding Low — REV1-01-SUMMARY-ASSERT-TAUTOLOGY

- Level: Low
- Position: 0
- Summary: Init optional-model test asserts fallback phrases that the static explanatory text always satisfies.
- Cause: tests/test_init_optional_models.py:53-54 match the phrases 'harness default' and 'shared by both reviewers' against the entire CLI output, which always contains the fixed pre-prompt explanation at src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:327-332 ('...or the harness default if none exist. One model is shared by both reviewers...').
- Impact: The two assertions cannot fail if the effective-fallback summary regresses or disappears. In the parametrized case ('one','two',['one','two']) the summary actually prints '(assigned in order)' and 'harness default' appears nowhere in the summary, yet both assertions pass via the static text, so this test provides no evidence for the summary behavior it appears to check.
- Evidence: tests/test_init_optional_models.py:53-54 assert on result.output for all four parametrized cases; interactions.py:327-332 prints both asserted phrases unconditionally before any prompt; for the ('one','two') case the summary at interactions.py:359-367 prints '(assigned in order)'. The behavior itself is honestly verified elsewhere: tests/test_init_optional_models.py:118-128 splits output at 'Second reviewer model:' and asserts the summary strings in the post-prompt region only. Isolated supplemental probes under /tmp/opencode/HARPIA-INIT-OPTIONAL-REVIEWER-MODELS/ confirmed the exact summary sentences are correct today.
- References:
  - tests/test_init_optional_models.py:53
  - tests/test_init_optional_models.py:54
  - tests/test_init_optional_models.py:118
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:327
- Violated criterion: Focused tests cover flows, CLI parser, invalid/cancel input, regression, presentation and fallback.
- Detail: Traced criterion to evidence: the summary/fallback behavior promised by the acceptance criteria ('Explain empty-local global fallback and absent-global harness default, and one-model sharing') is implemented and demonstrably correct (verified with exact-string isolated probes for zero/one/two local models, with and without global suggestions). However, in the flow test test_init_optional_models the two summary-related assertions at lines 53-54 are satisfied by the constant explanatory text printed before the prompts rather than by the summary produced after the prompts. The strongest demonstration is the ('one','two') case: the summary says '(assigned in order)', so the asserted phrase 'shared by both reviewers' can only come from the static explanation, and the asserted phrase 'harness default' is likewise always present in that explanation regardless of the fallback path taken. This is an evidence-strength defect in one test, not a behavioral defect: test_suggestions_and_choice_summary (same file, lines 105-132) restricts its checks to the region after the 'Second reviewer model:' prompt and does assert the summary strings ('harness default', 'global preferences', 'shared by both reviewers', 'assigned in order') plus unchanged global config, so the behavior would be caught if it broke. Recorded at Low because the coverage gap is compensated, but the misleading assertions should not stand as evidence for the fallback explanation criterion.
- Potential solution: Scope lines 53-54 to the post-prompt output region the way test_suggestions_and_choice_summary does (split at 'Second reviewer model:') or assert the exact summary sentences ('Effective fallback: harness default; no model is passed.' / 'Effective reviewer models from ...').

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 809.048511000583
- Token usage: input: 2180; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.64; probabilities: evidence_missing=0.1, reachable=0.75, unclear=0.04, unreachable=0.11
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.99, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0

## Finding Low — REV1-02-MODELS-SET-CONTRACT-UNPINNED

- Level: Low
- Position: 1
- Summary: New models set tests do not pin the documented exit-code contract or the show help note.
- Cause: tests/test_cli_models.py:118 asserts only 'rejected.exit_code != 0' for mixed forms, invalid counts, and invalid identifiers, while the command docstring (src/harpia/adapters/cli/commands/models.py:169-171) documents 'Exit 0 on success, 1 on failure, 2 for invalid usage'; and the help assertion at tests/test_cli_models.py:127-128 covers only 'models set --help', while the acceptance criterion 'show/help explains syntax and ordering' also depends on the note added to the 'models show' docstring (models.py:93-94).
- Impact: A regression that rejected usage errors with exit 1 instead of the documented 2 (or that dropped the syntax/ordering note from models show --help) would pass the repository tests. Current behavior is correct: isolated supplemental probes confirmed exit code 2 with no config writes for mixed forms, zero values, and three --model values, exit code 1 for invalid identifiers (matching pre-change failure semantics), and both models show --help and models set --help containing the --model syntax and ordering text.
- Evidence: tests/test_cli_models.py:118 'assert rejected.exit_code != 0'; tests/test_cli_models.py:127-128 help assertion restricted to ['models','set','--help']; src/harpia/adapters/cli/commands/models.py:93-94 and 166-171 (documented contract). Repository convention elsewhere pins usage exit codes exactly (e.g. tests/test_cli.py:57-58, tests/test_cli.py:283 'assert result.exit_code == 2'). Supplemental evidence: /tmp/opencode/HARPIA-INIT-OPTIONAL-REVIEWER-MODELS/test_reviewer1_supplemental.py (16 passed) covering exit codes 2/1 and both help outputs.
- References:
  - tests/test_cli_models.py:118
  - tests/test_cli_models.py:127
  - src/harpia/adapters/cli/commands/models.py:169
  - src/harpia/adapters/cli/commands/models.py:93
- Violated criterion: Focused tests cover flows, CLI parser, invalid/cancel input, regression, presentation and fallback.
- Detail: The acceptance criterion for the repeatable option ('mixing forms or invalid counts is rejected without config changes; show/help explains syntax and ordering') is behaviorally satisfied and I verified it independently in an isolated workspace: mixed '--model a positional', zero values, and three --model values all exit 2 with the expected messages and zero writes; invalid identifiers exit 1 exactly as the pre-change positional path did; positional syntax with one and two values still works in order; --model writes global and local scopes in order with dry-run support. The deviation is only in evidence strength: the new tests accept any non-zero exit, so the documented '2 for invalid usage / 1 on failure' split is not pinned for the new rejection paths, and the 'models show --help' half of the help criterion is implemented but untested. The behavior as delivered matches the documented contract (my probes), so this is an evidence gap, not a defect in the shipped parser.
- Potential solution: Pin 'assert rejected.exit_code == 2' for the mixed-form and invalid-count cases (exit 1 for the invalid-identifier case), and add the syntax/ordering assertion for 'models show --help' alongside the existing 'models set --help' check.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 404.29043999756686
- Token usage: input: 2085; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.85; margin=0.75; probabilities: aligned=0.85, inconsistent=0.04, insufficient=0.1, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.94; probabilities: conflict=0.0, outside=0.03, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.69; margin=0.42; probabilities: evidence_missing=0.27, reachable=0.69, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.96; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.98, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

## Finding Informational — REV1-03-PRIVATE-HELPER-IMPORT

- Level: Informational
- Position: 2
- Summary: Init interaction imports the module-private _safe redaction helper from the models command module.
- Cause: The new init summary needed URL-credential redaction consistent with models show; the existing redaction logic (_safe) is a private helper of src/harpia/adapters/cli/commands/models.py and no shared redaction helper exists, so interactions.py imports it by its private name (line 9).
- Impact: Ownership coupling between two command modules: any rename or refactor of models.py internals now breaks the init interaction at import time, and the redaction contract is shared implicitly rather than through a declared helper. No behavioral defect: redaction of URL-like identifiers works in the init summary and is tested (tests/test_init_optional_models.py:135-151).
- Evidence: src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:9 'from harpia.adapters.cli.commands.models import _safe'; helper defined at src/harpia/adapters/cli/commands/models.py:32-41; used at interactions.py:335, 352, 366. The project records the same class of coupling as informational for commands/harness.py importing private _read_regular_bytes/_restore_targets ('informational REV-002, with no refactor requested', .harpia/context/modules.md).
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:9
  - src/harpia/adapters/cli/commands/models.py:32
  - tests/test_init_optional_models.py:135
- Violated criterion: No acceptance criterion violated; informational contracts/boundaries observation (private cross-module helper import), consistent with the recorded informational REV-002 treatment in modules.md.
- Detail: Review-contract classification: preference, not defect. The import keeps redaction behavior byte-identical to the existing models show display path, which the task requires ('exposing anything beyond the existing model-display behavior' is what the amendment forbids, and reusing _safe is the minimal way to match it). The task's whitelist even anticipated a helper move to shared/presentation.py 'only if a narrowly necessary existing-standard helper is required', but redaction is not part of the presentation standard's vocabulary (palette, section titles, findings, reviewer slots, JSON), so no approved shared home exists. The concern is purely structural: a private name crossing module ownership lines, where a future internal refactor of models.py would break the init adapter import. Recorded at Informational following the repository's own precedent for exactly this pattern (REV-002 in .harpia/context/modules.md, explicitly 'no refactor requested').
- Potential solution: Optional: promote _safe/_safe_endpoint to a declared shared redaction helper (shared module or exported name) used by both commands/models.py and project_lifecycle/interactions.py; not required for acceptance and would need the corresponding narrow perimeter allowance.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 365.38954800198553
- Token usage: input: 1959; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.8; probabilities: aligned=0.88, inconsistent=0.04, insufficient=0.08, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.84; margin=0.7; probabilities: conflict=0.01, outside=0.14, unclear=0.01, within=0.84
  - reachability: choice=reachable; dominant_probability=0.63; margin=0.34; probabilities: evidence_missing=0.29, reachable=0.63, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.56; margin=0.36; probabilities: defensive_only=0.09, overengineering=0.15, proportionate=0.2, scope_expansion=0.56, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.61; margin=0.39; probabilities: aligned=0.61, mismatch=0.22, missing=0.15, unclear=0.02

## Finding Informational — REV1-04-POLICY-HEADER-EMPTY-VALUE-ROW

- Level: Informational
- Position: 3
- Summary: Policy header is rendered as an empty-value label row, producing 'Selected repository policy: ' with a dangling colon-space.
- Cause: render_section emits rows as 'label: value' lines (src/harpia/adapters/cli/shared/presentation.py:132-133); src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:227 passes [('Selected repository policy', '')] to obtain a header line, so the rendered line is 'Selected repository policy: ' with an empty value in every environment.
- Impact: Cosmetic only: a trailing ': ' appears in init output (styled dim on a real TTY); the old header string 'Selected repository policy:' remains a prefix of the new line, so scripted matchers on the old text still match. No functional or contract break.
- Evidence: interactions.py:227 render_section(build_console(), 'Project', [('Selected repository policy', '')]); presentation.py:132-133 renders f'{label}: {value}'; the title-only precedent elsewhere uses empty rows instead: src/harpia/adapters/cli/commands/harness.py:79 render_section(console, 'Reconciliation', ()).
- References:
  - src/harpia/adapters/cli/commands/project_lifecycle/interactions.py:227
  - src/harpia/adapters/cli/shared/presentation.py:133
  - src/harpia/adapters/cli/commands/harness.py:79
- Violated criterion: CLI presentation standard (.harpia/context/design.md): 'label: value' lines are dim label-value rows; an empty-value row deviates from that row semantics. Cosmetic only; the criterion 'Init uses approved shared presentation features where applicable' is otherwise satisfied (approved section titles Project/Reviewers via the shared helpers, FORCE_COLOR clamp and NO_COLOR inherited and verified).
- Detail: The presentation criterion is otherwise met: init now uses the approved section titles through the shared helpers, and I verified on the exact render path init uses that non-TTY output emits no ANSI even with FORCE_COLOR=1 and that NO_COLOR suppresses styling on a simulated TTY (isolated probes, both passed). The single deviation is the row shape: render_section's contract is 'label: value' pairs, and passing an empty value yields a colon-space with nothing after it. The established pattern for a title-only header is an empty rows sequence (harness.py:79). Trivial cosmetic artifact; recorded for completeness rather than as a required correction.
- Potential solution: Render the header as a title-only section (render_section(..., 'Project', ())) and echo the 'Selected repository policy' line separately, or pass a meaningful value instead of an empty string.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 390.2741479978431
- Token usage: input: 1846; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.86; probabilities: aligned=0.91, inconsistent=0.03, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.58; probabilities: evidence_missing=0.18, reachable=0.76, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.02, proportionate=0.96, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0
