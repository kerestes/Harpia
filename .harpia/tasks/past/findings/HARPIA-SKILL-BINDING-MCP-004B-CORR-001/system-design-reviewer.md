---
participant_id: system-design-reviewer
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 3a6fb3c284269da452d7e33850af3009754439285cdbab7a04e86af60406eb5e
findings:
- id: SYS-DESIGN-004B-CORR-001
  level: High
  position: 0
  summary: 'The phase boundary is not concurrency-safe: a stale implement_stack can erase a completed bind.'
  cause: implement_stack checks skill_binding_completed only during its initial config load, then emits a replace_existing project.yml write without an expected-byte precondition. bind_skills commits the binding marker with a compare-and-swap, but there is no corresponding commit-time guard for the competing phase-one writer.
  impact: A phase-one call already in flight can commit after bind_skills and replace the newer project configuration with its stale pre-bind snapshot, removing skill_bindings and resetting skill_binding_completed. The project then reports an unbound lifecycle while native second-phase artifacts may remain, so later calls can re-enter or rebuild phases from inconsistent state.
  potential_solution: Give implement_stack the same expected-byte/compare-and-swap precondition used by bind_skills, or introduce a bounded per-instance serialization/lock protocol shared by both phase operations. The commit must revalidate that skill_binding_completed is still false immediately before project.yml replacement and roll back phase-one files on conflict. Add an isolated synthetic interleaving test using a barrier or injected writer hook; do not claim the sequential marker test covers this race.
  references:
  - src/harpia/engine/use_cases/implement_stack.py:90-97
  - src/harpia/engine/use_cases/implement_stack.py:152-171
  - src/harpia/engine/use_cases/bind_skills.py:252-269
  - src/harpia/config/project_config.py:340-355
  - tests/test_skill_binding_mcp.py:178-204
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): system-design-reviewer
- Task: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 3a6fb3c284269da452d7e33850af3009754439285cdbab7a04e86af60406eb5e

## Finding High — SYS-DESIGN-004B-CORR-001

- Level: High
- Position: 0
- Summary: The phase boundary is not concurrency-safe: a stale implement_stack can erase a completed bind.
- Cause: implement_stack checks skill_binding_completed only during its initial config load, then emits a replace_existing project.yml write without an expected-byte precondition. bind_skills commits the binding marker with a compare-and-swap, but there is no corresponding commit-time guard for the competing phase-one writer.
- Impact: A phase-one call already in flight can commit after bind_skills and replace the newer project configuration with its stale pre-bind snapshot, removing skill_bindings and resetting skill_binding_completed. The project then reports an unbound lifecycle while native second-phase artifacts may remain, so later calls can re-enter or rebuild phases from inconsistent state.
- Evidence: Reachable interleaving: (1) implement_stack resolves a project with skill_binding_completed=false and plans its inventory/config from that snapshot; (2) bind_skills commits native binding materialization and project.yml with skill_binding_completed=true; (3) the earlier implement_stack proceeds to write its ProjectFile(project.yml, ..., replace_existing=True) with no expected_bytes, replacing the newer config. This is especially direct when binding planner: implement_stack does not materialize planner, so its native-file plan need not collide with the bind transaction. The sequential post-bind check does not protect an operation that passed the check before the bind commit.
- References:
  - src/harpia/engine/use_cases/implement_stack.py:90-97
  - src/harpia/engine/use_cases/implement_stack.py:152-171
  - src/harpia/engine/use_cases/bind_skills.py:252-269
  - src/harpia/config/project_config.py:340-355
  - tests/test_skill_binding_mcp.py:178-204
- Violated criterion: The binding lifecycle must fail closed after completion, preserve the explicit phase boundary, and harden the project.yml write boundary against concurrency so final composition and inventory remain consistent.
- Detail: The marker is modeled as a useful invariant (`bool(skill_bindings) == skill_binding_completed`), but the invariant is enforced only at load/model validation and at the beginning of implement_stack. It is not part of implement_stack's write precondition. Because implement_stack's project-config update is an unconditional replacement, the use cases are not linearizable with respect to the lifecycle marker. A stale phase-one snapshot can overwrite the binding marker and binding list after the second phase has successfully committed. The result violates the intended one-way lifecycle and makes the persisted inventory/configuration disagree with the native artifacts produced by bind_skills. The existing focused test proves sequential refusal after a completed bind, but no test or write boundary covers the stale-writer interleaving.
- Potential solution: Give implement_stack the same expected-byte/compare-and-swap precondition used by bind_skills, or introduce a bounded per-instance serialization/lock protocol shared by both phase operations. The commit must revalidate that skill_binding_completed is still false immediately before project.yml replacement and roll back phase-one files on conflict. Add an isolated synthetic interleaving test using a barrier or injected writer hook; do not claim the sequential marker test covers this race.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 636.5589779998118
- Token usage: input: 1902; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.82; margin=0.67; probabilities: aligned=0.82, inconsistent=0.01, insufficient=0.15, unclear=0.02
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.72; probabilities: evidence_missing=0.12, reachable=0.84, unclear=0.03, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.0, overengineering=0.01, proportionate=0.96, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0
