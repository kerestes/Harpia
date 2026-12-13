---
signature_version: 2
task_id: HARPIA-SKILLS-DATABASE-REFINE-001
kind: standard
status: deprecated
date: '2026-12-03'
module: portable-skills
objective: Remove redundant database skill resources and refocus the remaining database
  skills on reusable domain knowledge.
scope_summary: Architect-authored database skill and registry changes for operator
  review.
keywords:
- database-skills
- governance
- skill-library
origin_task: null
replacement_task: HARPIA-SKILLS-DATABASE-REFINE-001-CORR-001
accepted_findings:
- database review needs actionable reasoning about schema consistency, established
  invariants, procedural sql, and business logic placement.
- the prior rewrite remained too procedural and generic; skills must teach useful
  database expertise, not task-control behavior.
result_summary: null
verification_summary: null
source_path: null
---
# Task: Refine database skills

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-SKILLS-DATABASE-REFINE-001
kind: governance
status: deprecated
date: 2026-12-03
module: portable-skills
objective: Remove redundant database skill resources and refocus the remaining database skills on reusable domain knowledge.
scope_summary: Architect-authored database skill and registry changes for operator review.
keywords:
  - database-skills
  - skill-library
  - governance
origin_task: null
replacement_task: HARPIA-SKILLS-DATABASE-REFINE-001-CORR-001
accepted_findings:
  - The prior rewrite remained too procedural and generic; skills must teach useful database expertise, not task-control behavior.
  - Database review needs actionable reasoning about schema consistency, established invariants, procedural SQL, and business logic placement.
result_summary: Operator requested a corrective rewrite; this original task is archived without treating its content as accepted.
verification_summary: null
source_path: null
```

The signature metadata above was prepared manually by the architect at the
operator's request because the `sign_task` function was unavailable when the
header was created. It is not represented as output from that function. The
function became available later in the session; the manually prepared header
was retained to follow the operator's request.

## Lifecycle events

```yaml
events:
  - type: operator_override
    date: 2026-12-03
    scope: The architect directly edits the specifically authorized portable database skills, their registry and documentation, and necessary agent skill bindings. Remove database-gate, data-modeling, and the database-specialist skill resource; retain the database-specialist agent.
    skipped:
      - delegated implementation agent
      - independent reviewer pair
      - optional gates
      - context-reviewer handoff
      - application behavior verification
    disposition: The initial rewrite was rejected by the operator. Archive this task without rewriting its history and use the corrective task for the requested content revision.
  - type: corrective_cycle
    date: 2026-12-03
    replacement_task: HARPIA-SKILLS-DATABASE-REFINE-001-CORR-001
    accepted_findings:
      - The prior rewrite remained too procedural and generic.
      - Database review needs actionable reasoning about schema consistency, established invariants, procedural SQL, and business logic placement.
```

## Status and authorization

- Status: deprecated
- Type: governance
- Authorization: The operator explicitly authorized architect-authored edits to the database skills, requested deletion of `database-gate`, `data-modeling`, and the `database-specialist` skill resource, and requested a stop for operator review on 2026-12-03.
- Origin task: none
- Replacement task: `HARPIA-SKILLS-DATABASE-REFINE-001-CORR-001`

## Objective

Remove the redundant generic database skill resources and reshape the retained
schema, transaction, and database-review skills as reusable domain expertise,
leaving task authorization and agent behavior to agent/project instructions.

## Context and approved decisions

- The operator clarified that `database-specialist` is an agent, not a skill;
  retain `libraries/agents/database-specialist.md`.
- Relational and document modeling have dedicated skills; remove the generic
  `data-modeling` skill.
- Retain `database-review` as the skill teaching database-task review.
- The operator requested the architect to make these edits directly and stop
  for operator review.

## Scope and non-goals

### Included

- Remove skill resources `database-gate`, `data-modeling`, and
  `database-specialist`.
- Refocus `schema-migrations`, `schema-migration-change`,
  `transactions-and-concurrency`, and `database-review`.
- Update skill and agent registries, agent bindings, library index, and the
  skill-count assertion as needed for consistency.

### Excluded

- Removing or changing the `database-specialist` agent.
- Application behavior or permission changes.
- Promotion, commit, or any further review cycle.

## Permitted files

- `.harpia/tasks/current.md`
- `libraries/skills/{database-gate,data-modeling,database-specialist}/SKILL.md`
- `libraries/skills/{schema-migrations,schema-migration-change,transactions-and-concurrency,database-review}/SKILL.md`
- `libraries/skills/registry.yml`
- `libraries/skills/README.md`
- `libraries/agents/{architect,database-specialist,database-reviewer}.md`
- `libraries/agents/registry.yml`
- `pyproject.toml`
- `tests/{test_skill_packaging,test_agent_skill_bindings}.py`

## Acceptance criteria

- [x] The three requested skill resources are absent from the portable registry and filesystem.
- [x] The database-specialist agent remains registered and has no binding to the deleted skill.
- [x] The database reviewer uses the retained database-review skill, with no dangling database-gate binding.
- [x] The four retained skills teach focused domain expertise rather than a generic task/agent procedure.
- [x] README, registry, agent bindings, package data, and packaged skill-count assertion agree.
- [x] Structural and focused verification results are recorded; no skipped review is described as passed.

## Verification

- Run focused skill registry/agent loading and packaging checks, plus `git diff --check`.
- Record exact commands and results after editing.

## Agents, reviewers, and context

- Implementer: architect, by explicit operator override
- Independent reviewers: skipped by explicit operator instruction to stop for operator review
- Optional gates selected by the operator: none
- Gate selections declined by the operator: none
- Context reviewer: skipped under the recorded override

## Worktree plan

Not parallelized.

## Risks and open decisions

No known unresolved design choice within the explicitly approved edit scope.

## Completion evidence

- `python3` structural registry check: exit 0; 79 registered skills, no missing skill resources, no agent bindings to unknown skills, and the `database-specialist` agent remains registered.
- `.venv/bin/pytest tests/test_skill_packaging.py tests/test_agent_registry.py tests/test_agent_skill_bindings.py tests/test_skill_loader.py -q`: exit 0; 30 passed.
- `git diff --check`: exit 0.
- Initial verification attempts were corrected: the first wheel build exposed obsolete explicit package-data entries for the deleted resources, and the first agent-binding test exposed outdated expected mappings. Removed the package-data entries and updated the test expectations; the final focused suite passed.
- `python` was unavailable and system `python3` did not have pytest; verification used the repository's `.venv`.
- The `sign_task` function became available after the manually prepared header was created; the architect retained that header per the operator's instruction and did not claim tool-generated signing.
- Full test suite, independent reviewers, optional gates, and context-reviewer handoff were not run under the explicit operator override.
- The project context still describes an 82-resource library and was not updated in this operator-bounded edit; it needs review before promotion.

## Deviation report and operator disposition

The requested direct architect edit bypassed delegated implementation,
independent review, optional gates, full application verification, and
context-reviewer handoff. These stages are recorded as skipped, not passed.
The operator rejected the initial content and requested a corrective rewrite.
This task is deprecated and replaced by
`HARPIA-SKILLS-DATABASE-REFINE-001-CORR-001`. Its original findings and evidence
remain preserved above.
