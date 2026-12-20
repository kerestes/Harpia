---
signature_version: 2
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001
kind: corrective
status: deprecated
date: '2026-12-19'
module: agent materialization and discovery
objective: Correct vibe-coder write scope, primary-agent discovery accuracy, and required-skill
  materialization state reporting
scope_summary: Correct only SYS-SELECTIVE-001, QA-LIST-PRIMARY-001, and REV2-AGENT-MAT-001
  with corroborating SYS-SELECTIVE-002; preserve the selective materialization design
  and no-removal behavior
keywords:
- agent-discovery
- agent-materialization
- corrective-cycle
- skill-integrity
- vibe-coder
origin_task: .harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001.md
replacement_task: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-002
accepted_findings:
- qa-list-primary-001
- rev2-agent-mat-001
- sys-selective-001
result_summary: 'Deprecated after corrective review: the first corrective cycle resolved
  the developer-pack/stack vibe-coder scope, planner/adopter primary discovery, and
  additive skill verification paths, but left two findings for a new correction: additive
  materialize_agent still lacks vibe-coder write scope and implement_stack can commit
  inventory over drifted required skills.'
verification_summary: 'Corrective architect suite passed: .venv/bin/python -m pytest
  -q -> 1810 passed, 2 FastMCP deprecation warnings, exit code 0, 1092.85 seconds.
  Corrective perimeter passed: 272 passed, no warnings, 652.03 seconds. reviewer-2
  and system-design-reviewer persisted one finding each; QA reported no findings without
  a receipt; reviewer was unavailable due model failure. Final context handoff validated
  the context diff.'
source_path: .harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001.md
---

## Plan objectives

- OBJ-001: Give `vibe-coder` a usable bounded write scope in every approved
  materialization path without broadening its systemic permissions.
- OBJ-002: Make `list_agents` accurately recognize planner/adopter primary
  materializations.
- OBJ-003: Prevent additive agent materialization and discovery from reporting
  completion when required native skill artifacts are missing, conflicting,
  incomplete, or drifted.

## Origin and accepted findings

This is a corrective task originating from
`.harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001.md`.
The original task was deprecated through a `promote_task` receipt after the
operator requested correction. Accepted findings are exactly:

- `SYS-SELECTIVE-001` (High): vibe-coder has no usable task/component write
  scope in developer-pack and stack materialization.
- `QA-LIST-PRIMARY-001` (Medium): planner/adopter primary materializations are
  reported as absent by discovery.
- `REV2-AGENT-MAT-001` (Medium), corroborated by `SYS-SELECTIVE-002`:
  required skill artifacts can drift or be missing while materialization is
  reported complete.

These findings are the only correction scope. Do not correct unrelated
observations or redesign selective materialization.

## Acceptance criteria

1. Both developer-pack and stack materialization resolve `vibe-coder` with
   explicit bounded task/component write scope consistent with its
   `express_implementation` mission. Effective plans and native rendering must
   expose the resulting scope; systemic denies remain effective.
2. `list_agents(directory)` recognizes valid planner/adopter primary artifacts
   produced by their owning primary renderer as materialized when inventory and
   required artifacts are correct. It must not weaken exact-instance,
   harness, inventory, or byte checks.
3. `materialize_agent` must not commit an agent inventory entry or return a
   complete materialization claim when required native skill artifacts are
   conflicting, incomplete, missing, unsafe, or drifted. Discovery must verify
   the same required skill artifact state, or expose a distinct incomplete/
   drifted state. Existing unrelated or operator-owned files remain preserved;
   no removal is introduced.
4. Repeatable success remains idempotent, safe conflicts remain non-destructive,
   rollback behavior remains bounded, and OpenCode, Codex, and Claude Code
   rendering behavior remains covered.
5. Existing selective stack routing, explicit multiple component agents, Harpia
   14-agent developer pack, planner/adopter confirmation, skill-binding
   constraints, and restart semantics remain unchanged outside the correction.

## Non-goals

- No new agent, gate, stack technology, dynamic plugin system, removal/unload
  operation, orphan cleanup, hot reload, or unrelated permission redesign.
- Do not alter the signed origin task or its archived findings bundle.
- Do not reinterpret the findings as accepted residual risks or change their
  severity.

## Permitted files

- `src/harpia/agents/materialization.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/engine/use_cases/list_agents.py`
- `src/harpia/engine/use_cases/materialize_agent.py`
- `src/harpia/skills/materialization.py` only if required to enforce the
  accepted skill-artifact finding
- focused tests covering these paths and their existing materialization,
  permission, stack, setup, MCP, and binding contracts
- this task body only; do not edit the signed header

## Verification ownership

The backend-developer runs TDD and only focused correction-perimeter tests.
The architect owns the complete-suite hard gate after implementation and
before review. Reviewers/gates do not rerun repository suites by default.
Any application/test change after a passing architect suite invalidates it and
requires another architect-owned run.

Focused implementer command:

`.venv/bin/python -m pytest -q tests/test_agent_selective_materialization.py tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_dev_setup.py tests/test_mcp_implement_stack.py tests/test_skill_materialization.py tests/test_agent_skill_bindings.py tests/test_skill_binding_mcp.py tests/test_architect_cycle_contract.py`

Add focused correction tests as needed and include them in the implementer
report. The architect hard gate is:

`.venv/bin/python -m pytest -q`

## Participants and inherited review decision

Implementer: `backend-developer`. The original operator-approved specialized
gates were `qa-regression-reviewer` and `system-design-reviewer`; the general
reviewer pair remains the normal review pair. The prior `reviewer` model
launch limitation must be disclosed and resolved or recorded again before
review launch. No reviewer/gate is launched until the new gate-selection result
and any required operator confirmation are recorded.

## Lifecycle events

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
  origin_task: .harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001.md
  accepted_findings:
    - SYS-SELECTIVE-001
    - QA-LIST-PRIMARY-001
    - REV2-AGENT-MAT-001
```

## Corrective-cycle gate selection pause

For this corrective task, `select_gates` returned `qa-regression-reviewer` and
`security-reviewer` as `yes`, with all other available gates including
`system-design-reviewer` as `no`. No answers were unclear. Delegation is
paused for operator validation of this new corrective-cycle gate set.

The operator explicitly overrode the new selector result and authorized only
the original cycle gates: `qa-regression-reviewer` and
`system-design-reviewer`. The selector-suggested `security-reviewer` is
bypassed for this corrective task and must not be described as passed. This
override applies only to this corrective cycle and is not evidence that the
bypassed gate reviewed the correction.

The backend-developer's focused perimeter command could not complete because
the delegated harness imposed an effective 120-second limit on both attempts,
returning exit code 143 (`SIGTERM`) without reported test failures. The five
new corrective tests and their focused rerun passed. Because the declared
perimeter remains incomplete, the architect is authorized to run the exact
perimeter command once as an additional architect-owned diagnostic run with a
45-minute limit, recording this reason and result before the complete-suite
hard gate.

The exact corrective perimeter then completed under the authorized 45-minute
run: `272 passed` in `652.03` seconds (10:52), with no warnings. No complete
repository suite was run by the implementer; the architect hard gate follows.

## Corrective architect hard-gate result

The architect-owned complete-suite command `.venv/bin/python -m pytest -q`
completed successfully: exit code 0, `1810 passed`, 2 FastMCP deprecation
warnings, duration `1092.85` seconds (18:12). Application and test files are
frozen for corrective review. Any later application/test change invalidates
this evidence and requires another architect-owned run.

The inherited reviewer-model resolution remains: `reviewer` requested
`mimo/mimo-V2.6-pro` from installation but that model was unavailable in the
harness during the prior cycle; `reviewer-2` requested
`openai/gpt-5.6-luna` from installation with matched materialization. The
limitation will be retried/disclosed for this corrective launch.

The corrective `reviewer` launch was rejected again because
`mimo/mimo-V2.6-pro` is unavailable in the harness. No substitute model,
review report, or attestation is claimed; `reviewer` is missing for this
corrective review unless a later explicit relaunch succeeds.

`reviewer-2` completed the corrective review and submitted one persisted
Medium finding, `REV2-CORR-STACK-SKILL-001`, with receipt outcome `created`.
It reports that `implement_stack` can still commit inventory while preserving
drifted required skill artifacts. The reviewer used the architect evidence,
reran no repository tests, and remained read-only.

`system-design-reviewer` completed the corrective gate and submitted one
persisted finding with receipt outcome `created`. The gate confirmed the
cross-boundary scope (permission, rendering, discovery, and skill artifacts)
was applicable and used an isolated supplemental AST check; it reran no
repository tests. It reported that context documents still contain
pre-correction status text pending final context maintenance.

`qa-regression-reviewer` completed its corrective checks and reported no
applicable findings. Its empty participant batch was not submitted because
the MCP rejects empty batches; no QA receipt exists. This is not a passed
participant report. The QA checks were isolated and covered bounded scopes,
cross-harness primary discovery, idempotency, non-destructive conflicts,
skill drift/symlink rejection, and partial-write rollback; concurrency,
power-loss recovery, and live harness reload remain untested.

## Corrective consolidated deviation report

Present participants from `resume_findings`: `reviewer-2` and
`system-design-reviewer`. `qa-regression-reviewer` reported no applicable
findings but has no receipt because empty participant batches are rejected.
`reviewer` is missing because its resolved model remains unavailable.

### Medium — SYS-CORR-SELECTIVE-001

- Participant/source: `system-design-reviewer`, persisted report.
- Summary: additive `materialize_agent` still renders `vibe-coder` without
  usable write scope.
- Violated criterion: OBJ-001 and acceptance criterion 1.
- Evidence: the developer-pack and `implement_stack` paths now provide
  bounded scopes, but `materialize_agent` still resolves the
  `express_implementation` plan without `task_scope` or `component_scope`;
  the resulting effective plan has no write paths while inventory and the
  native definition are reported as materialized.
- Potential solution: centralize the per-agent scope projection and apply it
  to the additive path, or reject additive vibe-coder materialization until a
  valid invocation scope is supplied.
- System One advisory: pending corrected advisory call.

### Medium — REV2-CORR-STACK-SKILL-001

- Participant/source: `reviewer-2`, persisted report.
- Summary: `implement_stack` still commits inventory over drifted required
  skill files.
- Violated criterion: acceptance criteria 3 and 4.
- Evidence: `implement_stack` consumes preserved skill targets from
  `plan_skill_materialization` and commits merged inventory without comparing
  those targets to canonical package bytes. Later `list_agents` can report the
  agent as not materialized, contradicting the successful stack result.
- Potential solution: apply the same safe skill-artifact verification before
  `implement_stack` commits inventory, rejecting drifted, missing, incomplete,
  or unsafe targets without a success claim.
- System One advisory: pending corrected advisory call.

The original primary-discovery finding and the developer-pack/stack
vibe-coder scope path were corrected according to the reports, but the
additive path and stack skill-integrity path remain unresolved. No automatic
correction, acceptance, reprioritization, or promotion is authorized.

The corrected advisory call returned write-free status
`no_suspicion_detected` for both remaining findings. Both had disposition
`consistent`, no alerts, no triage tags, and no automatic correction or
promotion. This remains advisory evidence only; the two findings are still
unresolved.

## Operator disposition for next corrective cycle

On 2026-12-19 the operator requested a new corrective cycle for the two
remaining findings:

- `SYS-CORR-SELECTIVE-001` (Medium): additive `materialize_agent` still
  materializes `vibe-coder` without usable bounded write scope.
- `REV2-CORR-STACK-SKILL-001` (Medium): `implement_stack` can commit
  inventory while preserving drifted required skill artifacts.

The operator requires a new `backend-developer` implementation instance, not
`python-implementer`, and does not authorize reuse of the previous
implementer session. The original corrective gates remain authorized:
`qa-regression-reviewer` and `system-design-reviewer`; any other gate is
bypassed unless the operator explicitly changes that decision.
