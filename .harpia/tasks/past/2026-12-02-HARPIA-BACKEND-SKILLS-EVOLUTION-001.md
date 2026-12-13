---
signature_version: 2
task_id: HARPIA-BACKEND-SKILLS-EVOLUTION-001
kind: continuation
status: promoted
date: '2026-12-02'
module: skills
objective: Replace the five generic backend skill procedures with distinct, useful
  backend capabilities and clarify their boundaries, without changing application
  behavior or launching reviews.
scope_summary: Rewrite backend-development, backend-architecture, backend-api-contracts,
  backend-validation-and-errors, and backend-testing; update their README entries
  and focused content contracts; architect edits directly; stop for operator review.
keywords:
- backend-skills
- continuation
- domain-capabilities
- skill-content
origin_task: .harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001-CORR-001.md
replacement_task: null
accepted_findings: []
result_summary: Promoted with operator-accepted residual findings M1, M2, and L1-L3.
  README-wide skill refactoring is deferred; development-repository lifecycle-event
  gaps and record/example inconsistencies are accepted. No corrective edits were made.
verification_summary: 'Implementation and full verification passed: 31 focused signer/MCP/template
  tests; 269 full-suite tests; Ruff; mypy (70 source files); wheel build; and git
  diff --check. Reviewer, reviewer-2, QA, catalog-curator, and context-reviewer handoffs
  completed. The context diff was inspected.'
source_path: operator-directed-backend-skill-evolution-2026-12-02
---

# Task: backend skill capabilities

## Status and authorization

- Status: promoted
- Type: continuation
- Authorization: `perfeito pode fazer` (2026-12-02), following approval of the
  five-skill backend evolution proposal.
- Direct-edit authorization: the operator explicitly directed the architect to
  edit the skills directly and not call the developer agent, because delegation
  loses context.
- Review disposition: the operator explicitly declined a review cycle for this
  stage. After implementation and verification, stop and report for operator
  inspection. Do not launch reviewers, optional gates, or context reviewer.
- Origin task: `.harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001-CORR-001.md`
- Replacement task: none
- The preceding three-skill task was closed as promoted by explicit operator
  bypass of its pending reviews and context handoff. Its skipped stages are
  recorded in that archived task and are not represented as completed evidence.

## Objective

Rewrite the five backend skills so each teaches its own backend capability,
technical judgment, practices, trade-offs, and points of attention rather than
repeating one generic governance procedure.

## Context and approved decisions

- Skills teach domain capability. Agent instructions own authorization, task
  lifecycle, context loading, delegation, and review workflow.
- Do not add active-task prerequisites or agent-cycle instructions to these
  skills.
- Preserve the five skill IDs and current classifications/activations.
- Keep backend API implementation/translation guidance distinct from the
  externally observable wire-contract evolution guidance in `api-contract-change`.
- Keep backend-specific architecture boundaries distinct from general
  architectural principles in `software-architecture`.
- Do not change application behavior, supported frameworks, permission
  semantics, agent roles, or skill composition policy.
- All maintained repository content remains in English.

## Scope and non-goals

### Included

- Rewrite:
  - `backend-development` as framework-neutral backend implementation knowledge.
  - `backend-architecture` as concrete backend boundary and responsibility
    reasoning, without duplicating generic architecture principles.
  - `backend-api-contracts` as server-side contract translation and mapping,
    complementary to wire-contract evolution.
  - `backend-validation-and-errors` as boundary validation, domain invariants,
    failure classification, and safe error mapping.
  - `backend-testing` as backend test-boundary selection, determinism, and
    meaningful coverage guidance.
- Update the five corresponding README descriptions.
- Replace generic backend assertions in the structural content test with
  assertions for each skill's distinctive technical content.
- Preserve all five IDs, directories, registry metadata, role bindings, and
  package-data paths.

### Excluded

- Rewriting any skill outside the five listed above.
- Renaming, merging, deleting, or changing the activation/classification of any
  backend skill.
- Changing `libraries/agents/backend-developer.md`, registries, package
  metadata, or application code.
- Adding or selecting frameworks, packages, endpoints, error formats, test tools,
  numeric budgets, or project conventions not supported by the repository.
- Launching an implementation agent, reviewers, optional gates, or a context
  reviewer.
- Promoting this task after verification; stop for operator inspection.

## Permitted files

- `libraries/skills/backend-development/SKILL.md`
- `libraries/skills/backend-architecture/SKILL.md`
- `libraries/skills/backend-api-contracts/SKILL.md`
- `libraries/skills/backend-validation-and-errors/SKILL.md`
- `libraries/skills/backend-testing/SKILL.md`
- `libraries/skills/README.md`
- `tests/test_skill_content_contract.py`
- `.harpia/tasks/current.md` for evidence and disposition only

All other paths are out of scope. The worktree contains inherited unreviewed
changes from earlier skill work; do not revert or expand them. Verify that only
the permitted paths are newly changed by this stage.

## Acceptance criteria

### `backend-development`

- Teaches backend implementation concerns, such as request-to-use-case flow,
  composition and dependency ownership, side-effect boundaries, and framework
  neutrality, with concrete guidance rather than a task workflow.
- Does not duplicate the detailed architecture, API, validation, or testing
  content owned by the other skills.

### `backend-architecture`

- Teaches backend-specific responsibility boundaries among transport, app
  services/use cases, domain rules, persistence, and external integrations.
- Explains dependency direction, transaction ownership, and synchronous versus
  asynchronous integration trade-offs where relevant.
- Does not repeat generic SOLID, pattern catalogs, or project-governance rules.

### `backend-api-contracts`

- Focuses on mapping external request/response semantics to internal application
  contracts, including DTO boundaries, field ownership, status/result mapping,
  and compatibility considerations.
- Clearly complements rather than duplicates `api-contract-change`.
- Does not prescribe an API style, schema tool, versioning policy, or error
  representation.

### `backend-validation-and-errors`

- Distinguishes parsing/binding failures, input validation, domain invariants,
  expected operational failures, and unexpected faults.
- Teaches where to validate, how to preserve useful internal classification, how
  to map safe public errors, and what must not leak.
- Does not dictate a particular framework, exception hierarchy, or response
  format.

### `backend-testing`

- Teaches how to choose unit, adapter/integration, and contract tests based on
  the behavior and boundary under test.
- Covers deterministic external-boundary doubles, meaningful assertions,
  failure-path coverage, and the limitations of each test level.
- Does not merely restate generic testing requirements or prescribe an
  unverified test stack.

### Shared structural criteria

- The five skills have materially distinct technical content and are not
  generated from a shared procedure/stop/handoff template.
- None treats an active task, approval, delegation, review, or task whitelist as
  a skill prerequisite.
- README descriptions correspond to the revised frontmatter descriptions.
- The content test asserts capability-specific concepts and avoids applying the
  same operational-template assertions to these five skills.
- Skill IDs, registry entries, role bindings, and package paths remain unchanged.

## Verification

Run and record exact results, warnings, and limitations:

- `uv run pytest tests/test_skill_content_contract.py`
- `uv run pytest tests/test_skill_loader.py tests/test_agent_skill_bindings.py tests/test_hierarchical_skill_planning.py tests/test_skill_packaging.py`
- `uv run ruff check tests/test_skill_content_contract.py`
- `uv run ruff check .`
- `uv run mypy`
- `uv run pytest`
- `uv build --wheel --out-dir /tmp/opencode/harpia-backend-skills-build`
- `git diff --check`

Verification is not a review or promotion. After reporting the evidence, stop for
the operator's inspection.

## Agents, reviewers, and context

- Implementer: architect direct-edit override; do not call `backend-developer`
  or another implementation agent.
- Independent reviewers: explicitly bypassed by the operator for this stage.
- Optional gates: none selected; explicitly bypassed with the review cycle.
- Context reviewer: explicitly bypassed with the review cycle.
- Record these as skipped stages, not successful reviews or handoffs.

## Worktree plan

Not parallelized. The five skills and their shared README/content-test contract
form one bounded writing stage.

## Risks and open decisions

- `backend-api-contracts` may overlap `api-contract-change`; keep one about
  server-side translation and the other about observable contract evolution.
- `backend-architecture` may overlap `software-architecture`; retain its
  backend boundary focus and avoid generic pattern advice.
- Do not reduce or merge the five resources in this stage. Any later consolidation
  requires separate operator approval based on the rewritten content.

## Completion evidence

- The architect directly rewrote all five skill bodies; `backend-developer` was
  not called, as explicitly directed.
- The five README descriptions were synchronized with skill frontmatter.
- The generic backend content assertions were replaced by distinct capability
  assertions; other Phase 3 skills retain their existing contract assertions.
- Preliminary `uv run pytest tests/test_skill_content_contract.py` failed on
  mismatched assertion terms and the repository's no-`skills.sh`-in-skill-body
  rule. After correction, the final focused suite passed:
  `uv run pytest tests/test_skill_content_contract.py tests/test_skill_loader.py
  tests/test_agent_skill_bindings.py tests/test_hierarchical_skill_planning.py
  tests/test_skill_packaging.py` — exit 0; 39 passed.
- `uv run ruff check tests/test_skill_content_contract.py` — exit 0.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0; no issues in 70 source files.
- `uv run pytest` — exit 0; 281 passed in 15.48 seconds.
- `uv build --wheel --out-dir /tmp/opencode/harpia-backend-skills-build` —
  exit 0; wheel built successfully and included all five registered skill
  resources.
- `git diff --check` — exit 0.
- Structural inspection found no task lifecycle or active-task prerequisites
  in the five rewritten skill bodies. IDs, registry activations, role bindings,
  and package paths were not changed.
- Research informed the content, without copying external text: OWASP input
  validation/error/logging guidance; Microsoft Architecture Center backend/API
  guidance; Martin Fowler testing strategy and contract-test material; and
  skills.sh examples for backend/testing and integration-contract-testing.
- The operator explicitly directed the architect to stop after editing and
  verification for direct operator inspection. No implementation agent,
  reviewer, optional gate, context reviewer, or promotion was launched.

## Deviation report and operator disposition

No independent review was requested. Operator inspection and disposition are
pending; this task remains `decision-pending` and is not promoted.

## Operator-approved task-authoring continuation (2026-12-02)

The operator authorized a further continuation within this same task. The
`corrective_loop_subject` field is to be removed from the task-signature
contract; correction lineage and operator bypasses are separate lifecycle
records, not signed-header metadata. Reopen this task while making that change.

The architect remains the normative owner of the MCP call: no `sign_task` call
during planning; after explicit authorization and active-task conflict checks,
call Harpia's MCP `sign_task` before the first task-file write. Use its returned
header and stop without writing if the call fails.

### Lifecycle normalization

- Corrective cycles are represented by task kind, immediate `origin_task`,
  accepted finding IDs, and the previous task's `replacement_task`. A cycle
  count is derived from that lineage; do not store a mutable counter or reuse
  `corrective_loop_subject`.
- Explicit operator bypasses are recorded as structured lifecycle events in
  the task body, separate from the signed header. Each event records event type,
  authorization date and reference, scope, skipped stages/checks, and reason.
- `sign_task` signs/serializes only header metadata. It does not authorize,
  write task files, or sign lifecycle events. The lifecycle event block is a
  future-search-friendly authoring convention, not a currently enforced MCP
  schema.
- Historical archived version-1 tasks remain unchanged. The current task and
  templates move to signature version 2 with `corrective_loop_subject` removed.

### Additional permitted files

- `libraries/skills/task-authoring/SKILL.md`
- `libraries/agents/architect.md`
- `.harpia/tasks/current.template.md`
- `templates/project/.harpia/tasks/current.template.md`
- `src/harpia/tasks/signing.py`
- `tests/test_task_signing.py`
- `tests/test_mcp_task_signing.py`
- `tests/test_init.py` for structural task-template metadata checks only

The MCP adapter contract is not expanded: `corrective_loop_subject` is not
currently an MCP input, so no MCP server, contract, or translator code change is
authorized or needed.

### Additional acceptance criteria

- Planning remains read-only. The canonical architect cycle places the MCP
  signing call after authorization and conflict checks and before file creation.
- `task-authoring` distinguishes the architect's authority and call timing from
  the skill's guidance on metadata, lineage, structured lifecycle events, and
  returned-header handling.
- `sign_task` metadata and serialized header no longer contain
  `corrective_loop_subject`; the signature schema version is 2. Past archived
  version-1 task records are not rewritten.
- Both task templates use the same version-2 header contract and provide a
  structured `Lifecycle events` body section for corrective-cycle and
  operator-bypass records.
- Tests verify signer/MCP serialization behavior and structured template
  metadata, not prose or skill meaning. No text-search assertions are added.
- No reviewer, optional gate, or context reviewer is launched; stop for direct
  operator assessment as already authorized for this task.

### Additional verification

- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py`
- `uv run pytest tests/test_init.py`
- `uv run pytest`
- `uv run ruff check .`
- `uv run mypy`
- `uv build --wheel --out-dir /tmp/opencode/harpia-task-authoring-build`
- `git diff --check`

Record exact results and limitations. No implementation agent is to be called.

## Operator-approved testing-skill continuation (2026-12-02)

The operator explicitly authorized continuing this same skill-evolution task by
appending a testing-related scope. Do not create a replacement task. The task is
reopened as active, and this continuation supersedes the earlier requirement to
assert backend skill concepts through keyword searches. Skills must be evaluated
by human reading; automated tests must not use wording, phrases, or semantic
content assertions as proxies for skill quality.

The operator's direct-edit and review dispositions continue to apply: the
architect edits the resources directly, does not call an implementer, does not
launch independent reviewers, gates, or context reviewer, and stops after
verification for direct operator assessment. These are explicit skipped stages,
not review evidence.

### Continuation objective

Organize the testing-related skills around distinct testing capabilities,
improve their technical guidance, separate testing design from TDD and
verification workflow, and remove tests that try to validate skill meaning by
matching text.

### Continuation decisions and boundaries

- Rename `backend-testing` to `testing-strategy`; merge useful
  `qa-engineering` guidance into this cross-cutting strategy skill and remove the
  redundant resource.
- Keep `test-driven-development` as a distinct method. Make it available as a
  role-bound definition to implementation agents so its guidance accompanies
  Harpia's existing TDD requirement for behavior changes.
- Keep `frontend-testing` focused on observable frontend behavior, and
  `persistence-testing` focused on real persistence semantics and disposable
  test data.
- Give `playwright-browser-testing` browser-automation expertise and
  `visual-regression-testing` visual-comparison expertise; their bodies must no
  longer duplicate one another or generic frontend procedure.
- Keep `verification` focused on evidence quality rather than task lifecycle.
  Keep `qa-gate` focused on substantive quality assessment; agent files remain
  the owner of authorization, active-task reading, and review workflow.
- Leave `concept-testing` and `database-review` unchanged: they are bounded
  experimentation and read-only review capabilities, not test-design skills.
- No fixed test pyramid ratio, coverage threshold, or new testing framework is
  introduced.
- Update factual context documents for the skill count/role-selection changes.
  The operator's explicit context-review bypass remains in force; the architect
  will make only the directly affected factual updates and report them.

### Continuation scope and permitted files

- `libraries/skills/backend-testing/SKILL.md` (rename source)
- `libraries/skills/testing-strategy/SKILL.md` (rename destination)
- `libraries/skills/qa-engineering/SKILL.md` (merge and remove)
- `libraries/skills/test-driven-development/SKILL.md`
- `libraries/skills/frontend-testing/SKILL.md`
- `libraries/skills/persistence-testing/SKILL.md`
- `libraries/skills/playwright-browser-testing/SKILL.md`
- `libraries/skills/visual-regression-testing/SKILL.md`
- `libraries/skills/verification/SKILL.md`
- `libraries/skills/qa-gate/SKILL.md`
- `libraries/skills/README.md`
- `libraries/skills/registry.yml`
- `libraries/agents/backend-developer.md`
- `libraries/agents/frontend-developer.md`
- `libraries/agents/database-specialist.md`
- `libraries/agents/qa-engineer.md`
- `libraries/agents/registry.yml`
- `pyproject.toml`
- `tests/test_skill_content_contract.py` (remove text-semantic tests)
- `tests/test_skill_loader.py`
- `tests/test_agent_skill_bindings.py`
- `tests/test_hierarchical_skill_planning.py`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `.harpia/tasks/current.md` for this continuation and evidence only

No application behavior, permission profile, harness behavior, or test
framework is in scope. All other paths remain excluded. Preserve unrelated
inherited worktree changes.

### Continuation acceptance criteria

- The testing skills each teach a distinct capability; none is merely a
  lifecycle/checklist copy of another.
- TDD guidance teaches behavior-first, small Red–Green–Refactor cycles, including
  verifying that RED failed for the intended behavioral reason and refactoring
  only after GREEN.
- `testing-strategy` relates a claim and risk to an observable behavior and an
  honest test boundary; it rejects tests that only confirm mocks or internal
  implementation details and does not impose level ratios.
- Persistence, frontend, browser, and visual-regression guidance covers its own
  technical boundary and does not duplicate another skill's remit.
- `verification` and `qa-gate` do not duplicate agent authorization or task
  workflow instructions.
- The old `qa-engineering` identity is removed from the registry, README,
  package data, and all live bindings; its useful technical material is merged
  into `testing-strategy`.
- `test-driven-development` is a `definition` skill activated for `role` and is
  included in backend, frontend, and database implementation role bindings.
- Existing IDs and activations for unrelated skills remain unchanged.
- Automated tests verify skill registry/loading/composition/packaging and role
  binding behavior only. Remove keyword, phrase, section-name, and prose
  assertions for skill semantics. Do not add replacement text-matching tests.
- The factual context accurately reports the new registered-resource count and
  role-binding behavior.

### Continuation verification

- `uv run pytest tests/test_skill_loader.py tests/test_agent_skill_bindings.py tests/test_hierarchical_skill_planning.py tests/test_skill_packaging.py`
- `uv run ruff check .`
- `uv run mypy`
- `uv run pytest`
- `uv build --wheel --out-dir /tmp/opencode/harpia-testing-skills-build`
- `git diff --check`

Record exact results and limitations. No reviewer, optional gate, context
reviewer, or promotion is authorized for this continuation. Stop after the
verification report for operator assessment.

### Continuation completion evidence

- Renamed `backend-testing` to `testing-strategy`; merged useful
  `qa-engineering` guidance into this cross-cutting strategy skill and removed
  the redundant resource.
- Rewrote `test-driven-development`, `frontend-testing`,
  `persistence-testing`, `playwright-browser-testing`,
  `visual-regression-testing`, `verification`, and `qa-gate` as distinct
  capabilities rather than repeated task workflows.
- Changed TDD from a task-contextual resource to a role-activated definition
  bound to backend, frontend, and database implementation agents. Bound
  `testing-strategy` to those roles and the QA agent.
- Removed `tests/test_skill_content_contract.py`, which asserted skill meaning
  through exact phrases and semantic keyword lists. Kept loader, role binding,
  composition, and packaging tests, which verify resource and selection
  behavior.
- Reduced the registry to 84 resources and updated README, package data,
  references, and factual project context.
- Focused verification:
  `uv run pytest tests/test_skill_loader.py tests/test_agent_skill_bindings.py
  tests/test_hierarchical_skill_planning.py tests/test_skill_packaging.py` —
  exit 0; 27 passed.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0; no issues in 70 source files.
- `uv run pytest` — exit 0; 269 passed in 15.08 seconds.
- `uv build --wheel --out-dir /tmp/opencode/harpia-testing-skills-build` —
  exit 0; wheel built successfully and included the renamed resource and
  revised testing skills.
- Structural inspection confirmed 84 valid registered resources, synchronized
  README descriptions, role bindings, package data, and no live references to
  `backend-testing` or `qa-engineering`.
- `git diff --check` — exit 0.
- The architect updated the factual resource count and TDD role-selection
  decision in the four affected context documents. The operator's explicit
  context-review bypass remains in effect; no context reviewer was called.
- No implementer, independent reviewer, optional gate, context reviewer, or
  promotion was launched. The operator will assess the changes directly.

## Operator-approved task-authoring and signature continuation (2026-12-02)

The operator authorized this continuation in the same task and explicitly
approved removing `corrective_loop_subject` from the task-signature contract.
Do not create a replacement task. The field is not lifecycle history: the
header signs task metadata; corrective cycles and bypass events are separate
task-body records.

### Included work

- Remove `corrective_loop_subject` from `TaskDraft`, `TaskSignature`, signature
  metadata serialization, and the current task header.
- Bump the serialized signature schema from version 1 to version 2. Preserve
  archived version-1 task files unchanged.
- Expand `task-authoring` with the supported MCP header contract, task lineage
  rules, and a machine-readable `Lifecycle events` convention for corrective
  cycles and operator bypasses.
- Keep authorization and invocation timing normative in the architect agent:
  no signing during planning; after explicit authorization and conflict checks,
  call the MCP tool before writing a new task. An approved append to the same
  task preserves the existing identity.
- Update both task templates to signature version 2 and add the structured
  lifecycle-event section.
- Add a structured bypass event to this task for the explicitly authorized
  direct-edit/no-review disposition.
- Do not add a new MCP argument for lifecycle events. The current MCP tool does
  not accept `corrective_loop_subject` and need not change; lifecycle entries
  remain task-body data for a future history-search capability.

### Additional permitted files

- `libraries/skills/task-authoring/SKILL.md`
- `libraries/agents/architect.md`
- `.harpia/tasks/current.template.md`
- `templates/project/.harpia/tasks/current.template.md`
- `src/harpia/tasks/signing.py`
- `tests/test_task_signing.py`
- `tests/test_mcp_task_signing.py`
- `tests/test_init.py` for structural task-template metadata checks only
- `.harpia/tasks/current.md` for the version-2 header and lifecycle event

### Additional acceptance criteria

- The planning phase performs no MCP signing call or task-file write.
- The authorized architect cycle checks conflicts, prepares compact metadata,
  calls Harpia MCP `sign_task`, uses the returned header first, and writes no
  task file if signing fails. The task body is never sent to the tool.
- The MCP operation is described accurately as metadata normalization and
  header serialization, not authorization, filesystem writing, or
  cryptographic signing.
- New task headers are version 2 and omit `corrective_loop_subject`. Historical
  version-1 records are not rewritten.
- Corrective cycles are countable from stable task lineage and a
  `corrective-cycle` lifecycle event with root task, immediate origin, and
  accepted findings. No manually maintained cycle counter is added.
- Each operator bypass is a separate `operator-bypass` event recording
  authorization date/reference, scope, skipped stages, and reason. Skipped
  stages are never described as passed.
- Both templates expose matching parsed header metadata and an empty structured
  lifecycle-event list. Tests validate this structure and actual signer/MCP
  behavior; no prose or keyword assertions are added.
- No MCP server/contract/translator change is made because that API never
  exposed `corrective_loop_subject`.

### Additional verification

- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py tests/test_init.py`
- `uv run ruff check .`
- `uv run mypy`
- `uv run pytest`
- `uv build --wheel --out-dir /tmp/opencode/harpia-task-authoring-build`
- `git diff --check`

TDD applies to the signature serialization contract change. No implementer,
independent reviewer, optional gate, context reviewer, or promotion is
authorized. Stop after verification and report for operator assessment.

## Lifecycle events

```yaml
events:
  - type: operator-bypass
    authorized_at: "2026-12-02"
    authorized_by: operator
    scope: "Direct architect editing without independent review during the backend/testing skill stages before the task-authoring review continuation"
    skipped_stages:
      - implementation-agent
      - reviewer
      - reviewer-2
      - optional-gates
      - context-reviewer
    reason: "The operator directed the architect to edit and report directly, without a review cycle."
```

## Operator-approved independent review continuation (2026-12-02)

The operator now authorizes an independent review cycle after the task-authoring
implementation and verification are complete. This supersedes the earlier
no-review disposition for the combined task, including the task-authoring
changes. The earlier bypass remains historical process evidence and is not
converted into review evidence.

- Independent reviewers: `reviewer` and `reviewer-2`, launched independently
  with isolated initial reports.
- Optional gates selected by the operator: `qa-engineer` and
  `catalog-curator`.
- Reviewer model assignment override: use `openai/gpt-6-luna` for `reviewer`
  and `catalog-curator`, as explicitly directed by the operator. Use
  `mimo/mimo-v2.6-pro` for `reviewer-2`, matching
  `.opencode/agents/reviewer-2.md`. This explicitly overrides the repository
  preference for reviewer families to differ from the implementer: `reviewer`
  shares the implementer's OpenAI/GPT-6 family; `reviewer-2` is from Mimo.
  Disclose this limitation; do not claim all reviewers are cross-family.
- The operator requested each reviewer/gate read the current task and all three
  related task records:
  - `.harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001.md`
  - `.harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001-CORR-001.md`
  - `.harpia/tasks/current.md`
- `catalog-curator` is explicitly selected through the available review agent
  tool; it is not currently listed in Harpia's canonical agent registry. Its
  review must remain limited to applicable declarative skill/registry/package
  and task-template artifacts.
- Every reviewer and gate must inspect the current repository, full diff,
  acceptance criteria, those task records, and fresh verification evidence.
- The architect edits directly; no implementation agent is to be called.
- After the independent reports are consolidated, return them to the operator
  and wait for disposition. Do not promote automatically. A context-reviewer
  handoff is required only after operator approval and before promotion.
- Disclose model-family identities and any inability to provide independent
  model-family diversity; do not claim diversity without evidence.

Initial launch attempts after verification:

- `reviewer` with `bailian-token-plan/qwen4-max-preview` failed because access
  to that model was denied; no review report was produced.
- `reviewer-2` with `openrouter/~google/gemini-hydrogen-latest` failed because
  the model required more credits; no review report was produced.
- `catalog-curator` with `openrouter/z-ai/glm-5.4` failed because the model
  required more credits; no gate report was produced.
- `qa-engineer` with `mimo/mimo-v2.6-pro` was launched; its report is pending.

The failed reports are not evidence. Retry only failed roles using the
operator-approved model assignments above. Do not send the pending QA report to
other reviewers.

### Task-authoring implementation completion evidence

- TDD RED:
  `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py -q`
  — exit 1 as expected; 2 failed and 12 passed because the assertions required
  signature version 2 and omission of `corrective_loop_subject`.
- TDD GREEN/focused suite:
  `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py
  tests/test_init.py -q` — exit 0; 31 passed.
- `uv run ruff check .` — exit 0.
- `uv run mypy` — exit 0; no issues in 70 source files.
- `uv run pytest` — exit 0; 269 passed in 16.42 seconds.
- `uv build --wheel --out-dir /tmp/opencode/harpia-task-authoring-build` —
  exit 0; wheel built successfully.
- `git diff --check` — exit 0.
- Structural verification confirmed both task templates are byte-identical,
  contain version-2 header metadata without `corrective_loop_subject`, and
  provide the structured lifecycle-event list. The current task header and
  bypass event parse as YAML.
- `TaskDraft`, `TaskSignature`, signature metadata, and the serializer no longer
  contain `corrective_loop_subject`. The MCP adapter did not expose that field
  before this change and its input schema was not changed.
- Factual context now identifies version-2 headers and clarifies that lifecycle
  events are not validated or indexed by the existing MCP tool.
- Review cycle requested by the operator is beginning after this verification;
  no report or review result is claimed yet.

## Consolidated review report and operator disposition

All four requested initial reports were received. `reviewer` and `reviewer-2`
worked independently and did not receive another agent's report before
completing. QA and catalog-curator reports remained gate-scoped. No automatic
correction or promotion was performed. Findings are ordered by severity.

### Medium — HARPIA-SKILLS-REVIEW-MEDIUM-001: Global skill-writing contract conflicts with remaining skills

- **Source:** `reviewer-2`
- **File and line:** `libraries/skills/README.md:29-31`; examples include
  `libraries/skills/frontend-development/SKILL.md:8,12`,
  `libraries/skills/security-review/SKILL.md:8,14`, and
  `libraries/skills/database-specialist/SKILL.md:8,12`.
- **Violated criterion:** The README says skills must not duplicate agent
  authorization, task lifecycle, context-loading, delegation, or review policy.
- **Evidence:** The reviewer identified 58 registered skills that still
  instruct task lifecycle/context loading. The current task deliberately stages
  skill rewrites and does not permit rewriting those remaining skills.
- **Cause:** The global writing contract was stated while many skills remained
  inherited from earlier, unfinished stages.
- **Impact:** Agents loading those resources may still receive instructions
  inconsistent with the library's stated content contract.
- **Potential solution:** Schedule further bounded skill stages for the
  remaining resources, or qualify the README contract as a target to be reached
  in stages.
- **Disposition:** Pending operator decision; out of the current continuation's
  file scope. No unrelated skill was rewritten.

### Medium — HARPIA-SKILLS-REVIEW-MEDIUM-002: Corrective lineage has no lifecycle event

- **Source:** `reviewer` and `reviewer-2` (duplicate finding consolidated)
- **File and line:** `.harpia/tasks/current.md:556-571`,
  `.harpia/tasks/current.md:531-533`, and the origin/corrective records in
  `.harpia/tasks/past/`.
- **Violated criterion:** Corrective cycles must be countable from lineage and
  have a structured `corrective-cycle` lifecycle event with root task,
  immediate origin, and accepted findings.
- **Evidence:** The current task's lifecycle block contains only an
  `operator-bypass` event. Its lineage points to the corrective task
  `HARPIA-SKILLS-EVOLUTION-001-CORR-001`, whose accepted finding IDs are in its
  archived header; no corrective-cycle event records that cycle.
- **Cause:** The task-authoring convention and template were added, but the
  current history block was only populated with the bypass event.
- **Impact:** A future history search that depends on lifecycle events cannot
  count this corrective cycle consistently, even though origin/replacement
  lineage remains available.
- **Potential solution:** Add a structured event recording the root task,
  immediate origin, and accepted finding IDs, without editing archived
  version-1 task files.
- **Disposition:** Confirmed deviation; pending operator decision. No automatic
  correction was applied.

### Low — HARPIA-SKILLS-REVIEW-LOW-001: Lifecycle examples omit the template wrapper

- **Source:** `catalog-curator` and `reviewer-2` (duplicate finding consolidated)
- **File and line:** `libraries/skills/task-authoring/SKILL.md:75-81,95-104`;
  template structure at `.harpia/tasks/current.template.md:28-35`.
- **Violated criterion:** Lifecycle examples should match the canonical
  structured task-body format.
- **Evidence:** The skill examples show bare YAML list entries, while the
  template wraps entries under `events:`.
- **Cause:** The examples demonstrate list items but omit the surrounding
  mapping key.
- **Impact:** Copying an example literally may produce a different structure
  from the template and complicate a future parser.
- **Potential solution:** Show the complete `events:` wrapper in each example
  or explicitly label the code as a list item to insert beneath that key.
- **Disposition:** Confirmed deviation; pending operator decision.

### Low — HARPIA-SKILLS-REVIEW-LOW-002: Bypass-event scope omits the task-authoring stage

- **Source:** `reviewer-2`
- **File and line:** `.harpia/tasks/current.md:552-570`.
- **Violated criterion:** Each bypass event must accurately record the scope
  and skipped stages of the corresponding operator decision.
- **Evidence:** The event scope names the backend/testing stages before the
  task-authoring review continuation, while the task-authoring continuation
  itself initially recorded reviewer/gate/context-reviewer bypasses.
- **Cause:** The structured bypass event was written before the task-authoring
  continuation and later review authorization.
- **Impact:** A history search may miss or misattribute the task-authoring
  stage's earlier bypass, even though the later review cycle is separately
  recorded.
- **Potential solution:** Widen the event's scope or add a distinct event for
  the task-authoring-stage decision, while retaining the later review as
  separate evidence.
- **Disposition:** Confirmed record-accuracy deviation; pending operator
  decision.

### Low — HARPIA-SKILLS-REVIEW-LOW-003: Task body contains a stale review disposition

- **Source:** `qa-engineer`
- **File and line:** `.harpia/tasks/current.md:243-246`.
- **Violated criterion:** The current task record should not contradict its
  current status and later operator decisions.
- **Evidence:** This paragraph says no independent review was requested and
  that the task remains `decision-pending`; the header is now `under-review`,
  and a later section records the operator's review-cycle authorization.
- **Cause:** The earlier stage's disposition paragraph was retained without
  being explicitly labeled historical.
- **Impact:** Readers may misunderstand the task's current review state.
- **Potential solution:** Mark that paragraph as historical stage disposition
  or update the current summary while preserving the original bypass evidence.
- **Disposition:** Confirmed task-record inconsistency; pending operator
  decision. No automatic correction was applied.

## Informational and disposition notes

- **Informational — rejected as a test gap:** QA noted that README/frontmatter description
  consistency and a fixed registry count are no longer asserted by automated
  tests. Manual structural inspection found 84 registry entries, 84 README
  rows, 84 packaged resources, and no description mismatch. No text-semantic
  assertion was restored, following the operator's testing rule.
- **Informational — environment/history limitation:** Per-stage file attribution cannot be independently
  reconstructed from Git because the changes remain uncommitted and earlier
  stages share the worktree. This is an evidence limitation, not a confirmed
  code deviation.
- **Informational — integration warning:** The two archived task records and the new
  `software-architecture` and `testing-strategy` directories are untracked.
  Include them if a later operator-authorized commit is requested; nothing was
  staged or committed.
- **Informational — ignored cache residue:** A stale, ignored
  `tests/__pycache__/test_skill_content_contract...pyc` remains from the deleted
  semantic-content test file. It is not loaded by pytest and was not removed.
- **Informational — model-family override:** By explicit operator instruction, `reviewer` used
  `openai/gpt-6-luna`, the implementer's family; `reviewer-2` used
  `mimo/mimo-v2.6-pro`. The pair is distinct, but full reviewer-to-implementer
  family diversity is not claimed. `catalog-curator` was explicitly selected
  through the available subagent tool although it is not in the canonical
  agent registry.
- **Informational — environment/model errors:** The first `reviewer` model was denied access; the
  first `reviewer-2` and catalog-curator models exceeded available credits.
  Those attempts produced no reports and were not treated as evidence. The
  successful retry reports above are the review evidence.

## Final operator disposition and promotion

The operator approved promotion after explicitly accepting M1 and M2 and
directing promotion. L1-L3 are also accepted as non-blocking residual findings
under that promotion decision. No corrective changes were made.

- **M1:** Accepted for this staged work. The operator plans a later README-wide
  skill refactor; the remaining workflow-bearing skills were not rewritten here.
- **M2:** Accepted for this development repository, not a test repository. The
  existing `origin_task` and accepted-finding lineage remains, while no
  `corrective-cycle` event was added for the archived version-1 cycle. No
  history-search MCP tool exists in this task.
- **L1:** Accepted; the lifecycle examples remain bare list entries rather than
  showing the surrounding `events:` mapping.
- **L2:** Accepted; the bypass event's scope does not include every earlier
  task-authoring-stage skip, though the narrative and later review authorization
  remain recorded.
- **L3:** Accepted; the earlier task-stage disposition prose remains and may
  read stale beside the promoted header and subsequent review report.

The final context-reviewer handoff is complete; the architect reviewed its
context diff. The task is promoted. No commit was made.
