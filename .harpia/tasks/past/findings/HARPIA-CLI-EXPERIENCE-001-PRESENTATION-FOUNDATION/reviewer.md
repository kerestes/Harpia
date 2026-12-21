---
participant_id: reviewer
task_id: HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_f5403fed299f491ebe25c7ed885f2321
submission_sha256: c7c325bbb84d4bbd3f620ed2d09051226f00d04c9e45e66cf90c9a726037344e
findings:
- id: REVIEWER-001-emit-json-evidence-chain
  level: Informational
  position: 0
  summary: The emit_json byte-identity test asserts only helper self-consistency, not equality with the live diagnostics --json emission path its name claims.
  cause: tests/test_cli_presentation.py:223-232 captures emit_json output through a monkeypatched typer.echo and compares it with json.dumps(payload); it never exercises, imports, or references the diagnostics --json emission at src/harpia/adapters/cli/commands/diagnostics.py:27, so the test cannot detect a future divergence of that path.
  impact: The byte-identity guarantee currently holds (diagnostics.py:27 emits typer.echo(json.dumps(result)), exactly what emit_json does), but it is evidenced by code inspection and the architect's invariance probe, not by the test itself; if diagnostics.py later changed its serialization form, this test would still pass while the named property broke.
  potential_solution: Rename the test to state the asserted property (e.g., test_emit_json_matches_default_json_dumps_form) or strengthen it to bind to the diagnostics emission by asserting emit_json output equals the exact serialization used in diagnostics._run (for example by importing and replaying that call form or extracting a shared constant), so a future divergence in either location fails a test.
  references:
  - tests/test_cli_presentation.py:223
  - tests/test_cli_presentation.py:231
  - src/harpia/adapters/cli/commands/diagnostics.py:27
  - src/harpia/adapters/cli/shared/presentation.py:167
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REVIEWER-002-residual-legacy-name-doubles
  level: Informational
  position: 1
  summary: Six legacy harness=SimpleNamespace(name=...) global-config doubles remain in two test files outside the amendment's permitted list, preserving the masking pattern the amendment remediated elsewhere.
  cause: 'The amendment scoped legacy-double removal to tests/test_agent_selective_materialization.py (5 sites removed there) and its permitted file list did not include tests/test_agent_materialization.py (5 sites: lines 1227-1228, 1277-1278, 1339-1340, 1395-1396, 1494-1495) or tests/test_flexible_stack_phase2.py (line 127); those files still attach a vestigial ''name'' attribute to the SimpleNamespace standing in for GlobalConfig.harness.'
  impact: 'No runtime effect today: grep over src/ finds zero reads of harness.name after the remediation, and an independent probe confirmed HarnessSettings (real schema) has no ''name'' field and the old call form raises AttributeError. However, these doubles would mask a future reintroduction of a global_config.harness.name read on the implement_stack path — the exact failure mode this amendment fixed in list_agents.py/materialize_agent.py — letting such a defect pass the suite while breaking against the real schema.'
  potential_solution: In a follow-up change authorized for these test files, remove the vestigial 'name' attribute from the six SimpleNamespace doubles (or replace them with real GlobalConfig.model_validate fixtures matching the schema-v1 shape used in tests/test_list_agents.py) so the harness double can no longer mask a reintroduced HarnessSettings.name read on the implement_stack path.
  references:
  - tests/test_agent_materialization.py:1227
  - tests/test_agent_materialization.py:1494
  - tests/test_flexible_stack_phase2.py:127
  - src/harpia/engine/use_cases/harness_selection.py:107
  - src/harpia/config/global_config.py:91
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

- Participant (declared): reviewer
- Task: HARPIA-CLI-EXPERIENCE-001-PRESENTATION-FOUNDATION
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_f5403fed299f491ebe25c7ed885f2321
- Submission SHA-256: c7c325bbb84d4bbd3f620ed2d09051226f00d04c9e45e66cf90c9a726037344e

## Finding Informational — REVIEWER-001-emit-json-evidence-chain

- Level: Informational
- Position: 0
- Summary: The emit_json byte-identity test asserts only helper self-consistency, not equality with the live diagnostics --json emission path its name claims.
- Cause: tests/test_cli_presentation.py:223-232 captures emit_json output through a monkeypatched typer.echo and compares it with json.dumps(payload); it never exercises, imports, or references the diagnostics --json emission at src/harpia/adapters/cli/commands/diagnostics.py:27, so the test cannot detect a future divergence of that path.
- Impact: The byte-identity guarantee currently holds (diagnostics.py:27 emits typer.echo(json.dumps(result)), exactly what emit_json does), but it is evidenced by code inspection and the architect's invariance probe, not by the test itself; if diagnostics.py later changed its serialization form, this test would still pass while the named property broke.
- Evidence: tests/test_cli_presentation.py:223-232 asserts captured[0] == json.dumps(payload) and the ensure_ascii rendering of 'café'; src/harpia/adapters/cli/commands/diagnostics.py:27 uses typer.echo(json.dumps(result)); independent supplemental probe in /tmp/opencode/HARPIA-CLI-EXPERIENCE-001/probe.py confirmed emit_json output is byte-identical to the diagnostics call form today (11/11 probes passed).
- References:
  - tests/test_cli_presentation.py:223
  - tests/test_cli_presentation.py:231
  - src/harpia/adapters/cli/commands/diagnostics.py:27
  - src/harpia/adapters/cli/shared/presentation.py:167
- Violated criterion: Acceptance criterion 'No existing command output changes; --json, exit codes, and --version are byte-identical' — evidence-chain strength for the '--json path stays byte-identical' helper claim (Scope/OBJ-002 'a helper keeping --json paths byte-identical').
- Detail: The criterion itself is satisfied on the current diff: no command module imports the new presentation module (grep over src/harpia/adapters/cli shows only coordination_presenter imports in commands), no command file changed, and the architect's invariance probe recorded byte-identical status/doctor --json output and identical exit codes and --version string versus the HEAD baseline. emit_json (presentation.py:167-174) is exactly typer.echo(json.dumps(payload)) with default serialization, matching diagnostics.py:27 verbatim. The finding concerns only the test's evidentiary claim: its name 'test_emit_json_is_byte_identical_to_diagnostics_json_path' describes a cross-module property, while the assertions bind only emit_json to json.dumps default form. A reader relying on the test name alone would overestimate what the suite proves. No behavior defect exists; this is a test-honesty/naming note so the record distinguishes what the test proves (helper form stability) from what the architect probe proves (actual command-output invariance).
- Potential solution: Rename the test to state the asserted property (e.g., test_emit_json_matches_default_json_dumps_form) or strengthen it to bind to the diagnostics emission by asserting emit_json output equals the exact serialization used in diagnostics._run (for example by importing and replaying that call form or extracting a shared constant), so a future divergence in either location fails a test.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 328.36203699980615
- Token usage: input: 2332; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.91; margin=0.83; probabilities: conflict=0.01, outside=0.08, unclear=0.0, within=0.91
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.63; probabilities: evidence_missing=0.13, reachable=0.76, unclear=0.04, unreachable=0.07
  - solution_proportionality: choice=proportionate; dominant_probability=0.81; margin=0.69; probabilities: defensive_only=0.05, overengineering=0.02, proportionate=0.81, scope_expansion=0.12, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.84; margin=0.7; probabilities: aligned=0.84, mismatch=0.14, missing=0.01, unclear=0.01

## Finding Informational — REVIEWER-002-residual-legacy-name-doubles

- Level: Informational
- Position: 1
- Summary: Six legacy harness=SimpleNamespace(name=...) global-config doubles remain in two test files outside the amendment's permitted list, preserving the masking pattern the amendment remediated elsewhere.
- Cause: The amendment scoped legacy-double removal to tests/test_agent_selective_materialization.py (5 sites removed there) and its permitted file list did not include tests/test_agent_materialization.py (5 sites: lines 1227-1228, 1277-1278, 1339-1340, 1395-1396, 1494-1495) or tests/test_flexible_stack_phase2.py (line 127); those files still attach a vestigial 'name' attribute to the SimpleNamespace standing in for GlobalConfig.harness.
- Impact: No runtime effect today: grep over src/ finds zero reads of harness.name after the remediation, and an independent probe confirmed HarnessSettings (real schema) has no 'name' field and the old call form raises AttributeError. However, these doubles would mask a future reintroduction of a global_config.harness.name read on the implement_stack path — the exact failure mode this amendment fixed in list_agents.py/materialize_agent.py — letting such a defect pass the suite while breaking against the real schema.
- Evidence: tests/test_agent_materialization.py:1227-1231, 1277-1279, 1339-1341, 1395-1397, 1494-1498 and tests/test_flexible_stack_phase2.py:126-129 monkeypatch load_global_config with SimpleNamespace(harness=SimpleNamespace(name=..., model_preferences=...)); HarnessSettings.model_fields are ['compatible', 'detected', 'model_preferences', 'registered'] (probe output); the architect rerun (2040 passed) shows the residual doubles are behaviorally inert on the current code.
- References:
  - tests/test_agent_materialization.py:1227
  - tests/test_agent_materialization.py:1494
  - tests/test_flexible_stack_phase2.py:127
  - src/harpia/engine/use_cases/harness_selection.py:107
  - src/harpia/config/global_config.py:91
- Violated criterion: Amendment 2026-12-21 remediation intent ('existing tests mask this with legacy-shape doubles'; summary 'removal of legacy name-bearing test doubles') — residual pattern outside the authorized permitted-files perimeter.
- Detail: The implementer's perimeter discipline is correct: the amendment's permitted list named only tests/test_agent_selective_materialization.py for legacy-double removal plus the two new regression files, so the six residual sites were properly left untouched; the scoped completion claim ('removed from tests/test_agent_selective_materialization.py (5 sites)') is accurate. This finding records residual risk rather than an implementer deviation. All six sites are load_global_config doubles for implement_stack, which today reads only harness.model_preferences from global config while the harness itself comes from selected_project_harness(config.harnesses) (harness_selection.py:107, ValueError unless exactly one harness) — consistent with bind_skills.py:196 and resolve_reviewer_models.py:111. The vestigial 'name' attribute is ignored at runtime (SimpleNamespace tolerates extras), which is why the suite stays green, but that same tolerance is what masked the HarnessSettings.name defect before this amendment: a double that carries fields the real schema lacks can never fail on a field-read regression. A follow-up task should either drop the attribute or rebuild the doubles from GlobalConfig.model_validate (as tests/test_reviewer_model_resolution.py:17-32 already does) once those files fall within a permitted list.
- Potential solution: In a follow-up change authorized for these test files, remove the vestigial 'name' attribute from the six SimpleNamespace doubles (or replace them with real GlobalConfig.model_validate fixtures matching the schema-v1 shape used in tests/test_list_agents.py) so the harness double can no longer mask a reintroduced HarnessSettings.name read on the implement_stack path.

### System One evidence

- Status: alert_detected
- Disposition: flagged
- Triage: needs_attention
- Alerts:
  - SCOPE_CLAIM_INCONSISTENCY (scope_relation): The claim may be outside the task scope.
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 301.62044999997306
- Token usage: input: 2623; output: 275
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.78; margin=0.61; probabilities: aligned=0.78, inconsistent=0.17, insufficient=0.04, unclear=0.01
  - scope_relation: choice=outside; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=1.0, unclear=0.0, within=0.0
  - reachability: choice=evidence_missing; dominant_probability=0.44; margin=0.17; probabilities: evidence_missing=0.44, reachable=0.27, unclear=0.17, unreachable=0.12
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.57; margin=0.35; probabilities: defensive_only=0.15, overengineering=0.01, proportionate=0.22, scope_expansion=0.57, unclear=0.05
  - criterion_relation: choice=mismatch; dominant_probability=0.56; margin=0.16; probabilities: aligned=0.03, mismatch=0.56, missing=0.4, unclear=0.01
