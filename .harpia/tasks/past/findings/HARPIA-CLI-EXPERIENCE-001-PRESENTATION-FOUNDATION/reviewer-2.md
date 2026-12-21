---
participant_id: reviewer-2
task_id: HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: e1bab102eb192aea61b87a2bc30b1f54a8070c3033bcd238697b664042499dc8
findings:
- id: REV2-001
  level: Low
  position: 0
  summary: Console factory emits ANSI styling in non-TTY contexts whenever FORCE_COLOR is present (even FORCE_COLOR=0), contradicting the acceptance criterion that no styling is emitted when stdout is not a TTY.
  cause: build_console delegates terminal and color detection entirely to rich's native environment handling (force_terminal=None, no_color=None). Rich treats any presence of FORCE_COLOR as a force-terminal override, so a non-TTY output file still receives styling; the tests' autouse fixture deletes FORCE_COLOR, so the suite never exercises this path.
  impact: Piped or captured CLI output (logs, files, CI capture) can contain ANSI escapes despite the deterministic-output promise; a user exporting FORCE_COLOR=0 intending to disable color gets the opposite. Card 002 will route real command output through this factory, widening the reachable surface.
  potential_solution: 'Decide FORCE_COLOR semantics explicitly: either clamp in build_console (compute force_terminal from the real TTY status and honor FORCE_COLOR only when truthy, or ignore it entirely to enforce the criterion literally) or obtain an operator amendment of the acceptance criterion acknowledging FORCE_COLOR as an explicit user override. Either way, add focused tests pinning the behavior for FORCE_COLOR=1 and FORCE_COLOR=0 in a non-TTY context so card 002 inherits a decided contract.'
  references:
  - src/harpia/adapters/cli/shared/presentation.py:56
  - src/harpia/adapters/cli/shared/presentation.py:69
  - tests/test_cli_presentation.py:16
  - .harpia/tasks/current.md:94
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REV2-002
  level: Low
  position: 1
  summary: The test claiming emit_json is byte-identical to the diagnostics --json path uses a self-referential oracle that cannot detect drift in the real diagnostics emission.
  cause: test_emit_json_is_byte_identical_to_diagnostics_json_path monkeypatches typer.echo and asserts captured == json.dumps(payload), which is internal to the helper itself; the real --json path at diagnostics.py:27 (typer.echo(json.dumps(result))) is never exercised by the test.
  impact: If the diagnostics --json emission ever changes serialization (indent, sort_keys, default=str, different echo) the test stays green while the byte-identity promise of OBJ-002 and the invariance acceptance criterion silently break, which is the exact regression the helper and its test exist to prevent. models.py:109 shares the same emission shape and is likewise unobserved.
  potential_solution: Extend the test to observe the real diagnostics emission for the same payload (for example run diagnostics._run with a monkeypatched typer.echo and compare its emitted string with emit_json's output for an equivalent payload), so byte-identity is asserted across both actual call sites instead of within the helper.
  references:
  - tests/test_cli_presentation.py:223
  - src/harpia/adapters/cli/shared/presentation.py:167
  - src/harpia/adapters/cli/commands/diagnostics.py:27
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REV2-003
  level: Informational
  position: 2
  summary: One legacy-shape test double carrying the removed HarnessSettings.name attribute remains at tests/test_flexible_stack_phase2.py:127, the same masking pattern the amendment removed from tests/test_agent_selective_materialization.py.
  cause: The amendment's double-cleanup scope named only tests/test_agent_selective_materialization.py (5 sites); tests/test_flexible_stack_phase2.py was outside the amendment's permitted files, so its SimpleNamespace(harness=SimpleNamespace(name=...)) double was left unchanged.
  impact: 'No current masking: grep confirms zero harness.name reads remain in src/. But the double keeps a schema-invalid global-config shape in play and would again hide a removed-field failure mode if future code reads global harness fields, which is exactly how the two latent defects this amendment fixed were originally masked.'
  potential_solution: In a follow-up change outside this frozen task, drop the name attribute from the double at tests/test_flexible_stack_phase2.py:127 or replace the double with the real schema-v1 global-config shape used by the new tests/test_list_agents.py and tests/test_materialize_agent.py fixtures.
  references:
  - tests/test_flexible_stack_phase2.py:127
  - tests/test_agent_selective_materialization.py:135
  - src/harpia/config/global_config.py:91
  - src/harpia/engine/use_cases/harness_selection.py:107
  system_one_review:
    status: alert_detected
    disposition: flagged
    triage:
    - needs_attention
    alerts:
    - SCOPE_CLAIM_INCONSISTENCY
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: e1bab102eb192aea61b87a2bc30b1f54a8070c3033bcd238697b664042499dc8

## Finding Low — REV2-001

- Level: Low
- Position: 0
- Summary: Console factory emits ANSI styling in non-TTY contexts whenever FORCE_COLOR is present (even FORCE_COLOR=0), contradicting the acceptance criterion that no styling is emitted when stdout is not a TTY.
- Cause: build_console delegates terminal and color detection entirely to rich's native environment handling (force_terminal=None, no_color=None). Rich treats any presence of FORCE_COLOR as a force-terminal override, so a non-TTY output file still receives styling; the tests' autouse fixture deletes FORCE_COLOR, so the suite never exercises this path.
- Impact: Piped or captured CLI output (logs, files, CI capture) can contain ANSI escapes despite the deterministic-output promise; a user exporting FORCE_COLOR=0 intending to disable color gets the opposite. Card 002 will route real command output through this factory, widening the reachable surface.
- Evidence: Supplemental probe in isolated /tmp workspace using the repo venv python and the working-tree module, printing render_state(error) through build_console() defaults into a non-TTY StringIO: clean env -> no ANSI; FORCE_COLOR=1 -> ANSI present; FORCE_COLOR=0 -> ANSI present; NO_COLOR=1 with FORCE_COLOR=1 -> no ANSI (NO_COLOR wins); TERM=dumb -> no ANSI. Probe limits: synthetic non-TTY file, rich 15.0.0 as installed, no real command output involved.
- References:
  - src/harpia/adapters/cli/shared/presentation.py:56
  - src/harpia/adapters/cli/shared/presentation.py:69
  - tests/test_cli_presentation.py:16
  - .harpia/tasks/current.md:94
- Violated criterion: Acceptance criterion 'No styling is emitted when stdout is not a TTY or NO_COLOR is set' (.harpia/tasks/current.md:94), and OBJ-003 'Focused unit tests prove no styling off-TTY or under NO_COLOR'.
- Detail: The task's included scope names TTY detection, NO_COLOR, and non-interactive contexts for the console factory and states the invariant unconditionally in the acceptance criteria; FORCE_COLOR is not part of the approved contract. The module docstring (presentation.py:8-10 and 62-68) discloses that rich's native detection including FORCE_COLOR applies, so the behavior is documented and plausibly intended as an ecosystem-standard explicit override; that is why this is not scored above Low. Two readings collide: the literal criterion (no styling whenever stdout is not a TTY) versus rich's FORCE_COLOR semantics. The FORCE_COLOR=0 case is surprising under either reading: a falsy value forces color on, which is hostile to the naive user intent of disabling it. NO_COLOR is correctly dominant in both directions (NO_COLOR=1 with FORCE_COLOR=1 emits no styling; NO_COLOR presence wins). Because card 002 will render real status/doctor output through this exact factory, the decision must be pinned before that card, either by enforcing the invariant in the factory or by an operator-approved criterion amendment.
- Potential solution: Decide FORCE_COLOR semantics explicitly: either clamp in build_console (compute force_terminal from the real TTY status and honor FORCE_COLOR only when truthy, or ignore it entirely to enforce the criterion literally) or obtain an operator amendment of the acceptance criterion acknowledging FORCE_COLOR as an explicit user override. Either way, add focused tests pinning the behavior for FORCE_COLOR=1 and FORCE_COLOR=0 in a non-TTY context so card 002 inherits a decided contract.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 272.29145399996924
- Token usage: input: 2335; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, inconsistent=0.05, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.87; margin=0.75; probabilities: conflict=0.12, outside=0.01, unclear=0.0, within=0.87
  - reachability: choice=reachable; dominant_probability=0.92; margin=0.87; probabilities: evidence_missing=0.05, reachable=0.92, unclear=0.02, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.9; margin=0.82; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.9, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.9; margin=0.8; probabilities: aligned=0.9, mismatch=0.1, missing=0.0, unclear=0.0

## Finding Low — REV2-002

- Level: Low
- Position: 1
- Summary: The test claiming emit_json is byte-identical to the diagnostics --json path uses a self-referential oracle that cannot detect drift in the real diagnostics emission.
- Cause: test_emit_json_is_byte_identical_to_diagnostics_json_path monkeypatches typer.echo and asserts captured == json.dumps(payload), which is internal to the helper itself; the real --json path at diagnostics.py:27 (typer.echo(json.dumps(result))) is never exercised by the test.
- Impact: If the diagnostics --json emission ever changes serialization (indent, sort_keys, default=str, different echo) the test stays green while the byte-identity promise of OBJ-002 and the invariance acceptance criterion silently break, which is the exact regression the helper and its test exist to prevent. models.py:109 shares the same emission shape and is likewise unobserved.
- Evidence: Static comparison confirms the promise holds today (diagnostics.py:27 is typer.echo(json.dumps(result)) and presentation.py:174 is typer.echo(json.dumps(payload)); both default ensure_ascii/no-indent). An independent runtime probe over a throwaway HEAD clone with isolated HOME/XDG confirms status --json, doctor --json, and --version outputs byte-identical between HEAD and task state with identical exit codes. The named oracle itself references no diagnostics code, so it would pass under either future state.
- References:
  - tests/test_cli_presentation.py:223
  - src/harpia/adapters/cli/shared/presentation.py:167
  - src/harpia/adapters/cli/commands/diagnostics.py:27
- Violated criterion: OBJ-002 'a helper keeping --json paths byte-identical' and acceptance criterion 'No existing command output changes; --json, exit codes, and --version are byte-identical' — evidence-strength gap (a test asserting an implementation detail while missing the promised result), not an observed behavior defect.
- Detail: Behavior is currently correct: I verified byte-identity both statically and with a runtime probe against a throwaway clone of HEAD in an isolated workspace. The finding is about the oracle, not the implementation: the test's name and purpose promise cross-path byte identity but assert only self-consistency of emit_json. Under review-contract reasoning this is a missing invariant rather than a defect; it is filed because card 002 will rely on this helper to keep --json stable and the current test would not catch the most likely drift source (a future edit to diagnostics.py).
- Potential solution: Extend the test to observe the real diagnostics emission for the same payload (for example run diagnostics._run with a monkeypatched typer.echo and compare its emitted string with emit_json's output for an equivalent payload), so byte-identity is asserted across both actual call sites instead of within the helper.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 241.05807299974913
- Token usage: input: 2079; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.03, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.85; probabilities: conflict=0.01, outside=0.07, unclear=0.0, within=0.92
  - reachability: choice=reachable; dominant_probability=0.67; margin=0.42; probabilities: evidence_missing=0.25, reachable=0.67, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.71; margin=0.54; probabilities: defensive_only=0.12, overengineering=0.0, proportionate=0.71, scope_expansion=0.17, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.88; probabilities: aligned=0.93, mismatch=0.05, missing=0.02, unclear=0.0

## Finding Informational — REV2-003

- Level: Informational
- Position: 2
- Summary: One legacy-shape test double carrying the removed HarnessSettings.name attribute remains at tests/test_flexible_stack_phase2.py:127, the same masking pattern the amendment removed from tests/test_agent_selective_materialization.py.
- Cause: The amendment's double-cleanup scope named only tests/test_agent_selective_materialization.py (5 sites); tests/test_flexible_stack_phase2.py was outside the amendment's permitted files, so its SimpleNamespace(harness=SimpleNamespace(name=...)) double was left unchanged.
- Impact: No current masking: grep confirms zero harness.name reads remain in src/. But the double keeps a schema-invalid global-config shape in play and would again hide a removed-field failure mode if future code reads global harness fields, which is exactly how the two latent defects this amendment fixed were originally masked.
- Evidence: grep over src/ for harness.name returns no matches (both call sites now use selected_project_harness per harness_selection.py:107); HarnessSettings at src/harpia/config/global_config.py:91 declares only detected/compatible/registered/model_preferences; tests/test_flexible_stack_phase2.py:127 still builds the name-bearing double while the five sites in tests/test_agent_selective_materialization.py were cleaned (e.g. line 135).
- References:
  - tests/test_flexible_stack_phase2.py:127
  - tests/test_agent_selective_materialization.py:135
  - src/harpia/config/global_config.py:91
  - src/harpia/engine/use_cases/harness_selection.py:107
- Violated criterion: Amendment 2026-12-21 'Exact work to implement' item 2 intent (remediate legacy-shape doubles that mask the real-config failure mode); no active acceptance criterion is breached and the amendment text itself scoped doubles to test_agent_selective_materialization.py, so this is residual hygiene, not scope non-compliance.
- Detail: The implementer complied with the amendment's letter: the surviving double lives in a file outside the permitted list and could not be touched. Recorded so the residual pattern is not forgotten during the next card that touches test fixtures. The double currently masks nothing because no production code reads global_config.harness.name anymore; its name attribute is dead weight. Note the same file's project metadata fixture (harnesses: [OpenCode]) is consistent with the shared selected_project_harness contract, so behavior there is unaffected.
- Potential solution: In a follow-up change outside this frozen task, drop the name attribute from the double at tests/test_flexible_stack_phase2.py:127 or replace the double with the real schema-v1 global-config shape used by the new tests/test_list_agents.py and tests/test_materialize_agent.py fixtures.

### System One evidence

- Status: alert_detected
- Disposition: flagged
- Triage: needs_attention
- Alerts:
  - SCOPE_CLAIM_INCONSISTENCY (scope_relation): The claim may be outside the task scope.
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 255.29799100013406
- Token usage: input: 2080; output: 275
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.82; margin=0.7; probabilities: aligned=0.82, inconsistent=0.04, insufficient=0.12, unclear=0.02
  - scope_relation: choice=outside; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.99, unclear=0.0, within=0.01
  - reachability: choice=evidence_missing; dominant_probability=0.44; margin=0.1; probabilities: evidence_missing=0.44, reachable=0.34, unclear=0.14, unreachable=0.08
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.42; margin=0.0; probabilities: defensive_only=0.14, overengineering=0.01, proportionate=0.42, scope_expansion=0.42, unclear=0.01
  - criterion_relation: choice=mismatch; dominant_probability=0.43; margin=0.12; probabilities: aligned=0.31, mismatch=0.43, missing=0.24, unclear=0.02
