---
participant_id: reviewer
task_id: HARPIA-HARNESS-RECONCILE-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_4c0d046abdf64ed4bbb890b49738d69a
submission_sha256: 08809ba07214fe396e985454c836b2a69ff1de46cb09c862952e6d2607d3ffc2
findings:
- id: REV-001
  level: Low
  position: 0
  summary: The CLI consent test's NO_COLOR parameterization is a vacuous oracle and no assertion covers styled output for the harness command.
  cause: test_terminal_consent_is_individual_and_default_no runs both no_color parameterizations through a CliRunner non-TTY capture; build_console derives force_terminal=False for that stream, which suppresses ANSI regardless of NO_COLOR, so the assertion at tests/test_cli_harness_reconcile.py:101 observes the identical outcome whether NO_COLOR is set or deleted.
  impact: A regression in which the harness command stops honoring NO_COLOR, or stops using the approved palette, would still pass the delivered suite; the AC-7 color claims for this command are evidenced only structurally (via style_for_state/build_console usage), not by a discriminating assertion.
  potential_solution: Add one discriminating assertion that renders through a forced-terminal console (build_console(..., force_terminal=True, no_color=True/False)) and asserts ANSI presence/absence per NO_COLOR, and/or assert that at least one state word is emitted with the approved palette style; alternatively drop the vacuous no_color parametrization and rely on the foundation tests while documenting that choice.
  references:
  - tests/test_cli_harness_reconcile.py:44
  - tests/test_cli_harness_reconcile.py:101
  - tests/test_cli_presentation.py:94
  - src/harpia/adapters/cli/commands/harness.py:33
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
- id: REV-002
  level: Informational
  position: 1
  summary: The engine use case imports two underscore-private helpers from config and install modules, coupling its safety guarantees to unowned internals.
  cause: reconcile_harnesses imports _read_regular_bytes from harpia.config.global_config and _restore_targets from harpia.install.registration; both are module-private functions defined and owned outside the engine.
  impact: The safe-read and rollback/compensation behavior that AC-5 requires (per-harness failure and rollback-failure disclosure, safe retry) can silently change or break under this use case when those modules are refactored, since no published interface guards the semantics being relied upon.
  potential_solution: Promote _read_regular_bytes and _restore_targets to documented public helpers (or a small shared safe-io/restore module) whose semantics are covered by tests, then import them as contracts; or record the dependency in the module docstring/decisions so later refactors preserve it.
  references:
  - src/harpia/engine/use_cases/harness_reconcile.py:16
  - src/harpia/engine/use_cases/harness_reconcile.py:25
  - src/harpia/config/global_config.py:164
  - src/harpia/install/registration.py:246
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-HARNESS-RECONCILE-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_4c0d046abdf64ed4bbb890b49738d69a
- Submission SHA-256: 08809ba07214fe396e985454c836b2a69ff1de46cb09c862952e6d2607d3ffc2

## Finding Low — REV-001

- Level: Low
- Position: 0
- Summary: The CLI consent test's NO_COLOR parameterization is a vacuous oracle and no assertion covers styled output for the harness command.
- Cause: test_terminal_consent_is_individual_and_default_no runs both no_color parameterizations through a CliRunner non-TTY capture; build_console derives force_terminal=False for that stream, which suppresses ANSI regardless of NO_COLOR, so the assertion at tests/test_cli_harness_reconcile.py:101 observes the identical outcome whether NO_COLOR is set or deleted.
- Impact: A regression in which the harness command stops honoring NO_COLOR, or stops using the approved palette, would still pass the delivered suite; the AC-7 color claims for this command are evidenced only structurally (via style_for_state/build_console usage), not by a discriminating assertion.
- Evidence: Isolated supplemental probe /tmp/opencode/HARPIA-HARNESS-RECONCILE-002/probe_c_nocolor_oracle.py replayed the delivered test's exact scenario twice (NO_COLOR=1 vs NO_COLOR deleted, both with FORCE_COLOR=1): both runs produced byte-identical output containing no escape sequences, so the no_color=True case cannot fail due to NO_COLOR mishandling. Shared foundation behavior is separately tested in tests/test_cli_presentation.py (NO_COLOR on a forced-terminal console, FORCE_COLOR clamps), so the underlying behavior is covered at the foundation level but not end-to-end for this command's output.
- References:
  - tests/test_cli_harness_reconcile.py:44
  - tests/test_cli_harness_reconcile.py:101
  - tests/test_cli_presentation.py:94
  - src/harpia/adapters/cli/commands/harness.py:33
- Violated criterion: Acceptance criterion AC-7 (output 'honors non-TTY and NO_COLOR behavior') as test evidence, and AC-8's test-honesty expectation that assertions would fail if the behavior broke
- Detail: The test parametrizes no_color over [True, False] and sets or deletes NO_COLOR (tests/test_cli_harness_reconcile.py:62-66), but every assertion is identical across both cases: exit 0, the [y/N] prompt text, no ANSI in output, declined/registered wording, and persisted global state. Because the invocation is captured on a non-TTY stream, build_console's TTY derivation forces force_terminal=False and rich emits no styling regardless of NO_COLOR (src/harpia/adapters/cli/shared/presentation.py:89-96); the probe confirms the two outputs are byte-identical. Consequently the parameter cannot distinguish 'NO_COLOR honored' from 'NO_COLOR ignored', and nothing in the new tests asserts that styled output appears and follows STATE_STYLES when a terminal is present. This is an oracle gap in the evidence chain for AC-7, not a demonstrated behavior defect: the shared foundation's NO_COLOR and FORCE_COLOR contract is covered by tests/test_cli_presentation.py, and the harness command routes styling through build_console/style_for_state by construction. The gap matters for future regressions specific to this command (for example, constructing a private Console or hard-coding styles), which the delivered suite would not catch.
- Potential solution: Add one discriminating assertion that renders through a forced-terminal console (build_console(..., force_terminal=True, no_color=True/False)) and asserts ANSI presence/absence per NO_COLOR, and/or assert that at least one state word is emitted with the approved palette style; alternatively drop the vacuous no_color parametrization and rely on the foundation tests while documenting that choice.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 305.3498869994655
- Token usage: input: 2242; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.83; margin=0.67; probabilities: conflict=0.01, outside=0.16, unclear=0.0, within=0.83
  - reachability: choice=evidence_missing; dominant_probability=0.74; margin=0.54; probabilities: evidence_missing=0.74, reachable=0.2, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, mismatch=0.04, missing=0.01, unclear=0.0

## Finding Informational — REV-002

- Level: Informational
- Position: 1
- Summary: The engine use case imports two underscore-private helpers from config and install modules, coupling its safety guarantees to unowned internals.
- Cause: reconcile_harnesses imports _read_regular_bytes from harpia.config.global_config and _restore_targets from harpia.install.registration; both are module-private functions defined and owned outside the engine.
- Impact: The safe-read and rollback/compensation behavior that AC-5 requires (per-harness failure and rollback-failure disclosure, safe retry) can silently change or break under this use case when those modules are refactored, since no published interface guards the semantics being relied upon.
- Evidence: Imports at src/harpia/engine/use_cases/harness_reconcile.py:14-25; definitions at src/harpia/config/global_config.py:164 (_read_regular_bytes) and src/harpia/install/registration.py:246 (_restore_targets). No repository file outside the permitted perimeter was changed, so this is an encapsulation note rather than a scope breach.
- References:
  - src/harpia/engine/use_cases/harness_reconcile.py:16
  - src/harpia/engine/use_cases/harness_reconcile.py:25
  - src/harpia/config/global_config.py:164
  - src/harpia/install/registration.py:246
- Violated criterion: Scope and approved decisions - permitted-files clause ('src/harpia/install/... and src/harpia/config/global_config.py only as needed for shared, safe behavior'); informational only, no behavioral contract is shown to be violated
- Detail: The task permits using the install and global-config modules for shared, safe behavior, and the helpers chosen do implement exactly the needed semantics (O_NOFOLLOW regular-file reads; snapshot restore used by installer rollback). The concern is purely structural: underscore-private helpers are not contracts, so a rename or semantic change in harpia.install.registration or harpia.config.global_config would not be flagged by any interface change yet would alter the reconciliation guarantees this task establishes (rollback of partial external writes, safe read before compare-and-swap persistence). No current behavior is wrong; this is recorded so the coupling is a deliberate, tracked decision rather than an accident.
- Potential solution: Promote _read_regular_bytes and _restore_targets to documented public helpers (or a small shared safe-io/restore module) whose semantics are covered by tests, then import them as contracts; or record the dependency in the module docstring/decisions so later refactors preserve it.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 251.75300099908782
- Token usage: input: 1870; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.9; margin=0.82; probabilities: conflict=0.01, outside=0.08, unclear=0.01, within=0.9
  - reachability: choice=reachable; dominant_probability=0.54; margin=0.16; probabilities: evidence_missing=0.38, reachable=0.54, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.51; margin=0.2; probabilities: defensive_only=0.13, overengineering=0.05, proportionate=0.51, scope_expansion=0.31, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.77; margin=0.65; probabilities: aligned=0.77, mismatch=0.12, missing=0.07, unclear=0.04
