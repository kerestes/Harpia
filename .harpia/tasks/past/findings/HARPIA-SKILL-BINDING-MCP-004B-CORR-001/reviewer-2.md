---
participant_id: reviewer-2
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 8eb5ef5ba1d6edb88d6ebcb45b0260e82c6dcf5e54bf4ceeddcd5d8b6d88caa0
findings:
- id: corr001-review2-fs-race-001
  level: Medium
  position: 0
  summary: Agent baseline validation can follow a symlink after its type check
  cause: plan_bound_agent_materialization performs lstat() and then calls Path.read_bytes() separately; the read is not descriptor-relative or O_NOFOLLOW.
  impact: A concurrent local rename/symlink swap can make bind_skills read bytes from an outside target, violating the requirement that unsafe targets are never read or followed. The later bounded writer may reject the swapped target, but the out-of-root read has already occurred and the failure is timing-dependent.
  potential_solution: Read the existing agent target through an O_NOFOLLOW descriptor and retain the descriptor/stat identity through the comparison, or use a descriptor-relative no-follow helper that fails closed if the target changes. Ensure the write-plan precondition uses the bytes obtained from that safe read.
  references:
  - src/harpia/agents/materialization.py:941
  - src/harpia/agents/materialization.py:951
  - src/harpia/agents/materialization.py:956
  - src/harpia/engine/use_cases/bind_skills.py:218
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 8eb5ef5ba1d6edb88d6ebcb45b0260e82c6dcf5e54bf4ceeddcd5d8b6d88caa0

## Finding Medium — corr001-review2-fs-race-001

- Level: Medium
- Position: 0
- Summary: Agent baseline validation can follow a symlink after its type check
- Cause: plan_bound_agent_materialization performs lstat() and then calls Path.read_bytes() separately; the read is not descriptor-relative or O_NOFOLLOW.
- Impact: A concurrent local rename/symlink swap can make bind_skills read bytes from an outside target, violating the requirement that unsafe targets are never read or followed. The later bounded writer may reject the swapped target, but the out-of-root read has already occurred and the failure is timing-dependent.
- Evidence: The existing-target branch checks target.lstat() and regular mode, then independently executes target.read_bytes(). There is no identity check or no-follow descriptor around that read. The focused tests cover a pre-existing symlink, not a swap between the check and read.
- References:
  - src/harpia/agents/materialization.py:941
  - src/harpia/agents/materialization.py:951
  - src/harpia/agents/materialization.py:956
  - src/harpia/engine/use_cases/bind_skills.py:218
- Violated criterion: Unsafe or user-modified native targets are never read/followed/overwritten silently.
- Detail: For an existing agent target, the planner first obtains target.lstat() and confirms S_ISREG, but then reads through the pathname with target.read_bytes(). Between those operations, a local actor can replace the pathname with a symlink. Path.read_bytes follows that symlink and can read outside the project before the writer gets a chance to validate the plan. This is a directly reachable TOCTOU path in the changed implementation, not merely a missing test: the filesystem-safety criterion explicitly covers rejecting unsafe targets before any read. The existing writer's O_NOFOLLOW descriptor check protects the later replacement, but it does not repair the earlier read. A disposable race probe was not run; this finding is based on the executable ordering and Python pathname semantics.
- Potential solution: Read the existing agent target through an O_NOFOLLOW descriptor and retain the descriptor/stat identity through the comparison, or use a descriptor-relative no-follow helper that fails closed if the target changes. Ensure the write-plan precondition uses the bytes obtained from that safe read.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 753.721604999555
- Token usage: input: 1696; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.84; probabilities: aligned=0.91, inconsistent=0.01, insufficient=0.07, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.79; margin=0.63; probabilities: evidence_missing=0.16, reachable=0.79, unclear=0.03, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.96; margin=0.93; probabilities: defensive_only=0.03, overengineering=0.0, proportionate=0.96, scope_expansion=0.01, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.96; margin=0.94; probabilities: aligned=0.96, mismatch=0.02, missing=0.02, unclear=0.0
