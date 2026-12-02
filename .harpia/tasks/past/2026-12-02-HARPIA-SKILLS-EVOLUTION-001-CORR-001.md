---
signature_version: 1
task_id: HARPIA-SKILLS-EVOLUTION-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-02'
module: skills
objective: Replace the three generic A-prefixed skill rewrites with specific domain
  capabilities for ASP.NET Core MVC, API contract evolution, and software architecture,
  updating the architecture skill identity and all live references.
scope_summary: Rewrite three skills from concrete technical knowledge; rename architecture-governance
  to software-architecture and update source, registry, agent, package, README, test
  references; no reviews until operator approves task.
keywords:
- architecture-governance
- aspnet-core-mvc
- api-contract-change
- corrective
- software-architecture
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001.md
replacement_task: null
corrective_loop_subject: null
accepted_findings:
- harpia-skills-evolution-001-content-001
- harpia-skills-evolution-001-verification-001
result_summary: >-
  The operator accepted completion of the three-skill evolution with an explicit
  review and context-handoff bypass. No reviewers, optional gates, or context
  reviewer were run; this is operator-approved bypass, not independent review
  evidence.
verification_summary: >-
  Recorded verification remains: 281 tests passed; Ruff, mypy, wheel build, and
  git diff --check passed. These checks are historical evidence for that
  changeset; no fresh verification was run for this closure.
source_path: operator-correction-2026-12-02
---

# Task: specific A-prefixed skill correction

## Status and authorization

- Status: promoted by explicit operator bypass
- Type: corrective
- Authorization: `sim, e nao so isso, a escrita das skills ta uma merda. vc olha pra elas estao todas iguais. skills sao individuais, devem dizer o que o agente tem que fazer de forma especifica, nao pode ser tudo igual. vamos fazer assim, vamos arrumar por etapas, e quem vai arrumar é vc, nao é codigo é skill entao eu autorizo que vc mesmo faça essa atualizaçao. vamos começar pelas tres primeiras skills que começam com A, api contract, architecture, aspnet` (2026-12-02)
- Origin task: `.harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001.md`
- Replacement task: none

## Objective

Replace the previous generic rewrites with useful, specific capabilities for:

1. `api-contract-change`
2. `software-architecture` (renamed from `architecture-governance`)
3. `aspnet-core-mvc`

These skills teach domain knowledge and technical judgment. Agent instructions
own task lifecycle, authorization, active-task reading, delegation, and review
workflow; these lifecycle terms must not appear as skill prerequisites.

## Accepted findings from origin task

### HARPIA-SKILLS-EVOLUTION-001-VERIFICATION-001

The origin task failed `uv run ruff check .` with 11 E501 findings in
`tests/test_skill_content_contract.py`.

### HARPIA-SKILLS-EVOLUTION-001-CONTENT-001

The operator rejected the broad skill rewrite because the resulting skills were
materially too homogeneous and did not provide sufficiently individual
instructions for each skill.

## Context and approved decisions

- The origin task is deprecated but preserved unchanged except for its appended
  deprecation record.
- This is a governance-only content correction. No application source or MCP
  implementation changes are authorized.
- Portable skills remain harness-neutral, advisory, activation-specific, and
  non-authorizing.
- `api-contract-change` teaches API contract evolution and wire-contract
  compatibility, not task or agent workflow.
- `architecture-governance` is renamed to `software-architecture`; it teaches
  architectural principles, patterns, decoupling, SOLID, and tradeoffs, not
  task governance or implementation lifecycle.
- `aspnet-core-mvc` teaches substantive ASP.NET Core MVC knowledge and practices,
  without task lifecycle prerequisites or invented target versions/packages.
- The task-signing and MCP contract is not changed by this correction.
- The operator explicitly authorized the architect to edit the skill content
  directly instead of delegating the content change to an implementation agent.
- The direct-edit override includes renaming one skill identity and updating
  its live registry, agent, README, packaging, and test references. It does not
  authorize application changes or an MCP write tool.
- The operator did not authorize copying external skills. External references
  remain conceptual input only.
- Maintained content must remain in English.

Relevant sources:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001.md`
- `libraries/skills/README.md`
- `libraries/skills/registry.yml`
- `libraries/skills/api-contract-change/SKILL.md`
- `libraries/skills/software-architecture/SKILL.md`
- `libraries/skills/aspnet-core-mvc/SKILL.md`
- `tests/test_skill_content_contract.py`

## Scope and non-goals

### Included

- Rewrite the body and frontmatter descriptions of the three named skills with
  distinct domain knowledge, concrete principles, best practices, tradeoffs,
  and cautions.
- Rename `architecture-governance` to `software-architecture` and update every
  live source, registry, agent, package-data, README, and test reference.
- Remove all task-lifecycle prerequisites and instructions from these three
  skills; those belong to agent instructions.
- Replace generic template-driven assertions with focused content assertions
  for actual ASP.NET Core MVC, API evolution, and software architecture advice.
- Run focused tests, static checks, packaging, and complete tests as evidence.
- Do not launch any reviewer or gate until the operator explicitly approves the
  resulting task/change for review.

### Excluded

- Rewriting any other skill.
- Modifying `AGENTS.md`, task templates, MCP code, application code, or context.
- Adding a new skill, agent, dependency, command manifest, or plugin loader.
- Adding project-specific versions, endpoints, packages, budgets, or thresholds.
- Treating a skill description as permission to implement or change a contract.
- Copying text verbatim from skills.sh or a sibling repository.
- Creating frontend assets, screenshots, or browser evidence.

## Permitted files

- `libraries/skills/api-contract-change/SKILL.md`
- `libraries/skills/architecture-governance/SKILL.md`
- `libraries/skills/software-architecture/SKILL.md`
- `libraries/skills/aspnet-core-mvc/SKILL.md`
- `libraries/skills/README.md`
- `libraries/skills/registry.yml`
- `libraries/agents/architect.md`
- `libraries/agents/registry.yml`
- `pyproject.toml`
- `tests/test_skill_loader.py`
- `tests/test_agent_skill_bindings.py`
- `tests/test_skill_content_contract.py`
- `.harpia/tasks/current.md` for evidence and disposition only

The following paths are inherited from the origin task's already-present
changeset. They are preserved for review but were not newly modified by this
correction, except where explicitly listed above:

- `AGENTS.md`
- `.harpia/tasks/current.template.md`
- `templates/project/.harpia/tasks/current.template.md`
- `libraries/skills/README.md`
- the origin-modified `libraries/skills/*/SKILL.md` resources
- `tests/test_skill_content_contract.py`

Prohibited:

- All other `libraries/skills/**` resources
- All other `libraries/agents/**` resources
- `src/**`
- `.harpia/context/**`
- `.harpia/tasks/past/**`, `.harpia/tasks/future/**`, and
  `.harpia/tasks/backlog/**`
- secrets, `.env*`, `.git/**`, generated harness output, and application files

## Operator-directed scope amendment (2026-12-02)

The operator clarified that a skill teaches a capability; agent instructions
own task workflow. The operator authorized the architect to directly evolve the
three skill contents, rename `architecture-governance` to
`software-architecture`, and update every live registry, agent, README, test,
and package-data reference. This supersedes the earlier requirement to preserve
the architecture skill ID and the earlier workflow-oriented skill acceptance
criteria.

The architect is performing the content work directly because the prior
delegated semantic-writing approach did not meet the operator's quality bar.
No implementation agent, reviewers, or gates are to be launched until the
operator approves the resulting task/change for review. Verification needed to
author and check the skill changes may be run and reported; it is not review or
promotion.

## Corrective procedure

Because the operator explicitly authorized direct architect editing, no
implementation agent is called for this correction. The architect must still
work test-first for the structural contract:

1. Inspect the three current skills, registry metadata, README rows, and
   structural test.
2. Extend or add only focused assertions needed to prove that the three skills
   have distinct, responsibility-specific content. Record RED and its exit code.
3. Rewrite the three skills independently, starting from their actual
   responsibility rather than a shared generic template. Record GREEN and its
   exit code.
4. Reformat the Ruff-failing test lines without weakening assertions. Record
   the focused test and Ruff results.
 5. Compare the three skill contents for accidental duplication. Replace
    generic workflow language with capability-specific technical knowledge.
 6. Run the declared focused and complete verification commands.
 7. Record the direct-edit override and skipped implementation-agent stage.
 8. Do not launch reviewers, gates, or context review until the operator
    explicitly approves the resulting task/change for review.

## Skill-specific acceptance criteria

### `api-contract-change`

- [ ] Teaches concrete HTTP contract evolution: resource identifiers, method
      semantics, status codes, representations, errors, pagination, idempotency,
      compatibility, and deprecation considerations.
- [ ] Separates wire-contract decisions from server implementation details.
- [ ] Distinguishes additive, behavior-compatible, breaking, and unknown-risk
      changes without assuming a versioning strategy or deprecation window.
- [ ] Applies these concepts to existing contract and consumer evidence without
      requiring an active-task workflow.
- [ ] Does not impose OpenAPI, REST, GraphQL, or an error format when the
      existing interface does not use or approve it.

### `software-architecture`

- [ ] Teaches architectural reasoning: cohesion, coupling, module boundaries,
      stable interfaces, dependency direction, SOLID principles, and
      ports-and-adapters / layered / modular-monolith tradeoffs.
- [ ] Explains patterns as problem/forces/consequences options; does not promote
      patterns, services, abstractions, or SOLID refactors as goals by
      themselves.
- [ ] Includes concrete architectural smells and corrective heuristics, such as
      business rules in transport adapters, dependency cycles, shared mutable
      ownership, and abstractions without real variation.
- [ ] Preserves project-specific approved constraints as context, not universal
      instructions for every recipient.
- [ ] Contains no task-lifecycle instructions or active-task prerequisites.

### `aspnet-core-mvc`

- [ ] Teaches concrete MVC behavior and best practices for controllers/actions,
      route selection, model binding, validation, results, filters, DI,
      middleware order, Razor views, antiforgery, authorization, async I/O,
      cancellation, and MVC testing.
- [ ] Distinguishes MVC views from controller-based Web APIs, Razor Pages,
      Minimal APIs, and Blazor, and directs to the matching capability.
- [ ] Gives actionable cautions such as preventing overposting with input/view
      models, enforcing authorization server-side at resource access, preserving
      Razor output encoding, respecting response-started semantics, and avoiding
      sync-over-async/fire-and-forget request work.
- [ ] Uses the actual target framework and current project conventions for
      version-specific choices; does not prescribe a version or package.
- [ ] Contains no task-lifecycle instructions or active-task prerequisites.

### Structural and regression criteria

- [ ] The three skill bodies teach materially different domain knowledge, not
      merely similarly structured workflows with different nouns.
- [ ] Their README descriptions match their frontmatter descriptions.
- [ ] The renamed software-architecture identity has updated live references in
      the skill registry, architect bindings, README, tests, and package data.
- [ ] No live references to the old skill ID remain outside immutable task
      history.
- [ ] `tests/test_skill_content_contract.py` has no Ruff E501 findings.
- [ ] Existing skill loading, packaging, task signing, and MCP signing tests
      remain green.
- [ ] No file outside the amended correction whitelist is changed.

## Verification

Focused checks:

- `uv run pytest tests/test_skill_content_contract.py`
- `uv run pytest tests/test_skill_loader.py tests/test_agent_skill_bindings.py`
- `uv run ruff check tests/test_skill_content_contract.py`
- `git diff --check`

Complete declared checks:

- `uv run pytest tests/test_skill_loader.py tests/test_skill_packaging.py`
- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py`
- `uv run ruff check .`
- `uv run mypy`
- `uv run pytest`
- `uv build --wheel --out-dir /tmp/opencode/harpia-skills-correction-build`
- `git diff --check`

The architect must record exact commands, exit codes, warnings, runtime, and
limitations. A successful focused test does not replace complete verification.

## Agents, reviewers, and context

- Direct implementation override: the architect edits the three skill files
  directly as explicitly authorized by the operator.
- Skipped implementation stage: `python-implementer` is not called for this
  correction. This is a recorded operator override, not implementation-agent
  evidence.
- Independent reviewers: `reviewer` and `reviewer-2`, but do not launch until
  the operator explicitly approves the resulting task/change for review.
- Optional gates: `mcp-specialist` and `qa-engineer` remain unlaunched and also
  require that explicit operator approval.
- No security, database, or catalog gate is selected.
- Context reviewer: do not launch until the operator authorizes review/final
  handoff; it may edit only `.harpia/context/**`.
- Model-family diversity must be disclosed; no cross-family claim is allowed
  when the available identities are unknown or identical.

## Worktree plan

Not parallelized. The three skills and their shared README/test contract are a
single correction boundary owned by the architect.

## Risks and open decisions

- The content must be portable while giving concrete, domain-specific technical
  guidance.
- The renamed skill requires complete live-reference and package-data updates.
- If any requested behavior requires MCP, permission, application, or registry
  changes, stop and report a deviation rather than broadening the correction.

## Completion evidence

### Direct-edit override

- The operator explicitly authorized the architect to edit the three named
  skill resources directly.
- Skipped implementation stage: `python-implementer` was not called.
- No application files, MCP implementation, registry schema, or context files
  were changed by this correction. The skill registry entry and skill ID
  references were updated as explicitly authorized.
- Independent reviewers, selected gates, and context review remain unlaunched
  pending explicit operator approval.

### Architect verification

- `uv run pytest tests/test_skill_content_contract.py tests/test_skill_loader.py
  tests/test_agent_skill_bindings.py tests/test_skill_packaging.py` — exit 0;
  31 passed.
- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py` —
  exit 0; 14 passed.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0; no issues in 70 source files.
- `uv run pytest` — exit 0; 281 passed in 15.60 seconds.
- `uv build --wheel --out-dir
  /tmp/opencode/harpia-skills-domain-capabilities-build` — exit 0; wheel
  built with `software-architecture` at its new installed path.
- `git diff --check` — exit 0.
- Structural inspection confirmed no active-task or lifecycle prerequisites in
  the three selected skills and no old skill identity references in live
  library, agent, package, or test configuration. Immutable task history
  remains unchanged.

No reviewer, gate, context reviewer, or promotion was launched. The operator
required explicit approval of the resulting task/change before any review.

## Deviation report and operator disposition

No implementation deviation was observed within the directly authorized scope.
Independent review and operator disposition remain pending.

## Operator-approved closure override (2026-12-02)

The operator explicitly authorized closing this task as promoted without the
previously pending review cycle or context-reviewer handoff, then opening the
backend-skill continuation. This bypass is not evidence that independent
reviewers, optional gates, or context review ran or passed. The verification
listed above is the historical verification already recorded for the completed
three-skill changeset.
