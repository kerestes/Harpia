---
participant_id: reviewer
task_id: HARPIA-CLI-DIAGNOSTICS-007
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: 4f4b961625a0fd588e15f6f9b13373dc2182757fcc4f2b4f35f03cd38d7b08ae
findings:
- id: diagnostics-identifier-sanitization-gap
  level: Medium
  position: 0
  summary: URL-shaped model identifiers with non-HTTP(S) schemes leak embedded credentials into status/doctor output
  cause: The `_identifier` sanitizer only treats values starting with http:// or https:// as URL-shaped and returns every other value unchanged, while the shared model-identifier validators accept any scheme; credentials embedded in non-HTTP(S) URL-shaped identifiers therefore reach output raw.
  impact: harpia status and harpia doctor JSON and text output can contain raw credential values from global harness model_preferences, decider model, and reviewer slot models, violating the declared no-credential-values output contract.
  potential_solution: 'Broaden URL-shaped detection in _identifier beyond the http/https prefix: treat any value with a scheme:// segment or userinfo@host structure as URL-shaped and strip userinfo/query/fragment (degrading to [redacted] on parse failure), while leaving non-URL-shaped opaque identifiers unchanged; extend tests/test_diagnostics.py::test_url_identifiers_redact_credentials with a non-HTTP(S) scheme case (e.g. ftp://user:secret@example.com/model) and a protocol-relative case asserting no credential substring reaches the result.'
  references:
  - src/harpia/engine/use_cases/diagnostics.py:36
  - src/harpia/engine/use_cases/diagnostics.py:127
  - src/harpia/engine/use_cases/diagnostics.py:203
  - src/harpia/config/global_config.py:92
  - tests/test_diagnostics.py:112
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: diagnostics-missing-state-test-oracles
  level: Low
  position: 1
  summary: Criterion-enumerated missing-marker scenario and parts of the doctor exit-status/remedy contract have no test oracle
  cause: The new tests assert engine states and one CLI exit path (missing global config) but never assert the missing-marker/absent-project classification, the missing-index side of the missing-versus-unavailable distinction, the per-finding remedy, or the doctor exit code for invalid marker and unavailable index.
  impact: Criterion-listed behavior could regress (for example project_invalid or index_unavailable severity downgraded to warning, absent project misclassified, or the remedy field dropped) without any repository test failing, so the recorded full-suite pass would not detect it.
  potential_solution: 'Add assertions in tests/test_diagnostics.py and tests/test_cli_diagnostics.py covering: absent-project classification (state ''absent'', project_absent info finding, doctor exit 0 with valid config and no index), index state ''missing'' with the index_missing info finding asserted alongside the existing unavailable case, project_invalid severity ''error'' with doctor exit 1 through the CLI entrypoint, index_unavailable doctor exit 1 through the CLI entrypoint, and a non-empty remedy on every emitted finding.'
  references:
  - tests/test_diagnostics.py:81
  - tests/test_diagnostics.py:121
  - tests/test_cli_diagnostics.py:14
  - .harpia/tasks/current.md:51
  - .harpia/tasks/current.md:54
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
- Task: HARPIA-CLI-DIAGNOSTICS-007
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: 4f4b961625a0fd588e15f6f9b13373dc2182757fcc4f2b4f35f03cd38d7b08ae

## Finding Medium — diagnostics-identifier-sanitization-gap

- Level: Medium
- Position: 0
- Summary: URL-shaped model identifiers with non-HTTP(S) schemes leak embedded credentials into status/doctor output
- Cause: The `_identifier` sanitizer only treats values starting with http:// or https:// as URL-shaped and returns every other value unchanged, while the shared model-identifier validators accept any scheme; credentials embedded in non-HTTP(S) URL-shaped identifiers therefore reach output raw.
- Impact: harpia status and harpia doctor JSON and text output can contain raw credential values from global harness model_preferences, decider model, and reviewer slot models, violating the declared no-credential-values output contract.
- Evidence: Supplemental probe on a disposable copy in /tmp/opencode/HARPIA-CLI-DIAGNOSTICS-007/probe (isolated HOME/XDG roots, probe1.py): configuring model_preferences ['ftp://user:secret@example.com/model'] and running `status --json` returned the identifier verbatim in global_config.harness.model_preferences (probe printed 'A secret leaked: True'); the same identifier as a project agent declaration appeared verbatim in reviewers.slots[].model and materialized slots ('A2 secret leaked: True'). The repository test tests/test_diagnostics.py:112 exercises only an https:// identifier, so the suite cannot detect this leak.
- References:
  - src/harpia/engine/use_cases/diagnostics.py:36
  - src/harpia/engine/use_cases/diagnostics.py:127
  - src/harpia/engine/use_cases/diagnostics.py:203
  - src/harpia/config/global_config.py:92
  - tests/test_diagnostics.py:112
- Violated criterion: Acceptance: 'Text and JSON report corresponding sanitized information; no credential values or unsanitized exception text. Validate URL-shaped identifiers carefully, retaining existing opaque identifier semantics.'
- Detail: src/harpia/engine/use_cases/diagnostics.py:32-58 defines _identifier, whose line 36 early-returns any value not starting with http:// or https:// untouched. The sanitized fields are harness model_preferences (line 127), decider endpoint_url and model (lines 133-135), and reviewer slot model/materialized_model (lines 203-204). The upstream validators impose no scheme restriction: HarnessSettings.validate_model_preferences (src/harpia/config/global_config.py:92-104) and AgentModelDeclaration.validate_identifier (src/harpia/config/project_config.py:113-121) reject only empty, whitespace, and control-character values, so identifiers like 'ftp://user:secret@example.com/model', protocol-relative '//user:secret@example.com/path', or scp-like 'user:secret@example.com:repo' load successfully and are echoed raw into both the --json payload and the text rendering. The criterion explicitly anticipates URL-shaped identifiers ('Validate URL-shaped identifiers carefully') and forbids credential values in output; the delivered check covers only two of many URL schemes, and the probes demonstrate actual credential disclosure. The HTTP(S) handling itself is sound (userinfo, path, query and fragment redacted; parse failures degrade to [redacted]; genuinely opaque identifiers such as provider/model#opaque are correctly retained), so this is one incomplete validation branch rather than a flawed sanitization design. All affected fields share one cause and one remedy, so they are reported as a single finding.
- Potential solution: Broaden URL-shaped detection in _identifier beyond the http/https prefix: treat any value with a scheme:// segment or userinfo@host structure as URL-shaped and strip userinfo/query/fragment (degrading to [redacted] on parse failure), while leaving non-URL-shaped opaque identifiers unchanged; extend tests/test_diagnostics.py::test_url_identifiers_redact_credentials with a non-HTTP(S) scheme case (e.g. ftp://user:secret@example.com/model) and a protocol-relative case asserting no credential substring reaches the result.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 505.34370899549685
- Token usage: input: 2286; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, inconsistent=0.01, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.72; probabilities: evidence_missing=0.12, reachable=0.84, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.94; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.96, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=1.0; margin=1.0; probabilities: aligned=1.0, mismatch=0.0, missing=0.0, unclear=0.0

## Finding Low — diagnostics-missing-state-test-oracles

- Level: Low
- Position: 1
- Summary: Criterion-enumerated missing-marker scenario and parts of the doctor exit-status/remedy contract have no test oracle
- Cause: The new tests assert engine states and one CLI exit path (missing global config) but never assert the missing-marker/absent-project classification, the missing-index side of the missing-versus-unavailable distinction, the per-finding remedy, or the doctor exit code for invalid marker and unavailable index.
- Impact: Criterion-listed behavior could regress (for example project_invalid or index_unavailable severity downgraded to warning, absent project misclassified, or the remedy field dropped) without any repository test failing, so the recorded full-suite pass would not detect it.
- Evidence: tests/test_diagnostics.py:81-90 asserts project state 'invalid' but not the project_invalid finding severity or a CLI exit code; tests/test_diagnostics.py:121-131 asserts only the unavailable side of 'Missing index is distinct from missing' and not the 'missing' state or index_missing finding; tests/test_cli_diagnostics.py:14-25 is the only CLI exit-code oracle and covers missing global config only; no test references project_absent, index_missing, or any remedy string. Supplemental probes (probe2.py in /tmp/opencode/HARPIA-CLI-DIAGNOSTICS-007/probe) confirm the delivered behavior itself is correct (absent project plus missing index: doctor exit 0 with info findings and not_checked project-dependent states; invalid nearest marker: doctor exit 1 with project_invalid error), so this is an evidence gap, not a behavior defect.
- References:
  - tests/test_diagnostics.py:81
  - tests/test_diagnostics.py:121
  - tests/test_cli_diagnostics.py:14
  - .harpia/tasks/current.md:51
  - .harpia/tasks/current.md:54
- Violated criterion: Acceptance: 'Healthy, missing, invalid, unavailable and partial states produce correct classifications, documented remedies and requested exit status; ...' and 'Test family scope, matched/moved/stale/duplicate/pending, edge/family divergence, absent/model-less/unparseable reviewer evidence, invalid/missing config and marker, and nonexistent directory. Do not misrepresent unchecked state as healthy.'
- Detail: Tracing criterion to oracle: the 'missing marker' scenario named in the acceptance test list has no assertion anywhere; a missing nearest marker maps to the project 'absent' path (src/harpia/engine/use_cases/diagnostics.py:142-150), which runs incidentally inside test_missing_global_config_is_informative_for_status_and_fails_doctor but is never asserted there. The 'missing' side of the explicit requirement 'Missing index is distinct from unavailable' is likewise unasserted: only the unavailable state is checked. The exit-status requirement is verified for only one of the three doctor failure classes (missing global config, tests/test_cli_diagnostics.py:20-24): invalid marker and unavailable index are listed as exit-1 conditions in the task, but the marker chain has no severity or exit-code oracle at all (tests/test_diagnostics.py:81-90 asserts only state values), and the index chain stops at severity 'error' (tests/test_diagnostics.py:128-131) without exercising the CLI exit rule. The objective promises 'a remedy per finding' and criterion 1 requires 'documented remedies', yet no test asserts the remedy field exists or is non-empty. My supplemental probes confirm current behavior is correct on all of these paths, so the weakest link in the criterion-evidence chain is the missing oracle, not the implementation.
- Potential solution: Add assertions in tests/test_diagnostics.py and tests/test_cli_diagnostics.py covering: absent-project classification (state 'absent', project_absent info finding, doctor exit 0 with valid config and no index), index state 'missing' with the index_missing info finding asserted alongside the existing unavailable case, project_invalid severity 'error' with doctor exit 1 through the CLI entrypoint, index_unavailable doctor exit 1 through the CLI entrypoint, and a non-empty remedy on every emitted finding.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 645.8052390080411
- Token usage: input: 2286; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.74; margin=0.54; probabilities: aligned=0.74, inconsistent=0.04, insufficient=0.2, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.95; margin=0.91; probabilities: conflict=0.01, outside=0.04, unclear=0.0, within=0.95
  - reachability: choice=reachable; dominant_probability=0.47; margin=0.02; probabilities: evidence_missing=0.45, reachable=0.47, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=proportionate; dominant_probability=0.89; margin=0.83; probabilities: defensive_only=0.05, overengineering=0.0, proportionate=0.89, scope_expansion=0.06, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, mismatch=0.02, missing=0.02, unclear=0.0
