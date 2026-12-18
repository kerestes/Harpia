---
participant_id: reviewer
task_id: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: da47d2d5d00ca445263e920d308ec7088e93cf2058838d7b5d20b46f7ee2cee1
findings:
- id: REV-CORR-RESIDUAL-001
  level: Informational
  position: 0
  summary: 'Dispatch ValueErrors are reported as expected task-resolution failures: the disclosed residual of the REV-001 error separation, matching all peer adapters.'
  cause: The shared exception contract uses ValueError and ValueError subclasses for expected instance/task/objective read failures (read_current_objectives raises ValueError('invalid current task'/'invalid objective'/'duplicate objective section'; resolve_local_instance raises LocalInstanceNotFoundError/LocalInstanceInvalidError, both ValueError subclasses), so the adapter's except-ValueError branch cannot distinguish an expected task-read failure from an unexpected internal ValueError raised anywhere inside dispatch.
  impact: If an unexpected internal error surfaces as a ValueError subclass, callers receive the expected-failure message 'Unable to assess implementation report for the supplied directory' instead of 'Implementation report triage is temporarily unavailable', mildly mislabeling the failure category. The response stays sanitized and non-success, and no report content or exception detail is exposed; the designed error paths (invalid arguments, unresolved instance, missing/invalid task, non-ValueError exceptions) remain correctly distinct.
  potential_solution: No change is required to satisfy this task's contract; behavior matches all peer adapters and the limitation is already recorded. If the operator wants strict separation, scope a follow-up task that introduces a dedicated expected task-resolution exception type raised by resolve_local_instance/read_current_objectives (replacing bare ValueError) and catches only that type in the MCP adapters, keeping generic ValueError on the unexpected-failure path; that touches the shared engine and task-reading contract and must not be folded into this corrective perimeter.
  references:
  - src/harpia/adapters/mcp/implementation_triage.py:66-71
  - src/harpia/tasks/plan_objectives.py:35-49
  - src/harpia/config/project_origin.py:18-22
  - src/harpia/adapters/mcp/skills.py:112-115
  - tests/test_mcp_implementation_triage.py:217-233
  - .harpia/tasks/current.md:166-170
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: da47d2d5d00ca445263e920d308ec7088e93cf2058838d7b5d20b46f7ee2cee1

## Finding Informational — REV-CORR-RESIDUAL-001

- Level: Informational
- Position: 0
- Summary: Dispatch ValueErrors are reported as expected task-resolution failures: the disclosed residual of the REV-001 error separation, matching all peer adapters.
- Cause: The shared exception contract uses ValueError and ValueError subclasses for expected instance/task/objective read failures (read_current_objectives raises ValueError('invalid current task'/'invalid objective'/'duplicate objective section'; resolve_local_instance raises LocalInstanceNotFoundError/LocalInstanceInvalidError, both ValueError subclasses), so the adapter's except-ValueError branch cannot distinguish an expected task-read failure from an unexpected internal ValueError raised anywhere inside dispatch.
- Impact: If an unexpected internal error surfaces as a ValueError subclass, callers receive the expected-failure message 'Unable to assess implementation report for the supplied directory' instead of 'Implementation report triage is temporarily unavailable', mildly mislabeling the failure category. The response stays sanitized and non-success, and no report content or exception detail is exposed; the designed error paths (invalid arguments, unresolved instance, missing/invalid task, non-ValueError exceptions) remain correctly distinct.
- Evidence: Supplemental isolated reproduction under /tmp/opencode/HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001-CORR-001/check_corr.py (custom checks only, no repository suite run): monkeypatching the dispatch step to raise ValueError('private task detail') and calling the tool over the in-memory FastMCP transport returned ToolError 'Unable to assess implementation report for the supplied directory' (check 'ValueError maps to expected task-failure message', PASS), the same message returned for expected failures (unresolved instance; missing/invalid task). RuntimeError injection returned 'Implementation report triage is temporarily unavailable' (PASS), and all invalid-argument cases returned 'Invalid implementation_triage arguments' with no report or path leakage (PASS). The same limitation is disclosed in the task record's implementer evidence. Peer adapters implement the identical mapping (e.g., skills.py search_skills/load_skill, task_authoring.py select_gates), so the delivered behavior is exactly as distinct as the shared contract and the peer-consistency clause allow.
- References:
  - src/harpia/adapters/mcp/implementation_triage.py:66-71
  - src/harpia/tasks/plan_objectives.py:35-49
  - src/harpia/config/project_origin.py:18-22
  - src/harpia/adapters/mcp/skills.py:112-115
  - tests/test_mcp_implementation_triage.py:217-233
  - .harpia/tasks/current.md:166-170
- Violated criterion: Acceptance criterion (REV-001 correction): 'MCP input errors, expected instance/task failures and unexpected errors produce appropriately distinct sanitized responses consistent with existing peer adapters; no raw reports or exception details appear.' The strict 'unexpected errors' clause is met for every non-ValueError exception but only partially for unexpected errors typed as ValueError; the peer-consistency clause is fully met.
- Detail: The corrected adapter separates three sanitized categories exactly as the criterion and peer adapters prescribe: input errors (blank/relative/NUL directory, blank or non-string report) raise ToolError('Invalid implementation_triage arguments'); expected instance/task failures (LocalInstanceNotFoundError, LocalInstanceInvalidError, ValueError from task/objective reading) raise ToolError('Unable to assess implementation report for the supplied directory'); all other exceptions raise ToolError('Implementation report triage is temporarily unavailable'). All three messages are static, carry no path, report, or exception detail, and use raise ... from None so no cause chain leaks. My independent supplemental run reproduced each category and confirmed the fix for REV-002 (schema-invalid input now yields 'Invalid implementation_triage arguments' instead of the pre-fix 'Invalid MCP tool arguments'; lifecycle logs carry 'implementation_triage started/failed/completed'; logs contain no report content) and for QA-TRIAGE-001 (the provider-facing question text contains the generic-claim and ID-only guardrail sentences, the report reaches the provider as state, and controlled responses preserve the public advisory result with its 'unverified report' limitation). The single residual is that an unexpected internal error whose type is ValueError or a ValueError subclass is indistinguishable from an expected task-read failure under the shared exception contract and is therefore reported with the expected-failure message; this was disclosed by the implementer before review and is identical in every peer adapter (skills.py, skill_binding.py, task_authoring.py, task_finalization.py, status_catalog.py, implement_stack.py all map dispatch ValueError to their 'Unable to ...' message). Strict separation would require a dedicated expected-failure exception type in the shared engine/task-reading contract, which lies outside this corrective task's permitted files and non-goals ('do not alter task objective parser ... or unrelated behavior'). No acceptance criterion is violated on the designed paths; this finding records the residual risk boundary for the operator, not a requested change.
- Potential solution: No change is required to satisfy this task's contract; behavior matches all peer adapters and the limitation is already recorded. If the operator wants strict separation, scope a follow-up task that introduces a dedicated expected task-resolution exception type raised by resolve_local_instance/read_current_objectives (replacing bare ValueError) and catches only that type in the MCP adapters, keeping generic ValueError on the unexpected-failure path; that touches the shared engine and task-reading contract and must not be folded into this corrective perimeter.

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
