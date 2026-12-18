---
participant_id: qa-regression-reviewer
task_id: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: b8674c42c926d43e4ad33c1682590c3aa5f6d1a23d924480f3504e4e24f2c9c3
findings:
- id: QA-CORR-001
  level: Low
  position: 0
  summary: Unexpected dispatch ValueError is still categorised as a task-resolution failure, and the distinctness test overclaims
  cause: The adapter maps every ValueError escaping _dispatch_decision to 'Unable to assess implementation report for the supplied directory' (src/harpia/adapters/mcp/implementation_triage.py:68-69), grouping expected instance/task-resolution failures with any unexpected ValueError raised deeper in dispatch. This mirrors the peer pattern (skills.py:112-113), and the architect disclosed it as an implementer-reported limitation (.harpia/tasks/current.md:167-170), but the covering test is named test_mcp_task_and_unexpected_failures_are_distinct while only proving RuntimeError is distinct from ValueError-by-type, not that unexpected failures are distinct from expected ones (tests/test_mcp_implementation_triage.py:217-233).
  impact: A caller hitting an unexpected internal ValueError is told the problem is the supplied directory/task rather than a temporary platform failure, which can send recovery effort in the wrong direction (fixing input instead of retrying/reporting). No content leaks and input/unexpected-RuntimeError paths remain correctly distinct, so impact is limited to misleading failure categorisation; severity Low.
  potential_solution: 'Operator/architect may accept this disclosed, peer-consistent residual for this corrective task (a typed engine error distinguishing expected task-resolution failures from unexpected dispatch failures would need engine/use-case changes outside this task''s whitelist). If pursued later: introduce a narrow typed expected-failure exception in the triage use case, map only that type to ''Unable to assess...'', map other ValueErrors to ''temporarily unavailable'', and rename/extend test_mcp_task_and_unexpected_failures_are_distinct to assert origin-based distinctness. No correction is obvious within the current whitelist beyond renaming the test to reflect type-based distinction.'
  references:
  - src/harpia/adapters/mcp/implementation_triage.py:68
  - tests/test_mcp_implementation_triage.py:217
  - .harpia/tasks/current.md:167
  - src/harpia/adapters/mcp/skills.py:112
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): qa-regression-reviewer
- Task: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: b8674c42c926d43e4ad33c1682590c3aa5f6d1a23d924480f3504e4e24f2c9c3

## Finding Low — QA-CORR-001

- Level: Low
- Position: 0
- Summary: Unexpected dispatch ValueError is still categorised as a task-resolution failure, and the distinctness test overclaims
- Cause: The adapter maps every ValueError escaping _dispatch_decision to 'Unable to assess implementation report for the supplied directory' (src/harpia/adapters/mcp/implementation_triage.py:68-69), grouping expected instance/task-resolution failures with any unexpected ValueError raised deeper in dispatch. This mirrors the peer pattern (skills.py:112-113), and the architect disclosed it as an implementer-reported limitation (.harpia/tasks/current.md:167-170), but the covering test is named test_mcp_task_and_unexpected_failures_are_distinct while only proving RuntimeError is distinct from ValueError-by-type, not that unexpected failures are distinct from expected ones (tests/test_mcp_implementation_triage.py:217-233).
- Impact: A caller hitting an unexpected internal ValueError is told the problem is the supplied directory/task rather than a temporary platform failure, which can send recovery effort in the wrong direction (fixing input instead of retrying/reporting). No content leaks and input/unexpected-RuntimeError paths remain correctly distinct, so impact is limited to misleading failure categorisation; severity Low.
- Evidence: Adapter except-ValueError branch at implementation_triage.py:68-69 returns the directory/task message for any dispatch ValueError; test at test_mcp_implementation_triage.py:219 parametrises ValueError('private task detail') to that same message and RuntimeError to the temporary-unavailable message, so distinctness is by exception type only. QA supplemental run (isolated, /tmp/opencode/HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001/qa_supplemental.py, exit 0) confirmed RuntimeError dispatch yields the sanitized temporary-unavailable message with tool-attributed failed log, while the ValueError conflation is structural in the code and already disclosed in current.md:167-170.
- References:
  - src/harpia/adapters/mcp/implementation_triage.py:68
  - tests/test_mcp_implementation_triage.py:217
  - .harpia/tasks/current.md:167
  - src/harpia/adapters/mcp/skills.py:112
- Violated criterion: Acceptance criterion: 'MCP input errors, expected instance/task failures and unexpected errors produce appropriately distinct sanitized responses consistent with existing peer adapters' (.harpia/tasks/current.md:97-100) - distinctness holds for invalid-input vs ValueError vs other-exception, but an unexpected ValueError is not distinct from an expected task-resolution failure; only partially met, in a peer-consistent and architect-disclosed way.
- Detail: Full mapping: invalid arguments are correctly pre-validated and sanitized (implementation_triage.py:56-65, tests at test_mcp_implementation_triage.py:168-180); expected failures (unresolved instance, missing/invalid task) correctly yield 'Unable to assess...' with no provider call and no leakage (tests:183-214); unexpected non-ValueError exceptions correctly yield 'temporarily unavailable' (implementation_triage.py:70-71, test:220-221, QA supplemental RuntimeError check PASS with implementation_triage-attributed failed log and no secret in message or log). The residual gap is classification by exception type rather than origin: resolve_local_instance/read_current_objectives ValueErrors (expected) and any other dispatch ValueError (unexpected) share one branch. Because peer adapters use the identical structure (skills.py:110-115, findings.py:183-186), the behaviour satisfies the 'consistent with peer adapters' half of the criterion; the 'appropriately distinct' half is only partially satisfied for ValueError-typed unexpected failures. The test name at line 222 claims more distinctness than the assertions prove. All other acceptance criteria were verified: generic-claim and ID-only guardrails appear verbatim in every provider question (both objectives, QA supplemental), report state reaches the provider verbatim, controlled responses preserve the advisory result with 'unverified report' limitation, repeat runs are identical and leave files byte-unchanged (QA supplemental), provider-unavailable results stay structured with choice None and never imply assessment, and implementation_triage lifecycle plus schema-validation errors are tool-attributed and sanitized (runtime.py:54, test:237-271, QA supplemental missing-argument check PASS). No real-model accuracy is claimed or tested, correctly.
- Potential solution: Operator/architect may accept this disclosed, peer-consistent residual for this corrective task (a typed engine error distinguishing expected task-resolution failures from unexpected dispatch failures would need engine/use-case changes outside this task's whitelist). If pursued later: introduce a narrow typed expected-failure exception in the triage use case, map only that type to 'Unable to assess...', map other ValueErrors to 'temporarily unavailable', and rename/extend test_mcp_task_and_unexpected_failures_are_distinct to assert origin-based distinctness. No correction is obvious within the current whitelist beyond renaming the test to reflect type-based distinction.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_budget_exceeded
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none
