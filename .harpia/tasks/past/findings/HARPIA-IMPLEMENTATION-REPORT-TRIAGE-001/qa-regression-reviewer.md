---
participant_id: qa-regression-reviewer
task_id: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: cf149dd89edb94e30ac63a2706175a83191428f13bf24333e9893fc9b11704be
findings:
- id: QA-TRIAGE-001
  level: Medium
  position: 0
  summary: Semantic guardrails lack a regression-sensitive test
  cause: The fake providers return preset choices independently of the submitted report and the tests do not assert the decision questions' generic-claim and ID-only safeguards.
  impact: The suite can pass if the core instructions that distinguish factual work from unsupported completion claims are removed or inverted.
  potential_solution: Add deterministic tests that inspect the provider-facing questions, options and input for the required distinction and exercise relevant controlled responses through the public result; separately label any semantic-provider behavior as unverified.
  references:
  - tests/test_implementation_triage.py:83
  - tests/test_implementation_triage.py:106
  - tests/test_mcp_implementation_triage.py:100
  - src/harpia/engine/use_cases/implementation_triage.py:83
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: QA-TRIAGE-002
  level: Low
  position: 1
  summary: Recorded full-suite elapsed timings conflict
  cause: The task records pytest elapsed time exceeding the enclosing shell's real elapsed time without explanation.
  impact: The exact full-suite duration and provenance cannot be independently reconciled from the current record; the test summary is reported rather than personally verified.
  potential_solution: Reconcile the timing values against the original full-suite output and record the correct provenance or an explicit uncertainty; do not rerun without architect authorization.
  references:
  - .harpia/tasks/current.md:190
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: cf149dd89edb94e30ac63a2706175a83191428f13bf24333e9893fc9b11704be

## Finding Medium — QA-TRIAGE-001

- Level: Medium
- Position: 0
- Summary: Semantic guardrails lack a regression-sensitive test
- Cause: The fake providers return preset choices independently of the submitted report and the tests do not assert the decision questions' generic-claim and ID-only safeguards.
- Impact: The suite can pass if the core instructions that distinguish factual work from unsupported completion claims are removed or inverted.
- Evidence: The success fake always returns reported_coverage for every question (tests/test_implementation_triage.py:83-91); the MCP fake returns fixed choices (tests/test_mcp_implementation_triage.py:100-116). The descriptions test checks option descriptions only, not the questions carrying the generic/ID rule (tests/test_implementation_triage.py:106-127).
- References:
  - tests/test_implementation_triage.py:83
  - tests/test_implementation_triage.py:106
  - tests/test_mcp_implementation_triage.py:100
  - src/harpia/engine/use_cases/implementation_triage.py:83
- Violated criterion: Model choices preserve the meaningful distinctions; generic completion claims and IDs/status labels alone do not prove coverage; deterministic focused tests.
- Detail: The product delegates semantic classification to an unverified model, so fake-provider tests cannot establish real-model accuracy. However, the deterministic contract can and should check that the provider receives the governing instructions and correct report for generic-only, ID-only, partial and explicitly unfinished scenarios. Currently removing the prompt's instruction that IDs and generic claims are not coverage leaves every relevant test passing, and the predetermined outputs cannot distinguish a semantic regression. This is a test-evidence gap, not a claim that a real provider necessarily returns an incorrect answer.
- Potential solution: Add deterministic tests that inspect the provider-facing questions, options and input for the required distinction and exercise relevant controlled responses through the public result; separately label any semantic-provider behavior as unverified.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 385.6182800082024
- Token usage: input: 1757; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.02, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.97; margin=0.95; probabilities: conflict=0.01, outside=0.02, unclear=0.0, within=0.97
  - reachability: choice=reachable; dominant_probability=0.68; margin=0.51; probabilities: evidence_missing=0.17, reachable=0.68, unclear=0.09, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.93; probabilities: aligned=0.96, mismatch=0.03, missing=0.01, unclear=0.0

## Finding Low — QA-TRIAGE-002

- Level: Low
- Position: 1
- Summary: Recorded full-suite elapsed timings conflict
- Cause: The task records pytest elapsed time exceeding the enclosing shell's real elapsed time without explanation.
- Impact: The exact full-suite duration and provenance cannot be independently reconciled from the current record; the test summary is reported rather than personally verified.
- Evidence: The task records pytest 1535.52s and time uv run pytest real 24m54.548s (1494.548s), a difference of 40.972s in the opposite direction expected for an enclosing wall-clock timer.
- References:
  - .harpia/tasks/current.md:190
- Violated criterion: Record the architect full-suite command, duration, warnings and limitations; evidence integrity requires recorded outcomes to agree.
- Detail: A pytest process is normally contained in the shell-timed uv command, so the recorded pytest duration exceeds its parent command's real duration by about 41 seconds. Clock anomalies or a transcription/mismatched-output error may explain this, but the record contains no explanation or raw output to resolve it. The recorded all-passed count is not independently invalidated by this discrepancy, and the architect expressly noted the exit code was not separately exposed.
- Potential solution: Reconcile the timing values against the original full-suite output and record the correct provenance or an explicit uncertainty; do not rerun without architect authorization.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 247.52641198574565
- Token usage: input: 1629; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.7; margin=0.5; probabilities: aligned=0.7, inconsistent=0.2, insufficient=0.08, unclear=0.02
  - scope_relation: choice=outside; dominant_probability=0.51; margin=0.11; probabilities: conflict=0.05, outside=0.51, unclear=0.04, within=0.4
  - reachability: choice=reachable; dominant_probability=0.46; margin=0.15; probabilities: evidence_missing=0.31, reachable=0.46, unclear=0.15, unreachable=0.08
  - solution_proportionality: choice=proportionate; dominant_probability=0.77; margin=0.62; probabilities: defensive_only=0.15, overengineering=0.0, proportionate=0.77, scope_expansion=0.07, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.52; margin=0.24; probabilities: aligned=0.52, mismatch=0.28, missing=0.15, unclear=0.05
