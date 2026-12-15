---
participant_id: mcp-protocol-reviewer
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-002
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 9f0e5086e82d4d02ee1b5626bd76b58449c0c9c7d5393e35d857583052deccb7
findings:
- id: mcp-bind-error-diagnostic-002
  level: Low
  position: 0
  summary: bind_skills MCP adapter discards the corrective one-time and other safe domain diagnostics, collapsing distinct failures to one generic message
  cause: The engine raises specific safe ValueErrors for the one-time different-target refusal, divergent reconfiguration, unknown or identity skill IDs, and blank or duplicate skill IDs, but server.bind_skills maps every dispatch-phase ValueError to the single ToolError text 'Unable to bind skills'. The translator also rejects an empty skill list, a relative directory, wrong types, and extra arguments as 'Invalid bind_skills arguments', while blank or duplicate skill elements pass translation and are only rejected later by the engine, so correctable invalid input and terminal lifecycle refusals are indistinguishable on the wire.
  impact: The MCP caller (the planner/adopter agent, there is no CLI bind adapter) cannot distinguish a correctable invalid argument such as a blank, duplicate, unknown, or identity skill ID from a terminal one-time-binding refusal for a different target agent, a divergent reconfiguration, or a user-modified-target conflict. The Axis 3 requirement to report a clear one-time-binding refusal is therefore not observable at the only protocol surface that exposes bind_skills, even though refusal itself is fail-closed and no exception text, path, or caller value leaks. Callers may retry futilely, misdirect recovery toward editing project.yml, or report an unexplained failure to the operator.
  potential_solution: 'Introduce a typed safe bind error category (or fixed mapping in the MCP server) so the adapter returns distinct stable ToolError texts without echoing caller values or paths: invalid-argument text for blank, duplicate, unknown, identity, or non-canonical agent/skill input; a fixed one-time-refusal text naming the one-time rule for a different target after completion; and fixed divergent/conflict texts for reconfiguration and modified-target failures. Keep all other ValueErrors and unexpected exceptions on the current generic sanitized texts. Add FastMCP Client tests asserting each wire category and that project.yml and native targets are unchanged for pre-write failures.'
  references:
  - src/harpia/adapters/mcp/server.py:1385-1401
  - src/harpia/adapters/mcp/translator.py:290-307
  - src/harpia/engine/use_cases/bind_skills.py:82-93
  - src/harpia/engine/use_cases/bind_skills.py:118-124
  - src/harpia/engine/use_cases/bind_skills.py:134-144
  - tests/test_skill_binding_mcp.py:174-192
  - tests/test_skill_binding_mcp.py:494-509
  - .harpia/tasks/current.md:82-85
  - .harpia/tasks/current.md:134-136
  - docs/mcp-interface.md:61-72
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_too_long
---
# Participant review findings

- Participant (declared): mcp-protocol-reviewer
- Task: HARPIA-SKILL-BINDING-MCP-004B-CORR-002
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 9f0e5086e82d4d02ee1b5626bd76b58449c0c9c7d5393e35d857583052deccb7

## Finding Low — mcp-bind-error-diagnostic-002

- Level: Low
- Position: 0
- Summary: bind_skills MCP adapter discards the corrective one-time and other safe domain diagnostics, collapsing distinct failures to one generic message
- Cause: The engine raises specific safe ValueErrors for the one-time different-target refusal, divergent reconfiguration, unknown or identity skill IDs, and blank or duplicate skill IDs, but server.bind_skills maps every dispatch-phase ValueError to the single ToolError text 'Unable to bind skills'. The translator also rejects an empty skill list, a relative directory, wrong types, and extra arguments as 'Invalid bind_skills arguments', while blank or duplicate skill elements pass translation and are only rejected later by the engine, so correctable invalid input and terminal lifecycle refusals are indistinguishable on the wire.
- Impact: The MCP caller (the planner/adopter agent, there is no CLI bind adapter) cannot distinguish a correctable invalid argument such as a blank, duplicate, unknown, or identity skill ID from a terminal one-time-binding refusal for a different target agent, a divergent reconfiguration, or a user-modified-target conflict. The Axis 3 requirement to report a clear one-time-binding refusal is therefore not observable at the only protocol surface that exposes bind_skills, even though refusal itself is fail-closed and no exception text, path, or caller value leaks. Callers may retry futilely, misdirect recovery toward editing project.yml, or report an unexplained failure to the operator.
- Evidence: Supplemental in-memory FastMCP Client check against a synthetic temporary project (no repository tests rerun): a successful bind returned the closed receipt with project.yml in neither created_files nor preserved_files and skill_binding_completed=true; an identical retry succeeded. After completion, binding a different target agent and binding divergent skills for the same agent both returned ToolError 'Unable to bind skills', as did unknown skill, identity skill, blank skill ID, duplicate skill ID, and whitespace-padded agent_id inputs, with project.yml unchanged in the pre-write cases. By contrast an empty skill list, a string instead of a skill list, a relative directory, a missing argument, and an unexpected extra argument returned 'Invalid bind_skills arguments'. The engine messages that were discarded include the one-time refusal at bind_skills.py:139-144 and the divergent refusal at bind_skills.py:134-138; the repository MCP contract test at test_skill_binding_mcp.py:174-192 asserts only schema presence, and the one-time diagnostic test at test_skill_binding_mcp.py:494-509 asserts the engine ValueError only, never the wire ToolError.
- References:
  - src/harpia/adapters/mcp/server.py:1385-1401
  - src/harpia/adapters/mcp/translator.py:290-307
  - src/harpia/engine/use_cases/bind_skills.py:82-93
  - src/harpia/engine/use_cases/bind_skills.py:118-124
  - src/harpia/engine/use_cases/bind_skills.py:134-144
  - tests/test_skill_binding_mcp.py:174-192
  - tests/test_skill_binding_mcp.py:494-509
  - .harpia/tasks/current.md:82-85
  - .harpia/tasks/current.md:134-136
  - docs/mcp-interface.md:61-72
- Violated criterion: Task Axis 3 and acceptance criteria require reporting a clear one-time-binding refusal with the correct diagnostic (.harpia/tasks/current.md:82,135) at the MCP-exposed bind_skills surface; MCP protocol error boundaries should map domain failures to stable, useful, sanitized protocol errors that distinguish invalid arguments from terminal refusals without leaking internal text.
- Detail: Sanitization and fail-closed behavior are correct: no engine message, filesystem path, stack trace, or caller-supplied value reached the client, and invalid pre-completion inputs left project.yml byte-unchanged in the supplemental check. The defect is classification loss in the adapter. Translator-phase failures produce 'Invalid bind_skills arguments', but engine-phase invalid inputs (blank or duplicate elements, unknown or identity IDs, a non-canonical agent ID) and engine-phase lifecycle or conflict failures (one-time different-target refusal, divergent reconfiguration, modified/unowned target, config write conflict) all produce the identical 'Unable to bind skills'. Because bind_skills is exposed only through MCP, the corrected engine diagnostic added for Axis 3 never reaches the planner/adopter or operator. The existing focused test proves the engine string in isolation, which overstates the delivered protocol contract; no FastMCP client test pins the wire messages for these categories.
- Potential solution: Introduce a typed safe bind error category (or fixed mapping in the MCP server) so the adapter returns distinct stable ToolError texts without echoing caller values or paths: invalid-argument text for blank, duplicate, unknown, identity, or non-canonical agent/skill input; a fixed one-time-refusal text naming the one-time rule for a different target after completion; and fixed divergent/conflict texts for reconfiguration and modified-target failures. Keep all other ValueErrors and unexpected exceptions on the current generic sanitized texts. Add FastMCP Client tests asserting each wire category and that project.yml and native targets are unchanged for pre-write failures.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_too_long
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none
