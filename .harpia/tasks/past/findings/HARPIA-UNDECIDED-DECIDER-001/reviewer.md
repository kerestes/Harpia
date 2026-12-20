---
participant_id: reviewer
task_id: HARPIA-UNDECIDED-DECIDER-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: e2848a670de6e7fe970bce180a270e28126a2c734c3049fae868c6c0e089e1f5
findings:
- id: rev-001-models-show-lacks-informational-finding
  level: Low
  position: 0
  summary: models show reports the undecided state without the informational finding required by the acceptance criterion for models show, status, and doctor.
  cause: The implementation adds the machine-readable informational finding (code decider_undecided, severity info) only in the diagnostics use case behind status and doctor; show_models adds just a hint string to its decider object and its output contract has no findings channel.
  impact: Consumers parsing models show --json can see the state and remedy hint but no informational finding entry as the signed criterion prescribes; only status and doctor expose the finding. The human-visible state and remedy are still reported, so impact is limited to the reporting shape of one of the three named outputs.
  potential_solution: Either add an informational finding element to the show_models output (for example a findings list containing code decider_undecided with severity info, surfaced by harpia models show --json and rendered in text mode) and extend tests/test_cli_models.py to assert it for models show as well, or record an operator interpretation that the informational-finding requirement applies only to status and doctor and clarify the acceptance criterion wording accordingly. The choice between these is a task-contract decision, not an implementation judgment.
  references:
  - src/harpia/engine/use_cases/model_configuration.py:107-112
  - src/harpia/engine/use_cases/diagnostics.py:194-196
  - tests/test_cli_models.py:94-99
  - src/harpia/adapters/cli/commands/models.py:121
  - .harpia/tasks/current.md:47
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: rev-002-undecided-none-distinction-residual-surfaces
  level: Informational
  position: 1
  summary: The undecided/none distinction required between unavailable states is observable at the factory and CLI but is deliberately collapsed in two secondary diagnostics surfaces.
  cause: 'Two pre-existing shared code paths were reused for the new state: the DeciderSettings validator rejects non-null values with the ''none''-worded message ''disabled decider requires null endpoint_url, model, and auth_reference'' for both providers, and review_findings._diagnostic maps every DecisionUnavailableError to the single code ''decider_unavailable''.'
  impact: 'No confirmed criterion violation: the factory raises distinct sanitized messages for undecided versus none versus transport failures, and CLI outputs show the provider value explicitly. However, a rejected undecided document is labeled ''disabled decider'' and search_past_tasks/review diagnostics cannot tell undecided from none. Future cards 002 (systemone set) and 005 (init questions) that branch on this state may inherit the conflation if they consume these secondary surfaces.'
  potential_solution: 'No correction is required for this task''s criteria. If the operator wants the distinction carried further, the bounded options are: reword the shared validator rejection for provider ''undecided'' (for example ''undecided decider requires null endpoint_url, model, and auth_reference'') in global_config.py, and/or introduce a distinct internal diagnostic code for undecided in review_findings._diagnostic while keeping the external MCP error shape unchanged. Both should be decided explicitly because the second touches a pinned external diagnostics contract.'
  references:
  - src/harpia/config/global_config.py:48-56
  - src/harpia/engine/use_cases/review_findings.py:280-281
  - src/harpia/decider/factory.py:25-28
  - tests/test_mcp_search_past_tasks.py:520
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-UNDECIDED-DECIDER-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: e2848a670de6e7fe970bce180a270e28126a2c734c3049fae868c6c0e089e1f5

## Finding Low — rev-001-models-show-lacks-informational-finding

- Level: Low
- Position: 0
- Summary: models show reports the undecided state without the informational finding required by the acceptance criterion for models show, status, and doctor.
- Cause: The implementation adds the machine-readable informational finding (code decider_undecided, severity info) only in the diagnostics use case behind status and doctor; show_models adds just a hint string to its decider object and its output contract has no findings channel.
- Impact: Consumers parsing models show --json can see the state and remedy hint but no informational finding entry as the signed criterion prescribes; only status and doctor expose the finding. The human-visible state and remedy are still reported, so impact is limited to the reporting shape of one of the three named outputs.
- Evidence: src/harpia/engine/use_cases/model_configuration.py:107-112 builds output['decider'] with only provider/endpoint/model and adds output['decider']['hint'] when provider == 'undecided'; no findings entry is produced anywhere in show_models. src/harpia/engine/use_cases/diagnostics.py:194-196 adds both the hint and _finding(result, 'decider_undecided', 'info', UNDECIDED_HINT) for status/doctor. The focused test deliberately restricts the finding assertion to status and doctor via the gate 'if suffix and args[0] != "models"' at tests/test_cli_models.py:95, so the suite cannot fail on the missing models-show finding. The CLI renderer for models show (src/harpia/adapters/cli/commands/models.py:121) prints only the decider dict and has no findings rendering.
- References:
  - src/harpia/engine/use_cases/model_configuration.py:107-112
  - src/harpia/engine/use_cases/diagnostics.py:194-196
  - tests/test_cli_models.py:94-99
  - src/harpia/adapters/cli/commands/models.py:121
  - .harpia/tasks/current.md:47
- Violated criterion: CLI outputs in models show, status, and doctor identify the state and the future remedy, sanitized, with an informational finding. (.harpia/tasks/current.md:47)
- Detail: The signed acceptance criterion distributes three deliverables over models show, status, and doctor: identify the state, identify the future remedy, sanitized, with an informational finding. The state ('undecided') and the remedy (UNDECIDED_HINT naming the planned harpia systemone set command and saying it is not yet available) are delivered in all three outputs in text and JSON, and the content is sanitized (constant hint; endpoint/model pass through _identifier in diagnostics and _safe/_safe_endpoint in the models CLI). The informational finding, however, exists only in the diagnostics result used by status and doctor (diagnostics.py:196). show_models returns harness/semantics/materialized_drift/reviewers/decider and optional raw fields; there is no findings element, and the models CLI text renderer prints 'System One (read-only): ' plus the decider dict only. The implementer's test consciously encodes this narrower reading: tests/test_cli_models.py:95 asserts the decider_undecided finding only when the command is not models. Against the criterion text as signed, the 'with an informational finding' element is therefore unmet for models show. Severity is Low because the observable state and remedy are present in models show and the finding semantics ('treat pending decision as informational') hold wherever a finding exists; this is a reporting-shape gap on one of three named outputs, not a behavioral failure. If the intended reading is that the informational finding applies only to diagnostics outputs, the criterion text itself needs an operator-clarified restatement, because as written it names all three commands.
- Potential solution: Either add an informational finding element to the show_models output (for example a findings list containing code decider_undecided with severity info, surfaced by harpia models show --json and rendered in text mode) and extend tests/test_cli_models.py to assert it for models show as well, or record an operator interpretation that the informational-finding requirement applies only to status and doctor and clarify the acceptance criterion wording accordingly. The choice between these is a task-contract decision, not an implementation judgment.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 216.25692899942806
- Token usage: input: 2268; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.9; probabilities: aligned=0.94, inconsistent=0.04, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.77; probabilities: evidence_missing=0.08, reachable=0.85, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.66; margin=0.35; probabilities: defensive_only=0.0, overengineering=0.02, proportionate=0.66, scope_expansion=0.31, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.86; margin=0.74; probabilities: aligned=0.86, mismatch=0.12, missing=0.01, unclear=0.01

## Finding Informational — rev-002-undecided-none-distinction-residual-surfaces

- Level: Informational
- Position: 1
- Summary: The undecided/none distinction required between unavailable states is observable at the factory and CLI but is deliberately collapsed in two secondary diagnostics surfaces.
- Cause: Two pre-existing shared code paths were reused for the new state: the DeciderSettings validator rejects non-null values with the 'none'-worded message 'disabled decider requires null endpoint_url, model, and auth_reference' for both providers, and review_findings._diagnostic maps every DecisionUnavailableError to the single code 'decider_unavailable'.
- Impact: No confirmed criterion violation: the factory raises distinct sanitized messages for undecided versus none versus transport failures, and CLI outputs show the provider value explicitly. However, a rejected undecided document is labeled 'disabled decider' and search_past_tasks/review diagnostics cannot tell undecided from none. Future cards 002 (systemone set) and 005 (init questions) that branch on this state may inherit the conflation if they consume these secondary surfaces.
- Evidence: Distinct where required: src/harpia/decider/factory.py:26 raises 'System One provider selection is undecided' versus factory.py:28 'no System One provider is configured', and transport failures surface as separate DecisionFailure categories. Collapsed surfaces: src/harpia/config/global_config.py:52 raises 'disabled decider requires null endpoint_url, model, and auth_reference' for both provider 'none' and 'undecided' (the undecided compute-target check at global_config.py:55-56 is distinct, so only the field-rejection message conflates the states); src/harpia/engine/use_cases/review_findings.py:280-281 returns 'decider_unavailable' for any DecisionUnavailableError, and tests/test_mcp_search_past_tasks.py:520 pins that shared code as an external contract.
- References:
  - src/harpia/config/global_config.py:48-56
  - src/harpia/engine/use_cases/review_findings.py:280-281
  - src/harpia/decider/factory.py:25-28
  - tests/test_mcp_search_past_tasks.py:520
- Violated criterion: None confirmed. Relates to 'No undecided client construction or network request; unavailable is distinguishable from none and from transport failures.' (.harpia/tasks/current.md:46) and to 'Preserve MCP unavailable and pending contracts.' (.harpia/tasks/current.md:48)
- Detail: Criterion 3 requires the unavailable state to be distinguishable from none and from transport failures, and criterion 5 simultaneously requires preserving the existing MCP unavailable/pending contracts. The factory satisfies the distinguishability requirement with distinct sanitized exception messages (factory.py:26 vs 28), and the CLI identifies the state through the explicit provider value plus hint. Two secondary surfaces do not carry the distinction: (1) the shared validation branch for 'none' and 'undecided' reports the field-rejection error as 'disabled decider requires null endpoint_url, model, and auth_reference' (global_config.py:52), wording that names undecided as the disabled/none state; (2) the review/search diagnostics code map collapses all DecisionUnavailableError values to 'decider_unavailable' (review_findings.py:280-281), a code tests/test_mcp_search_past_tasks.py:520 pins as an external contract. Surface (2) is consistent with the preserved-external-contract requirement and with the source card's refinement note that a distinct internal diagnostic need not imply a new MCP error shape, and surface (1) still rejects the document as criterion 1 requires, so neither is reported as a violated criterion. This finding records the residual for the operator and for dependent cards 002 and 005 so the conflation is a known, deliberate boundary rather than an unnoticed one.
- Potential solution: No correction is required for this task's criteria. If the operator wants the distinction carried further, the bounded options are: reword the shared validator rejection for provider 'undecided' (for example 'undecided decider requires null endpoint_url, model, and auth_reference') in global_config.py, and/or introduce a distinct internal diagnostic code for undecided in review_findings._diagnostic while keeping the external MCP error shape unchanged. Both should be decided explicitly because the second touches a pinned external diagnostics contract.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 271.18489800068346
- Token usage: input: 2296; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.93; margin=0.87; probabilities: conflict=0.01, outside=0.06, unclear=0.0, within=0.93
  - reachability: choice=reachable; dominant_probability=0.63; margin=0.38; probabilities: evidence_missing=0.25, reachable=0.63, unclear=0.08, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.69; margin=0.44; probabilities: defensive_only=0.03, overengineering=0.03, proportionate=0.69, scope_expansion=0.25, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.91; margin=0.84; probabilities: aligned=0.91, mismatch=0.07, missing=0.01, unclear=0.01
