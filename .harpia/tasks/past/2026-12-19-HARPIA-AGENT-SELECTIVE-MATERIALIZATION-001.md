---
signature_version: 2
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
kind: standard
status: deprecated
date: '2026-12-19'
module: agents and project onboarding
objective: Activate vibe-coder and implement selective agent materialization with
  stack-derived gates, a Harpia development pack, and operator-confirmed optional
  additions
scope_summary: Preserve confirmed component selection; derive DBA and screen agents
  from selected stack categories; replace eager gate sets with approved base and Harpia
  pack; add agent discovery and additive materialization and update planner/adopter
keywords:
- agent-materialization
- onboarding
- review-gates
- stack-routing
- vibe-coder
origin_task: null
replacement_task: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001
accepted_findings: []
result_summary: 'Deprecated after review: the selective agent materialization implementation
  remains incomplete. The operator accepted three findings for correction: vibe-coder
  write scope, planner/adopter primary discovery status, and required-skill artifact
  drift/missing-state reporting.'
verification_summary: 'Architect suite passed before review: .venv/bin/python -m pytest
  -q -> 1805 passed, 2 FastMCP deprecation warnings, exit code 0, 1001.86 seconds.
  Review reports persisted for reviewer-2, qa-regression-reviewer, and system-design-reviewer;
  reviewer was missing because its resolved model was unavailable. Advisory finding
  analysis completed write-free after correcting an initial malformed payload.'
source_path: null
---

## Plan objectives

- OBJ-001: Activate the approved vibe-coder agent with a bounded permission profile and preserve operator authority.
- OBJ-002: Materialize the approved common base and deterministic storage/frontend agents alongside explicitly selected component agents.
- OBJ-003: Materialize the approved Harpia development pack and provide additive agent discovery and materialization for optional agents.
- OBJ-004: Update planner/adopter onboarding to propose optional agents and skills after stack materialization and require operator confirmation.

## Prior work and operator decisions

The vibe-coder text was generated in a separate, direct governance stage in this
conversation, not through a canonical development cycle. The operator approved
its text and authorized replacing its active task using sign_task; the prior
task was archived verbatim, not promoted. Do not claim its skipped reviews ran.
The existing untracked libraries/agents/vibe-coder.md is the approved input.
Remove its draft activation notice when it is actually wired; preserve its
operator-authority, explicit reviewer question, warning and suggested
escalation rather than mandatory handoff. Resolve any incompatible runtime
assumptions explicitly rather than claiming unsupported capabilities exist.

The operator explicitly requests a pause to validate the selected gates even
when the selector returns definite answers. Do not delegate until that approval.

## Acceptance criteria

1. Register and materialize vibe-coder as a user-facing agent with its own
   effective implementation/coordination permission profile. Honor project and
   systemic restrictions, task scope and harness limitations; do not claim
   instruction-only restrictions are native enforcement.
2. Keep the existing explicit, operator-confirmed component_agent_ids selection,
   allowing multiple component implementers; do not infer an implementer from
   language alone. Preserve validated skill recipients and supported harnesses.
3. After implement_stack, the common base comprises architect, vibe-coder,
   reviewer, reviewer-2, context-reviewer, feasibility-tester,
   solution-explorer, system-design-reviewer and security-reviewer.
   Any selected storage category adds dba-reviewer; any selected
   frontend_technology category adds screen-explorer and screen-design-reviewer.
   Deterministically deduplicate and materialize required role/stack skills.
   Preserve existing unrelated inventory and files; do not remove old agents.
4. Harpia dev setup uses the explicit approved pack: architect, vibe-coder,
   backend-developer, reviewer, reviewer-2, context-reviewer,
   feasibility-tester, solution-explorer, system-design-reviewer,
   security-reviewer, mcp-protocol-reviewer, cli-reviewer,
   filesystem-reviewer and qa-regression-reviewer. Presence does not imply
   execution in a task. Preserve setup preview, conflicts, repair, policy and
   identity behaviors except as necessary for the new selection.
5. Provide discoverable registered agents and an instance-bound additive
   materialization operation, exposing enough factual project state to
   distinguish materialized from not materialized without claiming a harness
   has reloaded or a role is launchable merely because a file or inventory
   entry exists. Use typed engine requests and thin MCP adapters, bounded
   writes and existing model and skill resolution, with deterministic results,
   safe conflict handling and retry behavior. Surface restart requirements.
   Preserve existing skill-binding completion constraints; do not silently
   bypass or rewrite bound skills.
6. Evolve planner, adopter and shared project-discovery guidance: retain
   stack/component confirmation and implement_stack; after materialization
   discover agents and skills, explain existing and recommended optional
   additions, obtain explicit operator confirmation before writes, and do not
   suggest that declining additions removes existing agents. If confirmed screen
   needs are not represented by frontend_technology, suggest the visual bundle
   in this complementary phase. Preserve context-reviewer handoff and truthful
   restart limitations. Do not infer APIs or skill binding features not present.
7. Agent availability, optional gates and models must remain distinct:
   materialized does not mean launched, selected or passed; select_gates retains
   its existing pending/unclear semantics and the architect must consider
   registered, project and actual harness availability. Do not silently drop
   selected unavailable gates.

## Non-goals

- No application source generation, dynamic plugin loading, automatic gate
  execution, automatic removal of existing agents, orphan cleanup, or destructive
  migrations. No new database, stack technologies, or forced one-agent-only
  selection. No unapproved extra screen inference from language alone.
- No rewriting past task history or directly modifying generated .opencode
  artifacts. Do not relax systemic safety or turn permission metadata into a
  claim of native enforcement.
- If an essential API, migration, ownership, or skill-binding design decision
  cannot be derived from approved decisions and existing contracts, stop and
  ask the operator rather than inventing it.

## Permitted implementation perimeter

- libraries/agents/registry.yml, vibe-coder.md, architect.md, planner.md and
  adopter.md; libraries/skills/project-discovery/SKILL.md.
- src/harpia/agents/, src/harpia/permissions/, relevant typed
  src/harpia/engine/ requests, dispatcher and use cases, relevant
  src/harpia/adapters/mcp/ modules, and src/harpia/config/project_config.py
  only as necessary to the approved materialization and inventory behavior.
- Declarative agent selection resources under libraries/agents/ and pyproject.toml
  only as needed for packaged resources; focused tests under tests/ for these
  paths, including new tests. No other application areas without authorization.
- The architect maintains this task body; final context-reviewer may edit
  .harpia/context/** only.

## Verification

Implementer: use TDD for behavior and run task-perimeter tests, not the complete
suite. Focused command:
`.venv/bin/python -m pytest -q tests/test_agent_registry.py tests/test_agent_loader.py tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_agent_routing_phase3.py tests/test_mcp_implement_stack.py tests/test_stack_integration_phase4.py tests/test_dev_setup.py tests/test_init.py tests/test_agent_skill_bindings.py tests/test_skill_binding_mcp.py tests/test_worktree_preparation.py tests/test_mcp_inventory.py`
Include any new focused test files in the implementer report and run them.
Cover storage-only, frontend-only, combined, no matching category, multiple
implementers, existing inventory, all three harnesses, pack exactness, safe
conflicts, repeatability, binding and restart limitations.

Architect complete-suite hard gate after implementation:
`.venv/bin/python -m pytest -q`
Record command, exit code, warnings, duration and limitations. Reviewers do not
rerun it by default. Freeze application and test files after it passes; any
subsequent change invalidates this evidence.

## Roles and gates

Implementer: backend-developer. Independent reviewers: reviewer and reviewer-2.
Optional gates: only registered and actually available optional gate IDs sent
to select_gates. The operator will validate the selection before delegation.
Final context-reviewer handoff follows review and operator disposition.

## Risks

Unsafe file replacement, permission widening, stale native artifacts,
skill-binding conflicts, unsupported hot reload, model drift, inconsistent
inventory, changed setup behavior, and inaccurate MCP/CLI contracts. Preserve
operator authority, report unavailable evidence, and never describe skipped
review or checks as passed.

## Gate selection and launch pause

Harpia MCP select_gates returned `selected` for this exact instance on
2026-12-19. Answers: system-design-reviewer=yes; qa-regression-reviewer=yes;
auth-and-secrets-reviewer=yes; filesystem-reviewer=yes; security-reviewer=yes;
http-api-reviewer=no; mcp-protocol-reviewer=no; dba-reviewer=no;
screen-design-reviewer=no; cli-reviewer=no; performance-reviewer=no;
concurrency-reviewer=no; observability-reviewer=no. No answers were unclear.
The operator explicitly requested to validate the gates before launch, so
implementation and review delegation are paused pending the operator's choice.

The operator then explicitly selected only `qa-regression-reviewer` and
`system-design-reviewer` for this cycle. The other suggested gates are
bypassed and must not be described as passed. This is the operator's final
gate selection for launch.

## Delegation recovery

The first `backend-developer` launch was cancelled before it produced an
implementation or completion report. No implementation evidence, test
evidence, or model attestation is claimed. Relaunch the same declared
`backend-developer` participant in this exact task instance with the same
scope and task perimeter.

## Architect hard-gate result

The architect-owned complete-suite command
`.venv/bin/python -m pytest -q` was run once after implementation. It reached
the 120-second execution limit and was terminated with exit code 143
(`SIGTERM`). Duration is recorded as the configured 120-second limit; no
passing suite result, warning inventory, or complete test count is claimed.
The suite hard gate failed, so reviewer and gate delegation is blocked pending
an authorized correction or an explicit operator decision about the timeout
verification. No application/test changes were made after this run.

The implementer subsequently updated `tests/test_agent_skill_bindings.py` to
add the approved vibe-coder skill mapping after its perimeter run found one
missing expectation. Focused validation of that file reported 10 passed, but
this post-suite test change invalidates the prior architect suite evidence.
The exact perimeter command was started again and remains incomplete. No
reviewer or gate may launch until the architect runs a new complete suite after
the latest test change.

## Architect hard-gate result after authorized rerun

The operator authorized a 45-minute rerun. The architect-owned command
`.venv/bin/python -m pytest -q` completed in 1206.79 seconds (20:06) with
exit code 1: 1803 passed, 2 failed, and 2 FastMCP deprecation warnings.
Failures:

- `tests/test_architect_cycle_contract.py::test_canonical_cycle_exposes_primary_agents_and_all_optional_gates`
  still expects the pre-vibe-coder primary tuple including unconditional
  `screen-explorer`; the approved selective design puts `vibe-coder` in the
  base and keeps screen exploration conditional.
- `tests/test_architect_cycle_contract.py::test_planner_and_adopter_bind_handoff_is_two_phase`
  expects the literal `explicit user confirmation`, which the updated
  planner/adopter wording does not contain.

The full-suite hard gate failed. Reviewers and selected gates remain blocked
pending an authorized correction. No passing complete-suite result is claimed.

## Authorized corrective scope

The operator authorized the same backend-developer instance to correct the
two hard-gate failures. The failures are contract-test drift, not an
authorization to broaden production scope:

1. Update `tests/test_architect_cycle_contract.py` to assert the approved
   selective primary contract: `vibe-coder` is part of the base primary set,
   while `screen-explorer` is conditional rather than unconditionally
   canonical. Preserve the separate 13-gate registry assertion unless the
   implementation contract proves it must change.
2. Update planner/adopter wording or the focused contract assertion so the
   approved requirement is explicit: the operator must provide explicit user
   confirmation before the relevant write. Do not weaken the confirmation
   behavior to satisfy a string-only test.

After the correction, rerun the focused failing tests and the declared
perimeter. The architect must then rerun the complete suite before any review
launch. No other production or test scope is authorized by this correction.

Correction evidence: the two failing contract tests passed (`2 passed, 4
deselected`), and the declared perimeter passed with `369 passed` and 2
FastMCP deprecation warnings in `871.22` seconds. The complete suite must be
rerun by the architect; no review launch is permitted before its result.

## Architect hard-gate result after correction

The architect-owned complete-suite command `.venv/bin/python -m pytest -q`
completed successfully after the authorized correction: exit code 0, `1805
passed`, 2 FastMCP deprecation warnings, duration `1001.86` seconds
(16:41). Application and test files are now frozen for review. Reviewers and
the two authorized gates may launch; any later application/test change
invalidates this suite evidence and requires another architect-owned run.

## Review launch model resolution

Immediately before review launch, `resolve_reviewer_models` returned exact
instance resolution for OpenCode with distinct semantics:

- `reviewer`: requested `mimo/mimo-V2.6-pro`, source `installation`,
  materialized status `matched`;
- `reviewer-2`: requested `openai/gpt-5.6-luna`, source `installation`,
  materialized status `matched`.

These are requested launch assignments; harness attestation will be recorded
only if the launch result exposes it. No family-diversity claim is made from
launch parameters alone.

The first explicit `reviewer` launch was rejected by the harness because
requested model `mimo/mimo-V2.6-pro` was unavailable. No reviewer report or
model attestation is claimed from that attempt. Relaunch the same declared
participant explicitly using the resolved assignment; if it fails again,
record `reviewer` as missing and disclose the limitation to the operator.

The explicit relaunch was rejected with the same harness-unavailable-model
error. `reviewer` is therefore recorded as missing for this launch; no
substitute model was used and no reviewer report or attestation is claimed.

`reviewer-2` completed an independent review but both participant submission
attempts were rejected by Harpia with `no valid signed current task` for the
exact instance. Local inspection still shows the signed v2 header and project
identity. No report was persisted and no finding or model attestation is
claimed from that participant. Relaunch the same declared participant for a
submission retry; if it fails again, record it as missing.

The explicit `reviewer-2` submission retry failed with the same exact-instance
task-resolution error. `reviewer-2` is recorded as missing for this cycle; no
receipt, persisted report, or model attestation is claimed. This does not
block promotion by itself, but the limitation must remain disclosed.

`system-design-reviewer` found two applicable findings, but its participant
submission was rejected before persistence with the same
`no valid signed current task` exact-instance error. No receipt or report is
claimed. Relaunch the same declared gate for a submission retry; if the error
persists, record the gate as missing with its identified findings unavailable
for consolidation.

The explicit `system-design-reviewer` retry failed with the same task-resolution
error. The gate is recorded as missing; its two identified findings are not
available for `resume_findings` consolidation because no report or receipt
exists. No gate pass or finding persistence is claimed.

The QA gate identified that its participant submission was blocked because the
task body heading was `## Scope and acceptance criteria`, while the review
context parser requires the exact `## Acceptance criteria` heading. The heading
was corrected in the task body without changing the signed header, application
files, or test files. QA finding `QA-LIST-PRIMARY-001` remains pending
submission: `list_agents` reports valid primary planner/adopter materializations
as unmaterialized. The gate's isolated custom acceptance, stack and rollback
checks passed; no repository tests were rerun by the gate.

After the heading correction, `qa-regression-reviewer` submitted successfully:
receipt outcome `created`, one finding `QA-LIST-PRIMARY-001`, submission hash
prefix `e563b943…2123`. The gate used isolated supplemental checks and relied
on the architect suite; it did not rerun repository tests.

The retried `reviewer-2` submission was accepted with outcome `created`, one
finding, and raw System One status `no_suspicion_detected`. The retried
`system-design-reviewer` submission was accepted with outcome `created`, two
findings, and raw System One status `no_suspicion_detected`. Neither reran
repository tests or read peer reports. `reviewer` remains absent because its
resolved model was unavailable in the harness.

## Consolidated deviation report

Present participants from `resume_findings`: `qa-regression-reviewer`,
`reviewer-2`, and `system-design-reviewer`. `reviewer` is missing because the
harness rejected its resolved model; no reviewer report is claimed.

### High — SYS-SELECTIVE-001

- Participant/source: `system-design-reviewer`, persisted report.
- Summary: `vibe-coder` is materialized with an implementation profile but
  without usable write scope.
- Violated criterion: acceptance criteria 1 and 5.
- Evidence: `express_implementation` requires task/component scopes, but the
  developer-pack and stack materializers do not provide those scopes for
  `vibe-coder`; the resulting OpenCode rules can deny edits and the semantic
  plan has no write paths.
- Cause/impact: the registry/profile mission and rendered permission plan
  disagree, so the activated user-facing agent is not operationally writable.
- Potential solution: define and pass an explicit bounded invocation scope for
  `vibe-coder` through both materialization paths, or expose it as
  non-launchable until such a scope exists.
- System One advisory: raw `no_suspicion_detected`, disposition `consistent`,
  no triage tags.

### Medium — QA-LIST-PRIMARY-001

- Participant/source: `qa-regression-reviewer`, persisted report.
- Summary: `list_agents` reports valid planner/adopter primary materializations
  as absent.
- Violated criterion: acceptance criterion 5.
- Evidence: planner/adopter initialization renders with `primary=True`, while
  discovery reconstructs the native definition with the default
  `primary=False`, yielding `materialized=false` for an inventory-backed file.
- Cause/impact: discovery cannot reliably distinguish materialized from
  registered-only state and may recommend an existing agent again.
- Potential solution: verify with the renderer/primary mode that owns the
  target, or represent materialization mode in factual state.
- System One advisory: raw `no_suspicion_detected`, disposition `consistent`,
  no triage tags.

### Medium — REV2-AGENT-MAT-001

- Participant/source: `reviewer-2`, corroborated by
  `system-design-reviewer` finding `SYS-SELECTIVE-002`; consolidated duplicate
  class, not a second independent deviation.
- Summary: additive materialization can report success while required skill
  files are conflicting, incomplete, missing, or drifted.
- Violated criteria: acceptance criteria 3 and 5.
- Evidence: existing skill targets are preserved without canonical byte/package
  verification; the agent inventory is written and discovery checks only the
  inventory plus agent definition bytes, not required skill artifacts.
- Cause/impact: an agent can appear materialized while its referenced skills
  are absent or operator-controlled, allowing an inconsistent agent state to
  be launched.
- Potential solution: verify every required skill package target before
  committing inventory and in discovery; fail safely or expose explicit
  incomplete/drift state without classifying the agent as complete.
- System One advisory: raw `no_suspicion_detected`, disposition `consistent`,
  no triage tags.

The consolidated report distinguishes the corroborating
`SYS-SELECTIVE-002` observation as duplicate of `REV2-AGENT-MAT-001`.
No finding is silently corrected, reprioritized, or accepted by this report.

The first advisory `harpia_review_findings` call returned
`human_review_required` with `finding_malformed` for all three positions
because the advisory payload omitted its required `content` field. It wrote
nothing and is not treated as advisory analysis. A corrected advisory call
with explicit content is being made; its result will be recorded separately.

The corrected advisory `harpia_review_findings` call completed write-free with
status `no_suspicion_detected` for all three consolidated findings. Each
finding had disposition `consistent`, no triage tags, no alerts, and no
automatic correction or promotion. This advisory result does not accept,
reject, correct, reprioritize, or promote any finding.

## Operator disposition

On 2026-12-19 the operator requested a corrective cycle for all three
confirmed deviations:

- `SYS-SELECTIVE-001` (High): vibe-coder lacks usable write scope.
- `QA-LIST-PRIMARY-001` (Medium): planner/adopter primary discovery is
  reported as unmaterialized.
- `REV2-AGENT-MAT-001` (Medium), corroborated by `SYS-SELECTIVE-002`:
  required skill drift/missing files can be reported as materialized.

These are accepted correction findings, not accepted residual risks. The
current task must be deprecated only after the final context-reviewer handoff,
then a new `kind: corrective` task must be signed with this task as its
immediate origin and only these finding IDs in its whitelist.
