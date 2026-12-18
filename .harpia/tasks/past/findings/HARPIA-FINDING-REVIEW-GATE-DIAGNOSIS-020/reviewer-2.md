---
participant_id: reviewer-2
task_id: HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 0d5e61e5fabfae4996fe3724ead7b76e26cb622c5b66650dfb90bb7a9238c743
findings:
- id: REV2-020-001
  level: Medium
  position: 0
  summary: Malformed partial responses can persist an alert report that resume rejects
  cause: The review engine preserves valid dimensions and can classify a result as alert_detected even when _review_response marks other dimensions malformed, adding ollaya_malformed_response. The report parser now rejects alert_detected whenever any diagnostic is not one of the two budget diagnostics.
  impact: A participant submission can write a report that cannot be parsed by parse_report_front_matter or resumed, so the accepted alert and its report metadata become unavailable after a malformed/insufficient provider response.
  potential_solution: 'Make the generated report/parser coherence contract agree: either classify any malformed-diagnostic result as human_review_required unless the approved policy explicitly permits alert preservation, or allow the provider-neutral malformed diagnostic in alert_detected reports and add a focused round-trip test proving participant creation followed by front-matter parsing/resume. Preserve the alert evidence if the approved alert-wins policy requires it.'
  references:
  - src/harpia/engine/use_cases/review_findings.py:301-337
  - src/harpia/engine/use_cases/review_findings.py:353-398
  - src/harpia/engine/use_cases/review_findings.py:473-484
  - src/harpia/tasks/review_report.py:569-581
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 0d5e61e5fabfae4996fe3724ead7b76e26cb622c5b66650dfb90bb7a9238c743

## Finding Medium — REV2-020-001

- Level: Medium
- Position: 0
- Summary: Malformed partial responses can persist an alert report that resume rejects
- Cause: The review engine preserves valid dimensions and can classify a result as alert_detected even when _review_response marks other dimensions malformed, adding ollaya_malformed_response. The report parser now rejects alert_detected whenever any diagnostic is not one of the two budget diagnostics.
- Impact: A participant submission can write a report that cannot be parsed by parse_report_front_matter or resumed, so the accepted alert and its report metadata become unavailable after a malformed/insufficient provider response.
- Evidence: A supplemental isolated probe supplied two valid dimensions including a strong scope alert and three missing dimensions. It produced status alert_detected, the SCOPE_CLAIM_INCONSISTENCY alert, and ollaya_malformed_response; the parser coherence condition rejects that generated combination. This directly exercises the partial-response path rather than a provider happy path.
- References:
  - src/harpia/engine/use_cases/review_findings.py:301-337
  - src/harpia/engine/use_cases/review_findings.py:353-398
  - src/harpia/engine/use_cases/review_findings.py:473-484
  - src/harpia/tasks/review_report.py:569-581
- Violated criterion: Existing persisted reports remain parseable, and newly allowed informational diagnostics have explicit coherence validation; malformed/insufficient responses must be handled without breaking the persisted review result.
- Detail: The changed response parser deliberately returns the valid subset plus a malformed flag instead of discarding all evidence. _review_one converts that flag to ollaya_malformed_response, while _result_for independently applies the approved strong-alert rule and can return alert_detected from the valid subset. Participant report construction serializes both the alert and diagnostic. On read, _parse_system_one_review requires alert_detected to have diagnostics only from _INFORMATIONAL_DIAGNOSTICS, which excludes ollaya_malformed_response. Therefore the engine can create a report whose own front matter fails the parser used by participant retry validation and resume_findings. The supplemental probe in /tmp/opencode/HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020/probe.py observed exactly the alert-plus-malformed combination and the rejection condition. This is especially relevant because the task explicitly calls for malformed/insufficient response coverage and preserving confident alerts alongside human-review evidence.
- Potential solution: Make the generated report/parser coherence contract agree: either classify any malformed-diagnostic result as human_review_required unless the approved policy explicitly permits alert preservation, or allow the provider-neutral malformed diagnostic in alert_detected reports and add a focused round-trip test proving participant creation followed by front-matter parsing/resume. Preserve the alert evidence if the approved alert-wins policy requires it.
- positions: ["src/harpia/engine/use_cases/review_findings.py:477-479","src/harpia/tasks/review_report.py:578-581"]

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 6469.982893991983
- Token usage: input: 2110; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.81; probabilities: aligned=0.88, inconsistent=0.04, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.77; margin=0.58; probabilities: evidence_missing=0.19, reachable=0.77, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0
