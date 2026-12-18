---
participant_id: security-reviewer
task_id: HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 4a80d0f66d23d563e93262888290ee22b1570b934dba590b206f7c06ebb25f45
findings:
- id: SEC-020-REPORT-001
  level: Medium
  position: 0
  summary: Malformed-provider diagnostics can make a newly persisted alert report unreadable
  cause: The engine preserves alert_detected when a response has a strong alert in one dimension even if another dimension is malformed, but the report parser rejects alert_detected reports unless every diagnostic is one of the two budget diagnostics.
  impact: A malformed or partially malformed decider response can cause participant submission to write a report that resume_findings cannot parse. The same submission then cannot safely retry because the existing report is found but its front matter is rejected, leaving review/audit evidence unavailable until manual repair.
  potential_solution: 'Make the persisted diagnostic vocabulary/coherence contract match all engine-produced alert outcomes: either permit the stable provider-malformed diagnostic (and any other deliberately retained diagnostics) on alert_detected with tests for submit/resume/idempotent retry, or change the result policy so diagnostics prevent alert_detected while retaining the alert details in a human-review result. The chosen behavior must round-trip through parse_report_front_matter and resume_findings.'
  references:
  - src/harpia/engine/use_cases/review_findings.py:473-484
  - src/harpia/engine/use_cases/review_findings.py:787-794
  - src/harpia/tasks/review_report.py:569-581
  - src/harpia/engine/use_cases/resume_findings.py:141-153
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 4a80d0f66d23d563e93262888290ee22b1570b934dba590b206f7c06ebb25f45

## Finding Medium — SEC-020-REPORT-001

- Level: Medium
- Position: 0
- Summary: Malformed-provider diagnostics can make a newly persisted alert report unreadable
- Cause: The engine preserves alert_detected when a response has a strong alert in one dimension even if another dimension is malformed, but the report parser rejects alert_detected reports unless every diagnostic is one of the two budget diagnostics.
- Impact: A malformed or partially malformed decider response can cause participant submission to write a report that resume_findings cannot parse. The same submission then cannot safely retry because the existing report is found but its front matter is rejected, leaving review/audit evidence unavailable until manual repair.
- Evidence: I ran an isolated synthetic participant submission with one strong scope alert and one malformed reachability distribution. The engine returned status alert_detected with diagnostic ollaya_malformed_response and wrote the report; parse_report_front_matter on that freshly written report raised ReportValidationError: Stored report system_one_review diagnostics are incoherent.
- References:
  - src/harpia/engine/use_cases/review_findings.py:473-484
  - src/harpia/engine/use_cases/review_findings.py:787-794
  - src/harpia/tasks/review_report.py:569-581
  - src/harpia/engine/use_cases/resume_findings.py:141-153
- Violated criterion: Acceptance criterion 106: existing persisted reports remain parseable and newly allowed diagnostics have explicit coherence validation.
- Detail: The response parser records malformed=true while retaining all valid dimensions. A single strong alert (dominant probability >= 0.85 and margin >= 0.30) therefore makes _result_for return alert_detected even with diagnostics=('ollaya_malformed_response',). Participant mode serializes that status and diagnostic into system_one_review and persists it without a round-trip parse. Later resume_findings reads the report front matter, but _parse_system_one_review only permits context_budget_exceeded and finding_budget_exceeded on alert_detected, so it rejects the report. This is reachable from an untrusted/provider response and is a persistence-integrity and availability failure for the review evidence, not merely a presentation discrepancy.
- Potential solution: Make the persisted diagnostic vocabulary/coherence contract match all engine-produced alert outcomes: either permit the stable provider-malformed diagnostic (and any other deliberately retained diagnostics) on alert_detected with tests for submit/resume/idempotent retry, or change the result policy so diagnostics prevent alert_detected while retaining the alert details in a human-review result. The chosen behavior must round-trip through parse_report_front_matter and resume_findings.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 6359.88118199748
- Token usage: input: 1968; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.96; margin=0.93; probabilities: conflict=0.01, outside=0.03, unclear=0.0, within=0.96
  - reachability: choice=reachable; dominant_probability=0.85; margin=0.74; probabilities: evidence_missing=0.11, reachable=0.85, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.94; margin=0.9; probabilities: defensive_only=0.02, overengineering=0.0, proportionate=0.94, scope_expansion=0.04, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.92; margin=0.86; probabilities: aligned=0.92, mismatch=0.06, missing=0.02, unclear=0.0
