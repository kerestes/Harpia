---
participant_id: reviewer
task_id: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: d9428fa55a3a64a65932c4011e50c7fd798783bb31a832a93584c7097dc21480
findings:
- id: R1-001
  level: Low
  position: 0
  summary: Participant submission rejects a valid sign_task-produced header-only current.md and misattributes the failure to signed-task validity.
  cause: sign_task serializes only the signed header (card-006 Q3), while _submit_participant loads the review context, which requires a non-empty acceptance-criteria list, inside the same except-block that reports every failure as 'Participant submission requires a valid signed current task for the exact local instance'.
  impact: The literal sign_task->submit chain is not directly consumable before the architect appends a body, and the diagnostic points at header/instance validity instead of the missing body section, inviting misdirected remediation such as re-signing.
  potential_solution: Split the failure mapping in _submit_participant so a missing/incomplete review context surfaces its own diagnostic (e.g. 'current task acceptance criteria are required') distinct from signed-header and instance-resolution failures, and document the architect body-append precondition on the participant-mode contract.
  references:
  - src/harpia/engine/use_cases/review_findings.py:628
  - src/harpia/engine/use_cases/review_findings.py:635
  - src/harpia/tasks/review_sources.py:75
  - tests/test_mcp_review_findings.py:441
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: R1-002
  level: Low
  position: 1
  summary: decide_stack with a missing global config returns the description-domain error instead of the approved absence/unavailability message.
  cause: create_decision_service calls load_global_config(), which raises GlobalConfigError (a ValueError subclass) when config.yml is absent; the decide_stack adapter's except ValueError branch, intended for blank-description domain failures, catches it and emits 'Unable to decide stack for the supplied description'.
  impact: An operator running the MCP surface without a global config receives a diagnostic blaming their description while the real fault is the missing configuration, misdirecting debugging; the call fails closed with no writes or provider calls.
  potential_solution: Map global-config load failure to DecisionUnavailableError in the factory (or catch GlobalConfigError before the ValueError branch in the decide_stack adapter) so the approved absence message or the generic temporary-unavailability message applies; add a focused test for the absent-config path.
  references:
  - src/harpia/adapters/mcp/server.py:764
  - src/harpia/decider/factory.py:23
  - src/harpia/config/global_config.py:112
  - tests/test_mcp_decide_stack.py:73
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
- Task: HARPIA-MIGRATION-INTEGRATIVE-REVIEW-015
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: d9428fa55a3a64a65932c4011e50c7fd798783bb31a832a93584c7097dc21480

## Finding Low — R1-001

- Level: Low
- Position: 0
- Summary: Participant submission rejects a valid sign_task-produced header-only current.md and misattributes the failure to signed-task validity.
- Cause: sign_task serializes only the signed header (card-006 Q3), while _submit_participant loads the review context, which requires a non-empty acceptance-criteria list, inside the same except-block that reports every failure as 'Participant submission requires a valid signed current task for the exact local instance'.
- Impact: The literal sign_task->submit chain is not directly consumable before the architect appends a body, and the diagnostic points at header/instance validity instead of the missing body section, inviting misdirected remediation such as re-signing.
- Evidence: Isolated probe: sign_task outcome=created, then harpia_review_findings raised ToolError 'Participant submission requires a valid signed current task for the exact local instance'. Direct check on the same file: load_current_task_header succeeds; load_review_task_context raises ReviewContextError 'current task acceptance criteria are required'. After appending a body with an Acceptance criteria section the full chain (sign->submit->resume->promote->search) passes all 11 probe assertions.
- References:
  - src/harpia/engine/use_cases/review_findings.py:628
  - src/harpia/engine/use_cases/review_findings.py:635
  - src/harpia/tasks/review_sources.py:75
  - tests/test_mcp_review_findings.py:441
- Violated criterion: Task acceptance criterion 'The real-output chain probe (sign -> submit -> resume -> promote -> search) succeeds on one temporary instance/task_id' read literally, and the card-007 decision wording that only a loose header rejects participant submission.
- Detail: Category: seam-fragility (no operational break in the documented workflow, which appends the architect body before submission). The failing precondition is review_sources.load_review_task_context requiring acceptance criteria (src/harpia/tasks/review_sources.py:75-77), reached from _submit_participant (src/harpia/engine/use_cases/review_findings.py:628) whose except-clause at lines 629-638 collapses TaskHeaderError, ReviewContextError, and instance errors into one message. Evidence pins the cause: the identical strict header parses fine (header_strict_ok=True) and resume_findings, which uses the same load_current_task_header, accepts the file; only the review-context load fails. The tool docstring does not state the acceptance-criteria precondition.
- Potential solution: Split the failure mapping in _submit_participant so a missing/incomplete review context surfaces its own diagnostic (e.g. 'current task acceptance criteria are required') distinct from signed-header and instance-resolution failures, and document the architect body-append precondition on the participant-mode contract.
- position: 0

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 294.6339269983582
- Token usage: input: 2020; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.82; probabilities: aligned=0.9, inconsistent=0.08, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.89; margin=0.82; probabilities: conflict=0.03, outside=0.07, unclear=0.01, within=0.89
  - reachability: choice=reachable; dominant_probability=0.66; margin=0.43; probabilities: evidence_missing=0.23, reachable=0.66, unclear=0.05, unreachable=0.06
  - solution_proportionality: choice=proportionate; dominant_probability=0.72; margin=0.55; probabilities: defensive_only=0.07, overengineering=0.03, proportionate=0.72, scope_expansion=0.17, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.76; margin=0.54; probabilities: aligned=0.76, mismatch=0.22, missing=0.01, unclear=0.01

## Finding Low — R1-002

- Level: Low
- Position: 1
- Summary: decide_stack with a missing global config returns the description-domain error instead of the approved absence/unavailability message.
- Cause: create_decision_service calls load_global_config(), which raises GlobalConfigError (a ValueError subclass) when config.yml is absent; the decide_stack adapter's except ValueError branch, intended for blank-description domain failures, catches it and emits 'Unable to decide stack for the supplied description'.
- Impact: An operator running the MCP surface without a global config receives a diagnostic blaming their description while the real fault is the missing configuration, misdirecting debugging; the call fails closed with no writes or provider calls.
- Evidence: Isolated probe (empty XDG_CONFIG_HOME): decide_stack raises ToolError 'Unable to decide stack for the supplied description'. With an explicit provider:none config.yml the approved message 'Function unavailable: no System One provider is configured.' is returned, confirming only the absent/unreadable-config path deviates.
- References:
  - src/harpia/adapters/mcp/server.py:764
  - src/harpia/decider/factory.py:23
  - src/harpia/config/global_config.py:112
  - tests/test_mcp_decide_stack.py:73
- Violated criterion: Decisions.md global-config decision: 'MCP exposes only the approved sanitized message where an unavailable exception reaches the adapter'; current_state.md lines 201-202 record that mapping without covering the absent-config state.
- Detail: Category: seam-fragility. Chain: global_config.load_global_config raises GlobalConfigError at src/harpia/config/global_config.py:130 (class defined at line 112 as ValueError); factory.create_decision_service re-raises it from src/harpia/decider/factory.py:23; the adapter at src/harpia/adapters/mcp/server.py:764-767 maps ValueError to the domain-failure message. The domain branch is exercised by tests/test_mcp_decide_stack.py:73 for blank descriptions only; no test or decision covers the missing-config state, so the conflation is unobserved by the suite. select_gates and review_findings degrade gracefully in the same state (pending / human_review_required), making decide_stack the outlier.
- Potential solution: Map global-config load failure to DecisionUnavailableError in the factory (or catch GlobalConfigError before the ValueError branch in the decide_stack adapter) so the approved absence message or the generic temporary-unavailability message applies; add a focused test for the absent-config path.
- position: 1

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 237.50159499468282
- Token usage: input: 1946; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, inconsistent=0.03, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.92; margin=0.86; probabilities: conflict=0.01, outside=0.06, unclear=0.01, within=0.92
  - reachability: choice=reachable; dominant_probability=0.68; margin=0.42; probabilities: evidence_missing=0.26, reachable=0.68, unclear=0.03, unreachable=0.03
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.51; margin=0.1; probabilities: defensive_only=0.05, overengineering=0.03, proportionate=0.41, scope_expansion=0.51, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.88; margin=0.82; probabilities: aligned=0.88, mismatch=0.05, missing=0.06, unclear=0.01
