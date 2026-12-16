---
participant_id: qa-regression-reviewer
task_id: HARPIA-CLI-DIAGNOSTICS-007
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: f8ff7eff03308c9c3c204755a49e0ae8add897f4fd44ba502197dd66c21e4d35
findings:
- id: HARPIA-CLI-DIAGNOSTICS-007-QA-001
  level: Medium
  position: 0
  summary: A valid symlinked global configuration is misclassified as invalid
  cause: Diagnostics reuses the mutation-oriented global configuration reader, which rejects final symlinks, rather than preserving the shared loader's accepted read semantics.
  impact: Doctor exits 1 and omits usable settings and reviewer checks for installations whose shared global loader successfully reads a symlinked configuration.
  potential_solution: Use a bounded nonblocking diagnostic reader that preserves the shared loader's final-symlink semantics for regular targets, or obtain an explicit contract decision; add an isolated end-to-end symlink regression.
  references:
  - src/harpia/engine/use_cases/diagnostics.py:102
  - src/harpia/engine/use_cases/model_configuration.py:47
  - .harpia/context/current_state.md:45
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: HARPIA-CLI-DIAGNOSTICS-007-QA-002
  level: Low
  position: 1
  summary: No-network evidence covers only the dependency-absent branch
  cause: The test forbidding socket connect invokes diagnostics with no global config and no project, so reviewer and family reconciliation branches never execute.
  impact: The required evidence cannot detect provider or network calls introduced in the healthy configured project paths, despite those being central to the new aggregation.
  potential_solution: Exercise status and doctor with valid isolated config, local project, index and reviewer evidence while forbidding network and provider boundaries; assert successful output and unchanged fixtures.
  references:
  - tests/test_cli_diagnostics.py:37
  - tests/test_cli_diagnostics.py:47
  - src/harpia/engine/use_cases/diagnostics.py:186
  - src/harpia/engine/use_cases/diagnostics.py:220
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: HARPIA-CLI-DIAGNOSTICS-007-QA-003
  level: Low
  position: 2
  summary: Preservation inventory is not extended for the two new CLI routes
  cause: The existing root and command help inventory was left unchanged when status and doctor were registered.
  impact: The mandated route and help inventory will not catch disappearance of either route or its directory and JSON options, even though separate functional tests exercise current invocations.
  potential_solution: Extend the existing inventory assertions for both root entries and each command's help and --directory/--json options without weakening existing checks.
  references:
  - tests/test_cli.py:47
  - tests/test_cli.py:77
  - tests/test_cli_diagnostics.py:14
  - .harpia/context/cli_mcp_adapter_evolution.md:128
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-CLI-DIAGNOSTICS-007
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: f8ff7eff03308c9c3c204755a49e0ae8add897f4fd44ba502197dd66c21e4d35

## Finding Medium — HARPIA-CLI-DIAGNOSTICS-007-QA-001

- Level: Medium
- Position: 0
- Summary: A valid symlinked global configuration is misclassified as invalid
- Cause: Diagnostics reuses the mutation-oriented global configuration reader, which rejects final symlinks, rather than preserving the shared loader's accepted read semantics.
- Impact: Doctor exits 1 and omits usable settings and reviewer checks for installations whose shared global loader successfully reads a symlinked configuration.
- Evidence: A supplemental isolated test created a valid synthetic configuration and made config.yml a symlink to it. load_global_config() returned harness Codex, while diagnostics(..., doctor=True) returned global_config.state invalid and an error-severity global_config_invalid finding.
- References:
  - src/harpia/engine/use_cases/diagnostics.py:102
  - src/harpia/engine/use_cases/model_configuration.py:47
  - .harpia/context/current_state.md:45
- Violated criterion: Healthy and invalid states produce correct classifications; preserve existing shared global loader semantics while avoiding blocking on unsafe special files.
- Detail: The shared loader supports a final symlink to a regular config file. _read_global instead opens with O_NOFOLLOW, which returns an OSError for that valid setup; diagnostics treats the error as invalid. Consequently doctor reports a broken configuration despite the application consuming it successfully. Existing diagnostics tests exercise regular files and a FIFO, not a final symlink.
- Potential solution: Use a bounded nonblocking diagnostic reader that preserves the shared loader's final-symlink semantics for regular targets, or obtain an explicit contract decision; add an isolated end-to-end symlink regression.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 277.92446200328413
- Token usage: input: 1496; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.97; margin=0.95; probabilities: aligned=0.97, inconsistent=0.01, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.81; margin=0.66; probabilities: evidence_missing=0.15, reachable=0.81, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.89; margin=0.84; probabilities: defensive_only=0.01, overengineering=0.05, proportionate=0.89, scope_expansion=0.05, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0

## Finding Low — HARPIA-CLI-DIAGNOSTICS-007-QA-002

- Level: Low
- Position: 1
- Summary: No-network evidence covers only the dependency-absent branch
- Cause: The test forbidding socket connect invokes diagnostics with no global config and no project, so reviewer and family reconciliation branches never execute.
- Impact: The required evidence cannot detect provider or network calls introduced in the healthy configured project paths, despite those being central to the new aggregation.
- Evidence: test_text_and_json_correspond_and_network_is_not_used creates only empty isolated roots before invoking both commands; diagnostics calls reviewer resolution only with a valid local and config and reconciliation only with a valid local.
- References:
  - tests/test_cli_diagnostics.py:37
  - tests/test_cli_diagnostics.py:47
  - src/harpia/engine/use_cases/diagnostics.py:186
  - src/harpia/engine/use_cases/diagnostics.py:220
- Violated criterion: Verify no network/provider calls, no registration/healing or mutations, with isolated HOME/XDG/temp roots.
- Detail: The current monkeypatch meaningfully checks the missing-config and absent-project path, but the name and general acceptance claim overstate its reach. The matched family and drift tests have configured fixtures but do not guard socket or provider access. This is a coverage limitation, not a claim that a real network call was observed.
- Potential solution: Exercise status and doctor with valid isolated config, local project, index and reviewer evidence while forbidding network and provider boundaries; assert successful output and unchanged fixtures.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 260.6311769923195
- Token usage: input: 1455; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.82; margin=0.68; probabilities: aligned=0.82, inconsistent=0.04, insufficient=0.14, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.01, outside=0.03, unclear=0.0, within=0.96
  - reachability: choice=evidence_missing; dominant_probability=0.55; margin=0.33; probabilities: evidence_missing=0.55, reachable=0.2, unclear=0.03, unreachable=0.22
  - solution_proportionality: choice=proportionate; dominant_probability=0.91; margin=0.86; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.91, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Low — HARPIA-CLI-DIAGNOSTICS-007-QA-003

- Level: Low
- Position: 2
- Summary: Preservation inventory is not extended for the two new CLI routes
- Cause: The existing root and command help inventory was left unchanged when status and doctor were registered.
- Impact: The mandated route and help inventory will not catch disappearance of either route or its directory and JSON options, even though separate functional tests exercise current invocations.
- Evidence: The existing CLI inventory lists reconcile and models commands and their help routes but contains no status or doctor checks; the new tests invoke the commands but do not check their help or root inventory.
- References:
  - tests/test_cli.py:47
  - tests/test_cli.py:77
  - tests/test_cli_diagnostics.py:14
  - .harpia/context/cli_mcp_adapter_evolution.md:128
- Violated criterion: Existing CLI inventory contracts remain unchanged apart from the two new CLI routes; payload cards extend the preservation inventories for their deltas.
- Detail: The context explicitly requires root/group/command help and option name inventory extension for payload deltas. Existing functional tests offer some route protection, so the gap is specifically the missing root/help/option inventory rather than absence of any functional tests.
- Potential solution: Extend the existing inventory assertions for both root entries and each command's help and --directory/--json options without weakening existing checks.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 272.5161359994672
- Token usage: input: 1390; output: 272
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.63; margin=0.35; probabilities: aligned=0.63, inconsistent=0.06, insufficient=0.28, unclear=0.03
  - scope_relation: choice=within; dominant_probability=0.87; margin=0.78; probabilities: conflict=0.03, outside=0.09, unclear=0.01, within=0.87
  - reachability: choice=evidence_missing; dominant_probability=0.47; margin=0.02; probabilities: evidence_missing=0.47, reachable=0.45, unclear=0.04, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.87; margin=0.77; probabilities: defensive_only=0.03, overengineering=0.0, proportionate=0.87, scope_expansion=0.1, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.7; margin=0.5; probabilities: aligned=0.7, mismatch=0.2, missing=0.09, unclear=0.01
