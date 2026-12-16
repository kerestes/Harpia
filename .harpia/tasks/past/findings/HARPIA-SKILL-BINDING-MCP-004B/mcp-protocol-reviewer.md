---
participant_id: mcp-protocol-reviewer
task_id: HARPIA-SKILL-BINDING-MCP-004B
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 967b6a5485bcd9e722fecfa53dc9225a57aea29f92c60a6e69fafe255624c31f
findings:
- id: MCP-004B-001
  level: Medium
  position: 0
  summary: An identical bind_skills retry silently deletes the persisted binding
  cause: The use case filters out the existing target binding and only appends a new record when no existing binding was found.
  impact: A successful retry returns an apparently safe receipt but removes the target's skill_bindings entry from .harpia/project.yml, so later config loads and materialization paths lose the confirmed binding.
  potential_solution: When existing is non-null and equal to selected_ids, retain that existing binding (or append a canonical equivalent) before sorting; add a focused retry assertion over the serialized project.yml and ensure the retry remains byte-identical.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:91-103
  - src/harpia/engine/use_cases/bind_skills.py:130-175
  - tests/test_skill_binding_mcp.py:133-137
  - .harpia/tasks/current.md:161-163
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): mcp-protocol-reviewer
- Task: HARPIA-SKILL-BINDING-MCP-004B
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 967b6a5485bcd9e722fecfa53dc9225a57aea29f92c60a6e69fafe255624c31f

## Finding Medium — MCP-004B-001

- Level: Medium
- Position: 0
- Summary: An identical bind_skills retry silently deletes the persisted binding
- Cause: The use case filters out the existing target binding and only appends a new record when no existing binding was found.
- Impact: A successful retry returns an apparently safe receipt but removes the target's skill_bindings entry from .harpia/project.yml, so later config loads and materialization paths lose the confirmed binding.
- Evidence: bind_skills.py first finds an existing binding and treats an equal sorted set as retry-safe at lines 91-103. It then removes every record for that agent at lines 130-134, but appends a replacement only under `if existing is None` at lines 135-140. The resulting config is serialized and written at lines 152-175. Supplemental disposable-project execution confirmed: after the first bind, skill_bindings contained planner/fastmcp-development; after a second identical bind, the call returned success with no created files while skill_bindings was []. The focused test at tests/test_skill_binding_mcp.py:133-137 checks only created_files on retry and would not detect this state loss.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:91-103
  - src/harpia/engine/use_cases/bind_skills.py:130-175
  - tests/test_skill_binding_mcp.py:133-137
  - .harpia/tasks/current.md:161-163
- Violated criterion: Project bindings are stored in .harpia/project.yml deterministically; an identical retry is idempotent and a divergent second binding fails closed without a silent replacement.
- Detail: The protocol advertises bind_skills as a one-time project binding with an identical retry safe. The equality check correctly identifies the retry, but the subsequent list reconstruction drops the existing record because it is not re-added. Since the updated ProjectConfig is still serialized and written, this is not merely an in-memory receipt defect: the durable project configuration is changed to remove the binding. The native generated agent may remain unchanged on that retry, making the receipt look successful while the project source of truth has been lost. A later operation that reads project.yml cannot recover the binding from the persisted state. Preserve the existing canonical binding when the selected IDs match, and add an assertion that the on-disk binding remains present after an identical retry.
- Potential solution: When existing is non-null and equal to selected_ids, retain that existing binding (or append a canonical equivalent) before sorting; add a focused retry assertion over the serialized project.yml and ensure the retry remains byte-identical.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 265.9629279805813
- Token usage: input: 1953; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.92; probabilities: aligned=0.95, inconsistent=0.03, insufficient=0.02, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.93; margin=0.89; probabilities: evidence_missing=0.04, reachable=0.93, unclear=0.01, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.99; margin=0.98; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.99, scope_expansion=0.0, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.96; probabilities: aligned=0.98, mismatch=0.02, missing=0.0, unclear=0.0
