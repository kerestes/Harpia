---
participant_id: filesystem-reviewer
task_id: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_fcdde3ecbb114856b2296cc61e4cd3e6
submission_sha256: 509acb6b56d72481e99e6c28eb41bc9c1c409ece82f8a5b1d99cd26f23df6d30
findings:
- id: filesystem-agent-ownership-race-001
  level: High
  position: 1
  summary: The byte-identical agent ownership check is not enforced at the replacement write boundary
  cause: plan_bound_agent_materialization compares the existing agent bytes during planning, but creates the replacement ProjectFile without expected_bytes. ProjectWriteTransaction therefore re-reads whatever regular file exists later and replaces it without comparing those bytes to the canonical phase-one baseline.
  impact: If a user or concurrent process modifies the generated agent after planning but before _write_file, bind_skills silently overwrites the new user content. The promised preserve-or-closed-conflict behavior is only guaranteed for a static pre-plan file, not for the actual write boundary.
  potential_solution: Carry baseline_file.content.encode('utf-8') into ProjectFile.expected_bytes for the agent replacement and retain the descriptor/no-follow identity check. At application, fail closed if the descriptor bytes differ; consider a descriptor-relative or locked replacement strategy to narrow the remaining check-to-rename window.
  references:
  - src/harpia/agents/materialization.py:982-1004
  - src/harpia/engine/use_cases/bind_skills.py:217-228
  - src/harpia/scaffolding/writer.py:283-312
  - src/harpia/scaffolding/writer.py:314-325
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: filesystem-config-symlink-read-001
  level: Medium
  position: 0
  summary: bind_skills reads project state through a symlinked metadata parent before rejecting the write
  cause: bind_skills first calls resolve_local_instance, whose lexical marker checks deliberately follow a symlinked .harpia directory or project.yml and load_project_config reads with Path.read_text; only afterward does bind_skills call _read_regular_config, and the writer's lexical-parent rejection occurs later.
  impact: A binding request can consume project.yml bytes from outside the requested project root. The later writer normally fails closed for the symlinked parent, so this is primarily an out-of-root read and trust-boundary violation, but decisions, validation, and diagnostics are based on external state before the rejection.
  potential_solution: Add a binding-specific no-follow preflight before local metadata loading, or provide a resolver mode that rejects symlinked .harpia and project.yml components for this operation. Validate every lexical component and open/read the marker descriptor-relatively with no-follow semantics; reject dangling links, loops, and non-regular markers before parsing.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:128-132
  - src/harpia/config/project_origin.py:75-107
  - src/harpia/config/project_config.py:373-378
  - src/harpia/scaffolding/writer.py:167-196
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
- id: filesystem-config-cas-race-001
  level: Medium
  position: 2
  summary: Project-config expected bytes are checked before an unconditional rename, so the compare-and-swap is not atomic
  cause: The writer reads and compares expected_bytes through a descriptor, closes it, creates the replacement temporary file, and then calls os.replace(target) without holding a per-root lock or performing an atomic no-change conditional rename.
  impact: An uncoordinated writer can update .harpia/project.yml after the expected-byte comparison and before os.replace; bind_skills then overwrites that update and commits its own binding state. User changes, concurrent inventory updates, or other lifecycle markers can be lost without a deterministic conflict.
  potential_solution: Use a bounded per-project lock held across the expected read and replacement, or use an OS-supported descriptor-relative conditional replacement protocol that detects target identity/version changes at the rename boundary. On any uncertainty, abort with a conflict and do not claim the binding committed; make rollback conditional so it cannot overwrite a newer target.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:69-92
  - src/harpia/scaffolding/writer.py:292-308
  - src/harpia/scaffolding/writer.py:314-325
  - tests/test_skill_binding_mcp.py:305-330
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
- id: filesystem-bind-interruption-001
  level: Medium
  position: 3
  summary: An interruption can leave native phase-two files without the binding marker or inventory commit
  cause: bind_skills writes multiple native files before project.yml, while the transaction rollback exists only in memory and write_project_files catches OSError and ValueError but not interruption/process termination. There is no durable journal or staged directory promotion covering the complete native-plus-config operation.
  impact: A KeyboardInterrupt, SystemExit, process kill, or host crash after one native write can leave an agent definition or skill package materialized while project.yml still has no completed binding. The filesystem then contains an unpaired phase-two composition; retry behavior may preserve stale files rather than restore the prior state, and a later implement_stack can still be admitted because the marker was not committed.
  potential_solution: If interruption atomicity is required for this bounded operation, stage the entire native composition and config in a same-filesystem transaction directory with a durable journal/commit marker and recovery on the next invocation, or use a lock plus startup reconciliation that removes only demonstrably owned incomplete artifacts. Otherwise explicitly fail closed on interruption with a documented recovery protocol and evidence limited to ordinary exception rollback.
  references:
  - src/harpia/engine/use_cases/bind_skills.py:263-269
  - src/harpia/engine/use_cases/bind_skills.py:69-92
  - src/harpia/scaffolding/writer.py:340-364
  - src/harpia/scaffolding/writer.py:88-107
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): filesystem-reviewer
- Task: HARPIA-SKILL-BINDING-MCP-004B-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_fcdde3ecbb114856b2296cc61e4cd3e6
- Submission SHA-256: 509acb6b56d72481e99e6c28eb41bc9c1c409ece82f8a5b1d99cd26f23df6d30

## Finding High — filesystem-agent-ownership-race-001

- Level: High
- Position: 1
- Summary: The byte-identical agent ownership check is not enforced at the replacement write boundary
- Cause: plan_bound_agent_materialization compares the existing agent bytes during planning, but creates the replacement ProjectFile without expected_bytes. ProjectWriteTransaction therefore re-reads whatever regular file exists later and replaces it without comparing those bytes to the canonical phase-one baseline.
- Impact: If a user or concurrent process modifies the generated agent after planning but before _write_file, bind_skills silently overwrites the new user content. The promised preserve-or-closed-conflict behavior is only guaranteed for a static pre-plan file, not for the actual write boundary.
- Evidence: The isolated writer check showed that a target passing an initial expected-byte check can be changed immediately before os.replace and is still overwritten. In the binding path, the planned replacement at materialization.py:1003-1004 supplies replace_existing=True but no expected_bytes; writer.py only applies the comparison when expected_bytes is non-null.
- References:
  - src/harpia/agents/materialization.py:982-1004
  - src/harpia/engine/use_cases/bind_skills.py:217-228
  - src/harpia/scaffolding/writer.py:283-312
  - src/harpia/scaffolding/writer.py:314-325
- Violated criterion: Replace an existing generated agent file only when its current bytes are byte-identical to the canonical phase-one generated baseline; preserve user-modified or unowned files with a closed conflict.
- Detail: The initial lstat/read comparison is a plan-time check. When the target is eligible, the resulting ProjectFile carries only the new content and replace_existing=True. At application, _write_file opens the current regular target with O_NOFOLLOW and snapshots its bytes for rollback, but skips the expected comparison because expected_bytes is None, then unconditionally os.replace()s the temporary file. A modification in the gap is therefore treated as owned content. This is distinct from the static modified-target test, which passes because that test modifies before planning.
- Potential solution: Carry baseline_file.content.encode('utf-8') into ProjectFile.expected_bytes for the agent replacement and retain the descriptor/no-follow identity check. At application, fail closed if the descriptor bytes differ; consider a descriptor-relative or locked replacement strategy to narrow the remaining check-to-rename window.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 494.9895640002069
- Token usage: input: 1696; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.92; margin=0.86; probabilities: aligned=0.92, inconsistent=0.01, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.8; margin=0.65; probabilities: evidence_missing=0.15, reachable=0.8, unclear=0.04, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.95; probabilities: defensive_only=0.01, overengineering=0.0, proportionate=0.97, scope_expansion=0.02, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.98; margin=0.97; probabilities: aligned=0.98, mismatch=0.01, missing=0.01, unclear=0.0

## Finding Medium — filesystem-config-symlink-read-001

- Level: Medium
- Position: 0
- Summary: bind_skills reads project state through a symlinked metadata parent before rejecting the write
- Cause: bind_skills first calls resolve_local_instance, whose lexical marker checks deliberately follow a symlinked .harpia directory or project.yml and load_project_config reads with Path.read_text; only afterward does bind_skills call _read_regular_config, and the writer's lexical-parent rejection occurs later.
- Impact: A binding request can consume project.yml bytes from outside the requested project root. The later writer normally fails closed for the symlinked parent, so this is primarily an out-of-root read and trust-boundary violation, but decisions, validation, and diagnostics are based on external state before the rejection.
- Evidence: The isolated supplemental check created root/.harpia as a symlink to an external metadata directory and _read_regular_config(root/.harpia/project.yml) returned the external bytes. The production path also resolves the local instance first and loads its marker before the no-follow read.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:128-132
  - src/harpia/config/project_origin.py:75-107
  - src/harpia/config/project_config.py:373-378
  - src/harpia/scaffolding/writer.py:167-196
- Violated criterion: Reject symlinks, FIFOs, and other non-regular targets before any read; every read/write must remain anchored to the intended project root.
- Detail: The correction requires no symlink or special-file target to be read. However, the shared resolver accepts a symlinked .harpia directory and a symlinked project.yml for type checking, then loads that path. bind_skills cannot undo that read by checking the same path with O_NOFOLLOW afterward. A symlinked .harpia parent also remains followable by _read_regular_config because O_NOFOLLOW protects only the final component. The bounded writer later detects the lexical parent symlink, but that is after external project bytes have already been loaded and after planning has been performed.
- Potential solution: Add a binding-specific no-follow preflight before local metadata loading, or provide a resolver mode that rejects symlinked .harpia and project.yml components for this operation. Validate every lexical component and open/read the marker descriptor-relatively with no-follow semantics; reject dangling links, loops, and non-regular markers before parsing.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 526.69485000024
- Token usage: input: 1709; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.85; margin=0.74; probabilities: aligned=0.85, inconsistent=0.03, insufficient=0.11, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.72; margin=0.51; probabilities: evidence_missing=0.21, reachable=0.72, unclear=0.05, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.85; margin=0.77; probabilities: defensive_only=0.06, overengineering=0.01, proportionate=0.85, scope_expansion=0.08, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.93; margin=0.9; probabilities: aligned=0.93, mismatch=0.03, missing=0.03, unclear=0.01

## Finding Medium — filesystem-config-cas-race-001

- Level: Medium
- Position: 2
- Summary: Project-config expected bytes are checked before an unconditional rename, so the compare-and-swap is not atomic
- Cause: The writer reads and compares expected_bytes through a descriptor, closes it, creates the replacement temporary file, and then calls os.replace(target) without holding a per-root lock or performing an atomic no-change conditional rename.
- Impact: An uncoordinated writer can update .harpia/project.yml after the expected-byte comparison and before os.replace; bind_skills then overwrites that update and commits its own binding state. User changes, concurrent inventory updates, or other lifecycle markers can be lost without a deterministic conflict.
- Evidence: The isolated supplemental check monkeypatched os.replace to write b'concurrent-update' to the target after the writer's expected-byte comparison; write_project_files still succeeded and the final target contained the replacement. The implementation's read/compare is at writer.py:292-308 and the unconditional replacement is at writer.py:314-325.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:69-92
  - src/harpia/scaffolding/writer.py:292-308
  - src/harpia/scaffolding/writer.py:314-325
  - tests/test_skill_binding_mcp.py:305-330
- Violated criterion: Harden project.yml replacement against the write-boundary race, including compare-and-swap/concurrency, or fail closed with a deterministic conflict.
- Detail: The focused race test changes the config before write_project_files begins, which exercises the expected-bytes mismatch and passes. It does not cover a change after the descriptor read and before os.replace. Because the replacement operation is unconditional, the current implementation is a check-then-use sequence rather than a compare-and-swap. The same issue also means rollback can restore stale bytes over a later concurrent change if a subsequent write fails.
- Potential solution: Use a bounded per-project lock held across the expected read and replacement, or use an OS-supported descriptor-relative conditional replacement protocol that detects target identity/version changes at the rename boundary. On any uncertainty, abort with a conflict and do not claim the binding committed; make rollback conditional so it cannot overwrite a newer target.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 377.832799999851
- Token usage: input: 1619; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.9; margin=0.85; probabilities: aligned=0.9, inconsistent=0.04, insufficient=0.05, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.74; probabilities: evidence_missing=0.1, reachable=0.84, unclear=0.04, unreachable=0.02
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.92; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.95, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, mismatch=0.03, missing=0.03, unclear=0.0

## Finding Medium — filesystem-bind-interruption-001

- Level: Medium
- Position: 3
- Summary: An interruption can leave native phase-two files without the binding marker or inventory commit
- Cause: bind_skills writes multiple native files before project.yml, while the transaction rollback exists only in memory and write_project_files catches OSError and ValueError but not interruption/process termination. There is no durable journal or staged directory promotion covering the complete native-plus-config operation.
- Impact: A KeyboardInterrupt, SystemExit, process kill, or host crash after one native write can leave an agent definition or skill package materialized while project.yml still has no completed binding. The filesystem then contains an unpaired phase-two composition; retry behavior may preserve stale files rather than restore the prior state, and a later implement_stack can still be admitted because the marker was not committed.
- Evidence: The isolated supplemental check allowed the first file write to complete and then raised KeyboardInterrupt; write_project_files propagated it and left the first file in place. The code applies materialized_files before the config ProjectFile and catches only OSError/ValueError, so abrupt interruption bypasses rollback.
- References:
  - src/harpia/engine/use_cases/bind_skills.py:263-269
  - src/harpia/engine/use_cases/bind_skills.py:69-92
  - src/harpia/scaffolding/writer.py:340-364
  - src/harpia/scaffolding/writer.py:88-107
- Violated criterion: Atomic rollback and focused failure evidence must ensure a write failure or interruption does not leave a truncated project config or an unpaired native materialization.
- Detail: The config replacement itself uses a temporary file and rename, so an ordinary OSError during config application is recoverable through the in-memory transaction and the focused injected-failure test verifies that path. That mechanism does not survive abrupt termination: Python does not execute rollback after process death, and KeyboardInterrupt/SystemExit are outside the caught exception tuple. Since the operation writes native files first and the marker/config last, an interruption between those steps leaves generated artifacts that are not represented by project state.
- Potential solution: If interruption atomicity is required for this bounded operation, stage the entire native composition and config in a same-filesystem transaction directory with a durable journal/commit marker and recovery on the next invocation, or use a lock plus startup reconciliation that removes only demonstrably owned incomplete artifacts. Otherwise explicitly fail closed on interruption with a documented recovery protocol and evidence limited to ordinary exception rollback.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 560.1469969997197
- Token usage: input: 1711; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.94; margin=0.89; probabilities: aligned=0.94, inconsistent=0.01, insufficient=0.05, unclear=0.0
  - scope_relation: choice=within; dominant_probability=0.99; margin=0.98; probabilities: conflict=0.0, outside=0.01, unclear=0.0, within=0.99
  - reachability: choice=reachable; dominant_probability=0.86; margin=0.76; probabilities: evidence_missing=0.1, reachable=0.86, unclear=0.03, unreachable=0.01
  - solution_proportionality: choice=proportionate; dominant_probability=0.43; margin=0.01; probabilities: defensive_only=0.02, overengineering=0.12, proportionate=0.43, scope_expansion=0.42, unclear=0.01
  - criterion_relation: choice=aligned; dominant_probability=0.94; margin=0.91; probabilities: aligned=0.94, mismatch=0.02, missing=0.03, unclear=0.01
