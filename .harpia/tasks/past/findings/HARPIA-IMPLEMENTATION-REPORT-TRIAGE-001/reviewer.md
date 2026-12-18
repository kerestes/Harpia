---
participant_id: reviewer
task_id: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: d9a41376e58583b901d160fd5e942a20082b77415c508d127a36a6dfe315a061
findings:
- id: REV-001
  level: Medium
  position: 0
  summary: implementation_triage MCP error contract conflates rejected arguments with assessment failure
  cause: The adapter validates directory and report inside one blanket try/except that maps every input-validation ValueError (empty or whitespace-only report, non-string values, non-absolute path) and every unexpected exception to the single ToolError("Unable to assess implementation report for the supplied directory"). Unlike every other MCP tool, there is no "Invalid implementation_triage arguments" rejection message and no "temporarily unavailable" failure class.
  impact: 'MCP callers cannot distinguish an invalid call that must be corrected (e.g. an empty implementer report) from instance-resolution failure or triage unavailability, which the architect workflow treats differently: unavailability triggers a recorded manual-check limitation, while a rejected input requires obtaining a proper report. An empty or malformed report can therefore be misrecorded as triage unavailability.'
  potential_solution: 'In src/harpia/adapters/mcp/implementation_triage.py, mirror the peer adapters: raise ToolError("Invalid implementation_triage arguments") from None for request-construction input validation (empty/non-string report, non-absolute/non-string directory), keep "Unable to assess implementation report for the supplied directory" for instance-resolution and task-read errors, and map unexpected exceptions to a dedicated "temporarily unavailable" message; add a focused MCP-level test asserting the rejection message for an empty report and a relative directory. All of this fits within the task''s permitted implementation files.'
  references:
  - src/harpia/adapters/mcp/implementation_triage.py:56-70
  - src/harpia/adapters/mcp/findings.py:241-243
  - src/harpia/adapters/mcp/implement_stack.py:83
  - tests/test_mcp_server.py:26
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: REV-002
  level: Medium
  position: 1
  summary: implementation_triage lifecycle logs and schema-validation errors are not attributed to the tool name
  cause: _ValidationErrorBoundary in src/harpia/adapters/mcp/runtime.py maintains a per-tool name set (17 entries) used for both lifecycle-log attribution and per-tool validation-error messages; "implementation_triage" was not added when the tool was registered in server.py, so its calls fall back to the generic name "MCP tool".
  impact: 'The documented logging contract (tool-name-attributed start/completion/failure events) is broken for exactly the new tool: log lines render as the malformed "MCP tool MCP tool started pid=..." with no tool identity, so operators cannot attribute triage lifecycle events, and schema-level argument errors surface as the generic "Invalid MCP tool arguments" without identifying the tool.'
  potential_solution: Add "implementation_triage" to the _ValidationErrorBoundary name set in src/harpia/adapters/mcp/runtime.py so lifecycle events and schema-validation errors carry the tool name as for every other tool; since runtime.py is outside the task's permitted implementation files, this requires an architect-authorized whitelist amendment (or a shared registration source of truth for tool names). Extend tests/test_mcp_server.py-style coverage to assert "implementation_triage started pid=" in logs and the tool-identified validation-error message.
  references:
  - src/harpia/adapters/mcp/runtime.py:37-56
  - src/harpia/adapters/mcp/server.py:28
  - .harpia/context/observability.md:20-21
  - tests/test_mcp_server.py:72-73
  - tests/test_mcp_server.py:148-149
  system_one_review:
    status: alert_detected
    disposition: flagged
    triage:
    - possibly_excessive
    alerts:
    - SOLUTION_SCOPE_EXPANSION
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer
- Task: HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: d9a41376e58583b901d160fd5e942a20082b77415c508d127a36a6dfe315a061

## Finding Medium — REV-001

- Level: Medium
- Position: 0
- Summary: implementation_triage MCP error contract conflates rejected arguments with assessment failure
- Cause: The adapter validates directory and report inside one blanket try/except that maps every input-validation ValueError (empty or whitespace-only report, non-string values, non-absolute path) and every unexpected exception to the single ToolError("Unable to assess implementation report for the supplied directory"). Unlike every other MCP tool, there is no "Invalid implementation_triage arguments" rejection message and no "temporarily unavailable" failure class.
- Impact: MCP callers cannot distinguish an invalid call that must be corrected (e.g. an empty implementer report) from instance-resolution failure or triage unavailability, which the architect workflow treats differently: unavailability triggers a recorded manual-check limitation, while a rejected input requires obtaining a proper report. An empty or malformed report can therefore be misrecorded as triage unavailability.
- Evidence: Supplemental run in /tmp/opencode/HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001/supplemental.py against synthetic fixtures: call with report="   " returned ToolError('Unable to assess implementation report for the supplied directory'), byte-identical to the message produced for a directory with no Harpia instance (LocalInstanceNotFoundError path). Comparison call resume_findings with a relative directory returned ToolError('Invalid resume_findings arguments'), the convention every peer adapter follows (implement_stack, sign_task, findings, skills, skill_binding, worktree, task_finalization).
- References:
  - src/harpia/adapters/mcp/implementation_triage.py:56-70
  - src/harpia/adapters/mcp/findings.py:241-243
  - src/harpia/adapters/mcp/implement_stack.py:83
  - tests/test_mcp_server.py:26
- Violated criterion: OBJ-005 ("Verify instance binding, input handling, model failure behavior, provider neutrality, and MCP contracts with deterministic focused tests") and the included scope requirement "Reject malformed or duplicate task objective IDs and empty report inputs rather than guessing", whose rejection semantics the error surface does not preserve; acceptance criterion 1's empty-report handling is only satisfied at engine level.
- Detail: The engine use case does reject empty reports and malformed or duplicate objective IDs (supplemental checks S4/S5 show ValueError('invalid current task') for duplicate OBJ-001 IDs and for a prose bullet without an ID), so the 'never imply completion' property holds. The deviation is at the MCP contract surface: tests/test_mcp_implementation_triage.py covers exposure, serialization, and the fake-provider success/incomplete/malformed paths, but no test asserts the new tool's argument-rejection error contract, and the delivered behavior breaks the repository-wide pattern in which request-construction TypeError/ValueError yields ToolError('Invalid {tool} arguments') while instance and processing errors yield 'Unable to ...' and unexpected failures yield '... temporarily unavailable' (findings.py:239-252, implement_stack.py:75-117, task_authoring.py:160-171). Because the blanket except Exception also swallows unexpected internal errors into the 'Unable to assess' message, a transient internal defect would be indistinguishable from a missing instance as well.
- Potential solution: In src/harpia/adapters/mcp/implementation_triage.py, mirror the peer adapters: raise ToolError("Invalid implementation_triage arguments") from None for request-construction input validation (empty/non-string report, non-absolute/non-string directory), keep "Unable to assess implementation report for the supplied directory" for instance-resolution and task-read errors, and map unexpected exceptions to a dedicated "temporarily unavailable" message; add a focused MCP-level test asserting the rejection message for an empty report and a relative directory. All of this fits within the task's permitted implementation files.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 264.47489199927077
- Token usage: input: 2365; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, inconsistent=0.02, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.66; probabilities: evidence_missing=0.14, reachable=0.8, unclear=0.02, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.99, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.84; margin=0.71; probabilities: aligned=0.84, mismatch=0.13, missing=0.02, unclear=0.01

## Finding Medium — REV-002

- Level: Medium
- Position: 1
- Summary: implementation_triage lifecycle logs and schema-validation errors are not attributed to the tool name
- Cause: _ValidationErrorBoundary in src/harpia/adapters/mcp/runtime.py maintains a per-tool name set (17 entries) used for both lifecycle-log attribution and per-tool validation-error messages; "implementation_triage" was not added when the tool was registered in server.py, so its calls fall back to the generic name "MCP tool".
- Impact: The documented logging contract (tool-name-attributed start/completion/failure events) is broken for exactly the new tool: log lines render as the malformed "MCP tool MCP tool started pid=..." with no tool identity, so operators cannot attribute triage lifecycle events, and schema-level argument errors surface as the generic "Invalid MCP tool arguments" without identifying the tool.
- Evidence: Supplemental run in /tmp/opencode/HARPIA-IMPLEMENTATION-REPORT-TRIAGE-001/supplemental.py: every implementation_triage call logged "MCP tool MCP tool started/failed pid=" while the same run showed "resume_findings started/failed pid=" for a peer tool; a schema-invalid call (directory=123) returned ToolError('Invalid MCP tool arguments') while FastMCP itself logged "Invalid arguments for tool 'implementation_triage'". Repository tests assert name-attributed lifecycle events for other tools ("check_stack_compatibility started/failed/completed", "harpia_status started pid=").
- References:
  - src/harpia/adapters/mcp/runtime.py:37-56
  - src/harpia/adapters/mcp/server.py:28
  - .harpia/context/observability.md:20-21
  - tests/test_mcp_server.py:72-73
  - tests/test_mcp_server.py:148-149
- Violated criterion: OBJ-005 ("MCP contracts with deterministic focused tests") and the recorded observability contract in .harpia/context/observability.md:20-21 ("MCP tool middleware records generic start, completion, and failure events using the tool name and process PID").
- Detail: The tool-name set in the middleware is the single source both for per-tool error messages on FastMCP schema-validation failures (runtime.py:74-76) and for log attribution (runtime.py:55-56, 60, 78, 80). Because implementation_triage is registered in server.py but absent from the set, all of its events — successful or failed — are logged under the fallback name "MCP tool", producing the duplicated "MCP tool MCP tool ..." prefix observed in the supplemental run. No test asserts name-attributed events for the new tool, so the deviation passed the recorded suite unnoticed. Note that the set lives in runtime.py, which is not in the task's permitted implementation files (only server.py, contracts.py, and the new implementation_triage.py were authorized for the MCP adapter), so the omission may stem from the whitelist rather than oversight; either way the delivered MCP contract deviates from the documented one.
- Potential solution: Add "implementation_triage" to the _ValidationErrorBoundary name set in src/harpia/adapters/mcp/runtime.py so lifecycle events and schema-validation errors carry the tool name as for every other tool; since runtime.py is outside the task's permitted implementation files, this requires an architect-authorized whitelist amendment (or a shared registration source of truth for tool names). Extend tests/test_mcp_server.py-style coverage to assert "implementation_triage started pid=" in logs and the tool-identified validation-error message.

### System One evidence

- Status: alert_detected
- Disposition: flagged
- Triage: possibly_excessive
- Alerts:
  - SOLUTION_SCOPE_EXPANSION (solution_proportionality): The proposed solution may expand the task scope.
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 261.1699520202819
- Token usage: input: 2241; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.93; margin=0.89; probabilities: aligned=0.93, inconsistent=0.04, insufficient=0.03, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.5; margin=0.21; probabilities: conflict=0.29, outside=0.19, unclear=0.02, within=0.5
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.58; probabilities: evidence_missing=0.17, reachable=0.75, unclear=0.03, unreachable=0.05
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.88; margin=0.76; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.12, scope_expansion=0.88, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.56; margin=0.33; probabilities: aligned=0.56, mismatch=0.23, missing=0.16, unclear=0.05
