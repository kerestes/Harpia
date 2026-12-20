---
signature_version: 2
task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-002
kind: corrective
status: promoted
date: '2026-12-19'
module: agent and skill materialization
objective: Unify additive vibe-coder scope projection and prevent stack inventory
  commits over drifted required skills
scope_summary: Correct only SYS-CORR-SELECTIVE-001 and REV2-CORR-STACK-SKILL-001 across
  additive materialization and implement_stack skill integrity; preserve all prior
  selective materialization behavior
keywords:
- corrective-cycle
- materialize-agent
- skill-integrity
- vibe-coder
origin_task: .harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001.md
replacement_task: null
accepted_findings:
- rev2-corr-stack-skill-001
- sys-corr-selective-001
result_summary: Corrective cycle completed. The additive vibe-coder path now shares
  bounded task/component scope projection with stack/developer-pack/discovery paths,
  and implement_stack verifies existing required skill artifacts before inventory
  completion. No confirmed corrective findings remain.
verification_summary: 'Focused corrective perimeter: 196 passed in 255.91 seconds.
  Architect complete suite: .venv/bin/python -m pytest -q -> 1814 passed, 2 FastMCP
  deprecation warnings, exit code 0, 1045.46 seconds. reviewer-2, QA, and system-design
  reported no findings; no clean participant receipts exist because empty batches
  are rejected. reviewer was unavailable due resolved model unavailability. Context-reviewer
  validated final context diff; git diff --check passed. Limitations: no live concurrency,
  power-loss, TOCTOU, or harness-reload testing.'
source_path: .harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001.md
---

## Plan objectives

- OBJ-001: Apply the same bounded task/component scope projection to additive
  `materialize_agent` that is used by approved developer-pack and stack
  materialization for `vibe-coder`.
- OBJ-002: Make `implement_stack` verify preserved required skill artifacts
  against canonical package bytes before committing agent inventory or
  returning a complete success claim.

## Origin and accepted findings

This task is a new corrective cycle originating from
`.harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001.md`,
which was deprecated through a `promote_task` receipt after the operator
requested this new cycle. Accepted findings are exactly:

- `SYS-CORR-SELECTIVE-001` (Medium): additive `materialize_agent` resolves
  `vibe-coder` without task/component write scope.
- `REV2-CORR-STACK-SKILL-001` (Medium): `implement_stack` commits inventory
  while preserving drifted required skill artifacts.

## Acceptance criteria

1. `materialize_agent` uses the same centralized bounded scope projection as
   the developer-pack and `implement_stack` paths for `vibe-coder`. The
   effective plan, native rendering, and discovery predicate agree on the
   resulting write scope. Systemic denies remain unchanged; no unrestricted
   write or network capability is introduced.
2. `implement_stack` verifies every existing required skill artifact in each
   resolved plan against canonical package bytes before it commits
   `agent_inventory`. Drifted, incomplete, missing-when-required, symlinked,
   special, or unsafe existing targets fail closed without an inventory
   commit or complete-success claim. New planned targets remain eligible for
   the bounded transaction.
3. The shared verification behavior preserves operator-owned conflicting files
   without deleting or overwriting them, remains idempotent for canonical
   existing artifacts, and keeps bounded rollback/no-residue behavior.
4. OpenCode, Codex, and Claude Code paths remain covered. Existing selective
   stack routing, multiple component agents, Harpia pack, planner/adopter
   confirmation, skill binding, restart, and no-removal semantics remain
   unchanged.

## Non-goals

- No new agent, gate, stack technology, project-config schema, MCP request
  parameter, removal operation, orphan cleanup, hot reload, or unrelated
  permission redesign.
- Do not alter archived tasks or findings, weaken conflict handling, or
  silently overwrite operator-owned skill files.
- Do not use `python-implementer`. The implementer must be a **new
  `backend-developer` instance/session**, not a continuation of a previous
  implementer session.

## Permitted files

- `src/harpia/engine/use_cases/materialize_agent.py`
- `src/harpia/engine/use_cases/implement_stack.py`
- `src/harpia/engine/use_cases/list_agents.py` only if required to keep
  discovery aligned with the centralized scope/artifact predicate
- `src/harpia/agents/materialization.py` and/or
  `src/harpia/agents/planning.py` for shared scope projection
- `src/harpia/skills/materialization.py` for shared required-artifact
  verification
- focused tests for permission, agent materialization, stack materialization,
  skill materialization, MCP materialization, and rollback behavior
- this task body only; never edit the signed header

## Verification ownership

The new `backend-developer` instance runs TDD and only the focused correction
perimeter. Focused command:

`.venv/bin/python -m pytest -q tests/test_agent_selective_materialization.py tests/test_agent_permissions.py tests/test_agent_materialization.py tests/test_mcp_implement_stack.py tests/test_skill_materialization.py tests/test_skill_binding_mcp.py`

Add focused tests for additive vibe-coder scope and implement_stack drift/
partial/symlink conflicts. The architect owns the complete-suite hard gate:

`.venv/bin/python -m pytest -q`

Reviewers and gates do not rerun repository suites by default. Any application
or test change after a passing architect suite invalidates that evidence and
requires another architect-owned run.

## Participants and gates

Implementer: a new `backend-developer` session. The operator authorized only
the original specialized gates: `qa-regression-reviewer` and
`system-design-reviewer`; all other gates, including `security-reviewer`, are
bypassed for this cycle. The general reviewer pair remains normal, but the
prior `reviewer` model unavailability must be disclosed if it persists.

## Lifecycle events

```yaml
- type: corrective-cycle
  root_task_id: HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001
  origin_task: .harpia/tasks/past/2026-12-19-HARPIA-AGENT-SELECTIVE-MATERIALIZATION-001-CORR-001.md
  accepted_findings:
    - SYS-CORR-SELECTIVE-001
    - REV2-CORR-STACK-SKILL-001
```

## Gate selection and operator override

For this task, `select_gates` returned `qa-regression-reviewer` and
`security-reviewer` as `yes`, with no unclear answers. The operator explicitly
overrides that result and authorizes only the original gates:
`qa-regression-reviewer` and `system-design-reviewer`. `security-reviewer` and
all other gates are bypassed and must not be described as passed.

## Implementer verification

The new `backend-developer` instance completed RED/GREEN/REFACTOR for the
accepted corrections. The final focused command from this task completed with
`196 passed` in `255.91` seconds and no reported blockers. The architect
complete-suite hard gate remains pending; no reviewers or gates have launched.

## Architect hard-gate result

The architect-owned complete-suite command `.venv/bin/python -m pytest -q`
completed successfully: exit code 0, `1814 passed`, 2 FastMCP deprecation
warnings, duration `1045.46` seconds (17:25). Application and test files are
frozen for review; any later application/test change invalidates this evidence
and requires another architect-owned run.

Immediately before corrective review launch, live model resolution returned
OpenCode distinct semantics: `reviewer` requested
`mimo/mimo-V2.6-pro` from installation with materialized status `matched`;
`reviewer-2` requested `openai/gpt-5.6-luna` from installation with status
`matched`. Requested assignments are recorded; harness attestation is claimed
only if exposed. The prior availability failure for `reviewer` remains a
launch limitation to disclose.

The corrective `reviewer` launch was rejected again because
`mimo/mimo-V2.6-pro` is unavailable in the harness. No substitute model,
report, or attestation is claimed; `reviewer` is missing for this review.

`reviewer-2` completed a clean corrective review with no substantiated
findings for the two accepted corrections. No participant batch was submitted
because empty batches are rejected; no receipt exists. This is not a formal
participant pass. The review inspected malformed, drifted, symlinked, special,
missing, conflict, and rollback paths without rerunning repository tests or
using peer reports.

`qa-regression-reviewer` also reported no applicable findings and submitted no
empty batch, so no QA receipt exists. Its isolated checks for additive
vibe-coder scope/discovery, idempotency, conflict preservation, drifted/
symlinked/special skill targets, and bounded rollback all passed. Concurrency,
power-loss recovery, and live harness reload remain untested.

`system-design-reviewer` reported no confirmed findings and submitted no empty
batch, so no system-design receipt exists. It confirmed the centralized
vibe-coder scope projection and implement_stack skill-artifact verification
with isolated supplemental checks, while noting no live harness or
concurrency/TOCTOU testing.

`resume_findings` returned an empty participant list for this corrective task:
no participant report files were persisted. The three completed participants
reported clean outcomes directly; `reviewer` is missing due model
unavailability. No finding bundle exists to submit to advisory review, and no
finding is being silently treated as a formal participant pass.

## Operator approval

On 2026-12-19 the operator approved promotion of this corrective task with
the recorded limitations: unavailable `reviewer` model, no persisted
participant reports because completed participants found no findings and empty
batches are rejected, and no live concurrency, power-loss, TOCTOU, or harness
reload testing.
