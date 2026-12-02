---
signature_version: 2
task_id: HARPIA-FRONT-SKILLS-20261202
kind: standard
status: decision-pending
date: '2026-12-02'
module: libraries/skills
objective: Evolve Harpia's frontend skills into distinct, actionable, harness-neutral
  capabilities for implementation, architecture, accessibility, API integration, rendering
  boundaries, and testing.
scope_summary: Rewrite six existing frontend skills, retaining IDs and registry schema;
  verify registry/resource consistency and skill packaging.
keywords:
- accessibility
- api-integration
- frontend-skills
- frontend-testing
- rendering
- skill-library
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: libraries/skills
---

## Lifecycle events

```yaml
events:
  - type: operator_override
    date: '2026-12-02'
    scope: "After implementation and fresh verification, pause for operator evaluation before launching independent reviewers or selecting optional gates."
    skipped_stages: []
    deferred_stages:
      - independent reviewer pair
      - optional gate selection and execution
      - context-reviewer handoff
    reason: "The operator explicitly requested to inspect the edited skills first and advance to review/gate selection only after giving approval."
  - type: implementation_authority_override
    date: '2026-12-02'
    scope: "The architect directly authors and improves frontend skill resources. Skills teach frontend domain behavior; task governance and skill selection/linkage belong in agent models, not skill bodies."
    skipped_stages:
      - delegated implementation agent for the architect-led quality rework
    deferred_stages:
      - independent reviewer pair
      - optional gate selection and execution
      - context-reviewer handoff
    reason: "The operator explicitly rejected the delegated skill implementation quality and directed the architect to perform the development directly."
  - type: operator_review_authorization
    date: '2026-12-02'
    scope: "The operator approved advancing the architect-revised frontend skills to independent review and selected qa-engineer as the sole optional gate."
    skipped_stages: []
    deferred_stages:
      - context-reviewer handoff
      - promotion decision
    reason: "Explicit operator approval: 'gostei, agora ficou bom pode seguir pro ciclo de revisao'."
```

## Status and authorization

- Status: decision-pending
- Type: standard
- Authorization: The operator approved the proposed frontend-skill evolution and explicitly authorized creation of this task and launch of the canonical development cycle on 2026-12-02.
- Origin task: none
- Replacement task: none

## Objective

Rewrite Harpia's six existing frontend definition/identity skills so each has a
distinct, useful purpose and actionable guidance comparable in specificity to
the backend and stack skills. After implementation and verification, present
the diff and evidence to the operator, then pause for evaluation before review
or optional gates.

## Context and approved decisions

- `libraries/skills/README.md` defines portable skills as harness-neutral,
  advisory, activation-specific domain guidance; it does not require one
  universal procedure template.
- `backend-development` and `backend-architecture` are distinct exemplars for
  implementation workflow and boundary reasoning.
- The catalog currently includes `vanilla-web`, `react`, and `nextjs`, plus
  server/client/hybrid rendering-mode skills. Do not invent support for
  additional frontend stacks.
- The five frontend skills `frontend-development`, `frontend-architecture`,
  `frontend-accessibility`, `frontend-api-integration`, and
  `frontend-ssr-csr-hybrid` currently repeat nearly identical visual-plan,
  states, accessibility, assets, evidence, and stop-condition boilerplate.
- `frontend-testing` already has useful behavioral testing guidance and should
  be refined rather than replaced with generic boilerplate.
- Sibling repositories and skills.sh were consulted as organizational and
  content-pattern references; Harpia content must be independently adapted,
  not copied wholesale.
- The operator clarified that skills teach domain behavior and modus operandi,
  while task-file inspection, task authority, and skill selection/linkage belong
  to agent models. Skill resources must not duplicate task-governance procedures
  or prescribe selecting/loading other skills.
- Relevant context: `.harpia/context/index.md`, `current_state.md`,
  `architecture.md`, `modules.md`, `decisions.md`; `libraries/skills/README.md`;
  `libraries/skills/registry.yml`.

## Scope and non-goals

### Included

- Rewrite the existing `frontend-development` identity skill around
  frontend implementation knowledge, without duplicating agent-owned task
  authorization, task-file reading, or reporting procedures.
- Give `frontend-architecture` a distinct framework-neutral focus on component
  responsibility, state ownership, composition, routing, and boundaries.
- Give `frontend-accessibility` a distinct inspection/correction focus with
  evidence limits for automated and manual checks.
- Give `frontend-api-integration` a distinct contract-driven focus on mapping
  existing API behavior to frontend state and recovery without inventing backend
  semantics.
- Give `frontend-ssr-csr-hybrid` a distinct rendering-boundary focus that
  complements the existing rendering-mode and framework skills.
- Refine `frontend-testing` to distinguish test layers and what each kind of
  evidence can and cannot prove.
- Remove cross-skill selection/linkage instructions from all six skill bodies;
  preserve domain knowledge while leaving bindings to canonical agent models.
- Make accessibility guidance operational across semantics, keyboard/focus,
  forms/errors, dynamic status, visual access, motion, and assistive-technology
  paths, with evidence limits.
- Keep each skill's ID and registry classification/activation unchanged.
- Update the human-readable skill-library index only if its descriptions
  become inaccurate.
- Write maintained skill content in English.

### Excluded

- New skills, new supported stacks, or new framework/version claims.
- Changes to application code, catalog technology choices, agent roles,
  permission rules, task governance, or sibling repositories. Existing
  agent-to-skill bindings remain authoritative and are not changed here.
- Copying external skill content verbatim, selecting dependencies, inventing
  project-specific visual identity, or claiming WCAG conformance without
  evidence.
- Reviewer launch, optional-gate selection/execution, context-reviewer handoff,
  and promotion before the operator evaluates the implementation and explicitly
  approves advancing.

## Permitted files

- `.harpia/tasks/current.md`
- `libraries/skills/frontend-development/SKILL.md`
- `libraries/skills/frontend-architecture/SKILL.md`
- `libraries/skills/frontend-accessibility/SKILL.md`
- `libraries/skills/frontend-api-integration/SKILL.md`
- `libraries/skills/frontend-ssr-csr-hybrid/SKILL.md`
- `libraries/skills/frontend-testing/SKILL.md`
- `libraries/skills/README.md` (only if needed to keep its descriptions accurate)

Do not modify `libraries/skills/registry.yml` unless implementation discovers a
necessary registry change; stop and report first because IDs and activation
contracts are explicitly retained.

## Acceptance criteria

- [x] Each of the six skills has a clear activation purpose and uniquely owned
  subject; their bodies do not repeat one generic frontend procedure.
- [x] Guidance is concrete and useful, with relevant trade-offs, pitfalls,
  stop conditions where needed, and truthful evidence expectations.
- [x] Skills do not instruct agents to inspect the active task, determine
  authorization, or select/load other skills; these behaviors remain in the
  agent model and typed composition.
- [x] Accessibility contains actionable, domain-specific checks for semantics,
  keyboard/focus, forms/errors, dynamic status, visual access, motion, and
  assistive-technology paths; it is not merely a generic checklist.
- [x] No unapproved framework, command, dependency, threshold, WCAG claim,
  product rule, or project identity is introduced.
- [x] Existing skill IDs, classifications, and activations remain unchanged;
  all registered resources continue loading.
- [x] Maintained content is English and README descriptions (if touched) match
  the revised skill scope.
- [ ] The library index remains accurate for the revised skill scopes; update
  any stale descriptions.
- [x] After implementation and verification, provide the changed-file summary,
  exact verification evidence, limitations, and wait for operator evaluation.
  Do not start review, gates, context handoff, or promotion in this phase.

## Verification

- `uv run pytest tests/test_skill_loader.py` — registered skill resources and
  metadata load successfully.
- `uv run pytest tests/test_skill_packaging.py` — wheel still contains and loads
  every registered skill.
- `git diff --check` — no whitespace errors.
- Inspect the resulting diff and check the six scopes for duplicated generic
  boilerplate and unsupported claims.

## Agents, reviewers, and context

- Implementer: Architect, by explicit operator override on 2026-12-02.
- The prior delegated implementation report is retained as history but is not
  accepted as satisfying the operator's quality bar.
- Independent reviewers: `reviewer` and `reviewer-2`, launched independently
  with isolated initial reports; both reports are complete.
- Optional gate selected by the operator: `qa-engineer`.
- QA gate complete; no acceptance findings.
- Gate selections declined by the operator: none.
- Severity vocabulary: Informational, Low, Medium, High, Critical.
- Context reviewer: deferred with review; required before normal promotion.

## Worktree plan

Not parallelized. Following the operator override, the architect directly
reworks the six existing skill files in the current worktree.

## Risks and open decisions

- Keep instructions useful without turning skills into project-specific
  contracts or rigid one-size-fits-all procedures.
- Existing UI/design/testing and rendering-mode skills create overlap risk;
  preserve domain boundaries without making skill bodies prescribe selection of
  other skills. Agent models own those bindings.
- Independent review and QA gate are complete. Findings and operator
  disposition are recorded below.

## Completion evidence

- Rewrote the six whitelisted frontend skill resources to separate
  implementation, architecture, accessibility, API integration, rendering
  boundaries, and test evidence. Preserved IDs and registry metadata; the README
  was not changed. The initial assertion that its descriptions remained
  accurate was not substantiated and is corrected below. The operator then
  identified that the initial version incorrectly mixed task/skill routing into
  skill content and that accessibility guidance was insufficient.
- The architect directly revised all six resources: removed task-file and
  cross-skill selection instructions from skill bodies, kept agent-owned
  bindings unchanged, and expanded accessibility practice with task-path
  inspection, interaction patterns, forms, dynamic status, visual access,
  reduced motion, WCAG 2.2 sourced checks, and scoped evidence limits.
- WCAG ratios and reflow/target-size reference statements were checked against
  the W3C WCAG 2.2 Recommendation on 2026-12-02.
- Architect-led quality rework verified in this session:
  - `uv run pytest tests/test_skill_loader.py` — exit 0; 9 passed.
  - `uv run pytest tests/test_skill_packaging.py` — exit 0; 1 passed.
  - `git diff --check` — exit 0.
  - Skill-body search for task-file governance and cross-skill selection
    instructions — no matches.
  - No application tests were run; this work changes portable skill
    documentation only.
- Fresh pre-review verification after the operator approved review:
  - `uv run pytest tests/test_skill_loader.py` — exit 0; 9 passed.
  - `uv run pytest tests/test_skill_packaging.py` — exit 0; 1 passed.
  - `git diff --check` — exit 0.
- Reviewer 1 completed independently with no findings.
- Reviewer 2 completed independently and reported R2-01 (Medium), R2-02 (Low),
  and R2-03 (Informational). It independently reran:
  - `uv run pytest tests/test_skill_loader.py tests/test_skill_packaging.py`
    — exit 0; 10 passed.
  - `git diff --check` — exit 0.
  - `git status --short` — exactly the six permitted skill resources are
    modified; the current task is ignored by `.gitignore:22`.
  - `git diff --exit-code -- libraries/skills/registry.yml` — exit 0; unchanged.
  - Search of six skill bodies for task-file governance and cross-skill
    selection/linkage — no matches.
- QA gate `qa-engineer` passed with no acceptance findings. It independently
  confirmed:
  - `uv run pytest tests/test_skill_loader.py` — exit 0; 9 passed.
  - `uv run pytest tests/test_skill_packaging.py` — exit 0; 1 passed.
  - `git diff --check` — exit 0.
  - `git diff --exit-code -- libraries/skills/registry.yml` — exit 0.
  - The skill-body governance/linkage search returned no matches.
- Reviewer 2 identified as `mimo` family; architect is `openai` family.
  Reviewer 1 family is unknown, so full reviewer-pair family diversity cannot
  be confirmed.
- Project-wide test suite was not run; this changes skill documentation only.
- `git status --short` shows exactly the six whitelisted skill files modified.
  `.harpia/tasks/current.md` exists but is ignored by `.gitignore:22`.
- No context-reviewer handoff or promotion has occurred.

## Deviation report and operator disposition

### Confirmed deviation

#### HARPIA-FRONT-SKILLS-MED-001 — Stale skill index and inaccurate completion claim

- **Severity:** Medium
- **Source:** `reviewer-2`; independently confirmed by the architect.
- **File and line:** `libraries/skills/README.md:56,70-73`;
  `.harpia/tasks/current.md:224-228`.
- **Violated criterion:** Task scope requires updating the library index when
  its descriptions become inaccurate; the acceptance criteria require the
  indexed skill scopes to remain accurate.
- **Evidence:** The README describes `frontend-development` in terms of
  preserving visual context (`README.md:56`), attributes rendering boundaries
  to `frontend-architecture` (`README.md:72`), and describes the rewritten
  accessibility, API-integration, and rendering skills as operating on an
  "approved frontend surface" (`README.md:70-73`). These no longer match the
  revised skill purposes/frontmatter. `frontend-testing` at line 74 remains
  accurate. The task previously asserted the README descriptions remained
  accurate.
- **Cause:** The index was left unchanged based on an incorrect assessment that
  the old descriptions remained accurate after scope separation.
- **Impact:** The canonical human-readable index misleads skill selection and
  ownership, and the task's earlier accuracy statement was unsupported.
- **Potential solution:** Update the five stale README rows to concise,
  accurate summaries of their current skill frontmatter/scopes, then rerun the
  relevant resource/packaging checks and obtain review for the correction.
- **Disposition:** Pending operator decision. No correction was started.

### Non-blocking observations

#### HARPIA-FRONT-SKILLS-LOW-001 — Repeated asynchronous/API evidence caveats

- **Severity:** Low
- **Source:** `reviewer-2`.
- **File and line:** `frontend-api-integration/SKILL.md:45-46,80-84`;
  `frontend-testing/SKILL.md:49-51,66-67`;
  `frontend-development/SKILL.md:29-31`.
- **Violated criterion:** None directly. This is a review observation against
  the task's scope-separation goal, not a confirmed acceptance failure.
- **Evidence:** Cancellation-versus-server-rollback and mocked-fixture-versus-
  live-contract limitations recur in API integration/testing guidance;
  obsolete-response handling appears in development, API integration, and
  testing.
- **Cause:** Frontend implementation, API consumption, and test-evidence
  boundaries have related but distinct responsibilities.
- **Impact:** Mild duplication could drift during future edits; the statements
  are currently consistent and each skill applies them in its own context.
- **Potential solution:** Accept as useful repetition, or reduce duplicate
  caveats in a bounded correction without introducing cross-skill links.
- **Disposition:** Pending operator decision; reviewer considers this optional.

#### HARPIA-FRONT-SKILLS-INFO-001 — Minor heading/reference consistency

- **Severity:** Informational
- **Source:** `reviewer-2`.
- **File and line:** `frontend-testing/SKILL.md:6`;
  `frontend-ssr-csr-hybrid/SKILL.md:69`;
  `frontend-architecture/SKILL.md:88`.
- **Violated criterion:** None.
- **Evidence:** One heading uses title case while other skill headings use
  sentence case; one uses "References" rather than "Further reading"; the
  architecture skill includes a React-only further-reading link but scopes it
  explicitly to React projects.
- **Cause:** Minor editorial differences across separate skill resources.
- **Impact:** No material impact.
- **Potential solution:** Harmonize headings at a future touch if desired.
- **Disposition:** No action required.

### Other reviewer dispositions

- `reviewer`: no findings.
- `qa-engineer`: pass; no acceptance findings.
- `reviewer-2`: verified WCAG statements against WCAG 2.2 and reported them
  accurate; no security, governance, or registry deviations.
- Operator disposition for confirmed Medium finding remains pending. Do not
  auto-correct, promote, or start a corrective cycle without a new explicit
  operator decision.

## Deprecation record

- Status: deprecated
- Date: 2026-12-02
- Replacement task: `.harpia/tasks/past/2026-12-02-HARPIA-FRONT-SKILLS-EVOLUTION-001-CORR-001.md`
- Accepted finding for correction:
  - `HARPIA-FRONT-SKILLS-MED-001`
- Residual disposition:
  - `HARPIA-FRONT-SKILLS-LOW-001` is excluded from the operator-authorized
    correction, which names only the Medium finding; it remains an accepted,
    uncorrected Low observation.
  - `HARPIA-FRONT-SKILLS-INFO-001` remains informational with no action.
- Reason: The operator explicitly authorized the architect to correct the
  Medium README-index finding directly, without an implementation agent or a
  new review cycle, then promote the corrective task after verification.
- History: The original task, review reports, and verification evidence above
  are preserved. This appended deprecation record does not rewrite the original
  scope or findings.
