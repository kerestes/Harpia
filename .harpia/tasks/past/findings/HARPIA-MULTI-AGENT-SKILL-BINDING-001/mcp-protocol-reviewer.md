---
participant_id: mcp-protocol-reviewer
task_id: HARPIA-MULTI-AGENT-SKILL-BINDING-001
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_60c124ebfa2345d1a9b3e7ba931c5da4
submission_sha256: 77401587770b50c44defec6b291ba8ff8178d410a93b96e35d7a4ad8c95f413d
findings:
- id: MCP-BIND-EMPTY-SELECTION-001
  level: Low
  position: 0
  summary: Empty skill selections bypass the actionable selection diagnostic
  cause: The MCP translator rejects an empty skill_ids list as a generic ValueError before dispatch can raise InvalidBindingSelectionError.
  impact: Clients receive only 'Invalid bind_skills arguments' rather than being told to select a skill, despite this being a safely identifiable expected selection failure.
  potential_solution: Handle an empty selection as a dedicated sanitized actionable input error, or allow the validly typed empty list to reach the existing typed engine selection validation, and cover the behavior via the MCP tool.
  references:
  - src/harpia/adapters/mcp/skill_binding.py:97
  - src/harpia/adapters/mcp/skill_binding.py:169
  - src/harpia/engine/use_cases/bind_skills.py:124
  - tests/test_skill_binding_mcp.py:709
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): mcp-protocol-reviewer
- Task: HARPIA-MULTI-AGENT-SKILL-BINDING-001
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_60c124ebfa2345d1a9b3e7ba931c5da4
- Submission SHA-256: 77401587770b50c44defec6b291ba8ff8178d410a93b96e35d7a4ad8c95f413d

## Finding Low — MCP-BIND-EMPTY-SELECTION-001

- Level: Low
- Position: 0
- Summary: Empty skill selections bypass the actionable selection diagnostic
- Cause: The MCP translator rejects an empty skill_ids list as a generic ValueError before dispatch can raise InvalidBindingSelectionError.
- Impact: Clients receive only 'Invalid bind_skills arguments' rather than being told to select a skill, despite this being a safely identifiable expected selection failure.
- Evidence: The declared bind_skills input accepts list[str]; to_bind_skills_request explicitly rejects an empty list, and bind_skills converts all translator ValueErrors to the same generic ToolError. The engine's _canonical_ids has a specific InvalidBindingSelectionError for that same condition, but cannot receive it from MCP.
- References:
  - src/harpia/adapters/mcp/skill_binding.py:97
  - src/harpia/adapters/mcp/skill_binding.py:169
  - src/harpia/engine/use_cases/bind_skills.py:124
  - tests/test_skill_binding_mcp.py:709
- Violated criterion: Acceptance criterion 3 requires safe actionable distinctions for reliably identifiable expected errors including invalid skill selection; criterion 4 requires MCP diagnostics coverage.
- Detail: A well-typed MCP call with skill_ids=[] reaches translator validation, which raises ValueError at line 107. The translator exception handler returns the identical generic invalid-arguments message used for unrelated invalid directory and agent fields. Consequently neither the typed engine invalid-selection error nor the new actionable selection handler can run. The added diagnostics test covers an unknown nonempty ID but not the empty selection at this protocol boundary. No side effect is performed and no sensitive information is exposed; the issue is the incomplete diagnostic contract.
- Potential solution: Handle an empty selection as a dedicated sanitized actionable input error, or allow the validly typed empty list to reach the existing typed engine selection validation, and cover the behavior via the MCP tool.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 202.38865801366046
- Token usage: input: 1640; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.88; margin=0.81; probabilities: aligned=0.88, inconsistent=0.04, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.96; probabilities: conflict=0.0, outside=0.02, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.76; margin=0.56; probabilities: evidence_missing=0.2, reachable=0.76, unclear=0.02, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=1.0; margin=1.0; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=1.0, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0
