---
participant_id: qa-regression-reviewer
task_id: HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 259bda7d3f7f9d9ebec2bfda3e1a58c52c6e0b739692445c4f85aa17532f929a
findings:
- id: QA-REG-020-REPORT-COHERENCE-001
  level: Medium
  position: 0
  summary: Malformed partial decider output can create an alert report that resume rejects.
  cause: The review path preserves a valid strong alert from a partially malformed response and attaches ollaya_malformed_response, while the persisted-report parser rejects alert_detected diagnostics unless they are budget diagnostics.
  impact: A participant submission can be written successfully but cannot be resumed or parsed afterward, leaving persisted review metadata unusable for the malformed-response failure path.
  potential_solution: 'Align generation and parsing on one malformed-response contract: either downgrade any result carrying a non-informational malformed diagnostic to human_review_required while preserving alert evidence, or explicitly permit and validate alert-plus-malformed metadata in the parser. Add a participant-write followed by resume regression test for a partial strong-alert response.'
  references:
  - src/harpia/engine/use_cases/review_findings.py:474-484
  - src/harpia/engine/use_cases/review_findings.py:362-398
  - src/harpia/engine/use_cases/review_findings.py:751-760
  - src/harpia/tasks/review_report.py:574-581
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 259bda7d3f7f9d9ebec2bfda3e1a58c52c6e0b739692445c4f85aa17532f929a

## Finding Medium — QA-REG-020-REPORT-COHERENCE-001

- Level: Medium
- Position: 0
- Summary: Malformed partial decider output can create an alert report that resume rejects.
- Cause: The review path preserves a valid strong alert from a partially malformed response and attaches ollaya_malformed_response, while the persisted-report parser rejects alert_detected diagnostics unless they are budget diagnostics.
- Impact: A participant submission can be written successfully but cannot be resumed or parsed afterward, leaving persisted review metadata unusable for the malformed-response failure path.
- Evidence: Supplemental isolated synthetic check: `uv run python /tmp/opencode/HARPIA-FINDING-REVIEW-GATE-DIAGNOSIS-020/check_alert_malformed.py` produced `status alert_detected diagnostics ('ollaya_malformed_response',)` and then `ReportValidationError Stored report system_one_review diagnostics are incoherent`. The fixture returned a strong scope alert and malformed answers for the other dimensions; it used only a temporary root and did not modify the repository.
- References:
  - src/harpia/engine/use_cases/review_findings.py:474-484
  - src/harpia/engine/use_cases/review_findings.py:362-398
  - src/harpia/engine/use_cases/review_findings.py:751-760
  - src/harpia/tasks/review_report.py:574-581
- Violated criterion: Existing persisted reports remain parseable, and newly allowed informational diagnostics have explicit coherence validation; malformed/insufficient responses must be covered without producing an unusable persisted result.
- Detail: When service.answer_many returns all requested keys but one answer is malformed, _review_response retains any valid dimensions and returns malformed=True. _review_one records ollaya_malformed_response, then _result_for can still select alert_detected when a retained alert dimension meets the strong threshold. Participant persistence serializes that status and diagnostic without validating the resulting front matter. Later parse_report_front_matter rejects alert_detected if any diagnostic is not context_budget_exceeded or finding_budget_exceeded. Thus the same generated report is accepted by the write path but refused by the resume/read path. The shipped provider adapters normally reject malformed provider responses earlier, but the active acceptance criteria explicitly include malformed/insufficient response behavior, and the application boundary does not enforce the invariant for injected or future DecisionService implementations.
- Potential solution: Align generation and parsing on one malformed-response contract: either downgrade any result carrying a non-informational malformed diagnostic to human_review_required while preserving alert evidence, or explicitly permit and validate alert-plus-malformed metadata in the parser. Add a participant-write followed by resume regression test for a partial strong-alert response.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 4353.043973998865
- Token usage: input: 1997; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, inconsistent=0.01, insufficient=0.01, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.98; margin=0.96; probabilities: evidence_missing=0.02, reachable=0.98, unclear=0.0, unreachable=0.0
  - solution_proportionality: choice=proportionate; dominant_probability=0.98; margin=0.97; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.98, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
