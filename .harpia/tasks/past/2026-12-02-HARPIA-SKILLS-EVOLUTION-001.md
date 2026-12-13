---
signature_version: 2
task_id: HARPIA-SKILLS-EVOLUTION-001
kind: governance
status: deprecated
date: '2026-12-02'
module: skills
objective: Evolve the portable skill library into operational, phased procedures with
  reliable task authoring, frontend guidance, and structural validation.
scope_summary: Rewrite skills in phases, synchronize task templates, correct skill
  routing, and add structural/packaging verification.
keywords:
- frontend
- governance
- mcp
- skills
- task-authoring
- verification
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-02-HARPIA-SKILLS-EVOLUTION-001-CORR-001.md
accepted_findings: []
result_summary: null
verification_summary: null
source_path: analysis-and-approved-plan
---

# Task: operational skill library evolution

## Status and authorization

- Status: active
- Type: governance
- Authorization: `ok. estou de acordo, pode lancar o ciclo canonico de dev` (2026-12-02)
- Origin task: none
- Replacement task: none

## Objective

Evolve the 85-resource portable skill library from short descriptive guidance into
operational, harness-neutral procedures. The completed change must make task
authoring, frontend work, technology-specific work, verification, and skill
maintenance predictable while preserving the existing typed registry and
composition boundaries.

The implementation must be executed in the phases below. A phase is not complete
until its focused tests and structural checks pass. Later phases must not silently
rewrite or broaden an earlier phase; any required change to an earlier phase must
be recorded as a bounded correction within this task and verified again.

## Context and approved decisions

- `libraries/skills/registry.yml` is the authoritative schema-version-1 allowlist
  for 85 portable `SKILL.md` resources.
- Skills remain harness-neutral and do not grant permissions or authorize
  filesystem effects.
- Skill selection remains typed and activation-specific; free-form text, aliases,
  model output, and catalog candidates do not infer skill IDs.
- `libraries/skills/` is the canonical distributable skill source.
- The current `sign_task` MCP tool is pure: it validates compact metadata and
  returns `{task_id, header}` without writing task files.
- The architect must call `sign_task` before writing `.harpia/tasks/current.md`.
  A failed call blocks task creation, and the full task body must not be sent to
  the signing operation.
- The task-authoring flow will preserve the pure `sign_task` contract. The
  returned serialized header must be used as the first task content before the
  task body is written locally.
- The two task templates must remain synchronized:
  `.harpia/tasks/current.template.md` and
  `templates/project/.harpia/tasks/current.template.md`.
- The operator selected `mcp-specialist` and `qa-engineer` as optional gates for
  this task. No security gate, database gate, or catalog gate was selected.
- All maintained content must be written in English.
- No application behavior, dynamic plugin loading, database, or new MCP
  filesystem-writing operation is part of this task.

Relevant sources:

- `AGENTS.md`
- `.harpia/context/index.md`
- `.harpia/context/current_state.md`
- `.harpia/context/architecture.md`
- `.harpia/context/modules.md`
- `.harpia/context/decisions.md`
- `libraries/skills/README.md`
- `libraries/skills/registry.yml`
- `src/harpia/tasks/signing.py`
- `src/harpia/adapters/mcp/server.py`
- `tests/test_skill_loader.py`
- `tests/test_skill_packaging.py`
- `tests/test_task_signing.py`
- `tests/test_mcp_task_signing.py`

## Scope and non-goals

### Included

- Correct the canonical skill path referenced by repository instructions.
- Define and apply an operational writing contract for portable skills.
- Rewrite governance and task-authoring skills with ordered procedures, stop
  conditions, evidence rules, and handoff formats.
- Rewrite frontend design/development/accessibility/testing skills with explicit
  design direction, user-visible states, responsive behavior, accessibility,
  asset boundaries, and browser-evidence rules.
- Rewrite technology definition skills so they provide concrete
  version-aware inspection, implementation boundaries, testing guidance, and
  stop conditions without inventing project versions or contracts.
- Add structural validation for skill content where the existing loader and
  packaging tests do not provide it.
- Keep registry metadata, README indexes, agent bindings, templates, and package
  data consistent with the rewritten resources.
- Validate the final skill set, task-signing references, composition, packaging,
  and whitespace.

### Excluded

- Changing the `sign_task` MCP schema or adding an MCP operation that writes task
  files.
- Sending complete task bodies to Ollaya or another model for signing.
- Automatically importing skills from `skills.sh` or any external repository.
- Copying external skills verbatim.
- Changing permission profiles, native harness enforcement, or agent authority.
- Adding a dynamic skill/plugin loader or generic command manifest.
- Adding application features or changing runtime behavior outside skill,
  governance, template, registry, test, and maintained-document files.
- Generating or committing frontend images, screenshots, or external design
  assets as part of this governance task.
- Claiming cross-family review diversity unless the actual reviewer model
  families are known and distinct.

## Permitted files

- `AGENTS.md`
- `libraries/skills/README.md`
- `libraries/skills/registry.yml`
- `libraries/skills/*/SKILL.md`
- `libraries/agents/architect.md`
- `.harpia/tasks/current.template.md`
- `templates/project/.harpia/tasks/current.template.md`
- `tests/test_skill_loader.py`
- `tests/test_skill_packaging.py`
- `tests/test_task_signing.py`
- `tests/test_mcp_task_signing.py`
- `tests/test_skill_content_contract.py`
- Any additional test file under `tests/` only when its focused purpose is
  explicitly recorded in the relevant phase before creation.

Prohibited files and areas:

- `.harpia/tasks/past/**`
- `.harpia/tasks/future/**`
- `.harpia/tasks/backlog/**`
- `.harpia/context/**` during implementation; context changes are owned by the
  final `context-reviewer`
- `src/harpia/**` unless a verified test exposes a pre-existing contract defect
  that the operator separately approves; this task does not authorize source
  behavior changes
- application source, secrets, `.env*`, `.git/**`, and generated native harness
  output

## Phased implementation and TDD procedure

Each phase follows the same discipline:

1. Read the phase scope and permitted files.
2. Add or update a focused structural test before changing the maintained
   content.
3. Run the focused test and record RED for the expected reason.
4. Make the smallest content or test-support change that satisfies the phase.
5. Run the focused test and record GREEN.
6. Refactor wording, duplication, or test helpers only within the phase.
7. Re-run the focused phase tests and record REFACTOR results.
8. Do not start the next phase while the current phase has a failed focused
   check, unresolved decision, or unrecorded deviation.

### Phase 1 — Skill contract, routing, and task authoring

Files:

- `AGENTS.md`
- `libraries/skills/task-authoring/SKILL.md`
- `libraries/skills/project-governance/SKILL.md`
- `libraries/skills/architecture-governance/SKILL.md`
- `libraries/skills/verification/SKILL.md`
- `libraries/skills/context-maintenance/SKILL.md`
- `libraries/skills/review-contract/SKILL.md`
- `libraries/skills/cross-family-review/SKILL.md`
- `libraries/skills/parallel-worktree-orchestration/SKILL.md`
- `libraries/skills/concept-testing/SKILL.md`
- `libraries/skills/README.md`
- `.harpia/tasks/current.template.md`
- `templates/project/.harpia/tasks/current.template.md`
- `tests/test_skill_content_contract.py`
- relevant existing skill and task-signing tests

Required behavior:

- Define the common operational skill structure without forcing identical
  lengths or irrelevant sections on every classification.
- Make descriptions useful as activation pointers: they must identify real
  trigger branches and not merely repeat a skill name.
- Describe the task-authoring procedure in order.
- Require compact metadata construction and the `sign_task` MCP call before
  local task writing.
- Require immediate stop on signing failure.
- Require use of the returned serialized header as the first task content.
- Explicitly prohibit sending the complete task body to `sign_task`.
- Preserve explicit operator authorization, task conflict checks, open-decision
  handling, whitelist rules, review selection, and evidence reporting.
- Correct the stale `.harpia/skills` instruction path to the canonical resource
  location without creating a `.harpia/skills` library.

Phase acceptance:

- A structural test fails before the new contract is present and passes after
  the phase.
- Both task templates describe the same signing sequence.
- Repository instructions point to an existing canonical skill source.
- The task-authoring skill is executable as a sequence, not merely a field list.

### Phase 2 — Frontend and design skill procedures

Files:

- `libraries/skills/design-specialist/SKILL.md`
- `libraries/skills/design-gate/SKILL.md`
- `libraries/skills/frontend-architecture/SKILL.md`
- `libraries/skills/frontend-development/SKILL.md`
- `libraries/skills/frontend-accessibility/SKILL.md`
- `libraries/skills/frontend-api-integration/SKILL.md`
- `libraries/skills/frontend-testing/SKILL.md`
- `libraries/skills/frontend-ssr-csr-hybrid/SKILL.md`
- `libraries/skills/visual-regression-testing/SKILL.md`
- `libraries/skills/playwright-browser-testing/SKILL.md`
- `tests/test_skill_content_contract.py`

Required behavior:

- Require reading the approved project visual context and active task.
- Separate design direction, prototype, implementation, and read-only review.
- Require a compact visual plan covering palette, type, layout, states, and
  product-specific principles before implementing a new visual surface.
- Preserve existing tokens, contracts, domain behavior, and project identity.
- Define loading, empty, error, unavailable, success, and authorization states
  where relevant.
- Cover keyboard navigation, focus, semantic structure, contrast, zoom/reflow,
  reduced motion, and non-pointer interaction.
- Define when assets or image generation may be used, how synthetic assets are
  identified, and how missing browser or screenshot evidence is reported.
- Require file/line, viewport/state, evidence, impact, and severity in visual
  review reports.

Phase acceptance:

- Focused structural tests detect missing design procedures and missing
  evidence/limitation rules.
- The resulting skills do not require a specific frontend framework when the
  project has not selected one.
- The resulting skills do not replace approved project design context with
  generic external aesthetics.

### Phase 3 — Backend, data, integration, and verification procedures

Files:

- `libraries/skills/backend-development/SKILL.md`
- `libraries/skills/backend-architecture/SKILL.md`
- `libraries/skills/backend-api-contracts/SKILL.md`
- `libraries/skills/backend-testing/SKILL.md`
- `libraries/skills/backend-validation-and-errors/SKILL.md`
- `libraries/skills/data-modeling/SKILL.md`
- `libraries/skills/relational-data-modeling/SKILL.md`
- `libraries/skills/document-data-modeling/SKILL.md`
- `libraries/skills/database-specialist/SKILL.md`
- `libraries/skills/persistence-testing/SKILL.md`
- `libraries/skills/schema-migrations/SKILL.md`
- `libraries/skills/schema-migration-change/SKILL.md`
- `libraries/skills/transactions-and-concurrency/SKILL.md`
- `libraries/skills/safe-scaffolding/SKILL.md`
- `libraries/skills/queue-processing/SKILL.md`
- `libraries/skills/security-review/SKILL.md`
- `libraries/skills/security-sensitive-change/SKILL.md`
- `libraries/skills/qa-engineering/SKILL.md`
- `libraries/skills/qa-gate/SKILL.md`
- `libraries/skills/mcp-review/SKILL.md`
- `libraries/skills/mcp-gate/SKILL.md`
- `libraries/skills/fastmcp-development/SKILL.md`
- `tests/test_skill_content_contract.py`

Required behavior:

- Preserve adapter/use-case/domain/persistence boundaries.
- Require approved contracts before adding endpoints, schemas, migrations,
  queues, retries, or external effects.
- Define deterministic testing, expected failures, side-effect checks, and
  limitation reporting.
- Make security, MCP, QA, persistence, concurrency, and scaffolding procedures
  actionable and read-only where their classification requires it.
- Keep gates separate from implementation authority.

Phase acceptance:

- Structural tests identify the required procedure and boundary content.
- No skill invents versions, budgets, thresholds, technologies, or permissions.
- Existing MCP, skill loading, and composition contracts remain unchanged.

### Phase 4 — Technology definition skills

Files:

- All registered technology definition resources under
  `libraries/skills/*/SKILL.md`, including language, runtime, framework,
  rendering, database, and auxiliary-store skills.
- `libraries/skills/README.md`
- `tests/test_skill_content_contract.py`

Required behavior:

- Replace repeated generic three-line guidance with technology-relevant
  procedures.
- Require inspection of the project's actual manifests, lockfiles, runtime
  configuration, and test scripts when applicable.
- Preserve approved architecture and stop when the technology contract is
  missing or contradictory.
- Give testing and failure-handling guidance appropriate to the technology
  without inventing project-specific commands or versions.
- Keep technology definitions advisory and non-authorizing.

Phase acceptance:

- Every technology definition is materially specific to its technology or
  rendering/data role.
- The structural test rejects placeholder-only or copied generic content.
- README descriptions remain synchronized with frontmatter.

### Phase 5 — Registry, packaging, and final structural verification

Files:

- `libraries/skills/registry.yml`
- `libraries/skills/README.md`
- `pyproject.toml` only if package-data verification demonstrates a required
  resource declaration change
- `tests/test_skill_loader.py`
- `tests/test_skill_packaging.py`
- `tests/test_skill_content_contract.py`
- `tests/test_task_signing.py`
- `tests/test_mcp_task_signing.py`

Required behavior:

- Verify every registry entry maps to the intended skill file.
- Verify frontmatter name/description and registry metadata remain consistent.
- Verify all 85 resources load from repository and installed/package roots.
- Verify task templates and task-signing behavior remain compatible.
- Verify no external skill source was copied into the library without an
  approved reference and adaptation.

Phase acceptance:

- Focused loader, packaging, task-signing, and content-contract tests pass.
- Wheel contents include the final skill resources.
- `git diff --check` passes.
- The implementer reports exact commands, exit codes, warnings, and limitations.

## Acceptance criteria

- [ ] All five phases are completed in order and each phase has recorded RED,
      GREEN, and REFACTOR evidence for its focused checks.
- [ ] The canonical skill path is correct in repository instructions.
- [ ] `task-authoring` explicitly requires `sign_task` before writing a task,
      uses the returned header first, blocks on failure, and never sends the
      complete body for signing.
- [ ] Both task templates contain synchronized task-signing instructions.
- [ ] The skill library has a documented operational writing contract.
- [ ] Governance, frontend, backend, data, integration, verification, and
      technology skills contain actionable procedures and stop conditions.
- [ ] Frontend skills cover visual direction, states, accessibility, assets,
      responsive behavior, and browser-evidence limitations.
- [ ] Technology skills are specific rather than repeated generic placeholders.
- [ ] The registry, README, agent skill bindings, package data, and skill files
      remain consistent.
- [ ] The current pure `sign_task` MCP contract is unchanged.
- [ ] No application files or unapproved governance areas were modified.
- [ ] Fresh architect verification is complete after the last implementation
      change.
- [ ] Independent `reviewer` and `reviewer-2` reports are complete and isolated
      during their initial reviews.
- [ ] Selected `mcp-specialist` and `qa-engineer` gates are complete.
- [ ] The final `context-reviewer` handoff is complete and its context diff has
      been reviewed before promotion.

## Verification

The implementer runs only focused phase checks and reports actual results. The
architect runs the complete declared verification after implementation and again
after any correction:

- `uv run pytest tests/test_skill_content_contract.py`
- `uv run pytest tests/test_skill_loader.py tests/test_skill_packaging.py`
- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py`
- `uv run ruff check .`
- `uv run mypy`
- `uv run pytest`
- `uv build --wheel --out-dir /tmp/opencode/harpia-skills-evolution-build`
- `git diff --check`

The architect must record the exact command, exit code, relevant warnings,
runtime, and limitations. A test or review is not considered passed from an
implementer report alone.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated and neither receives another report before completing its own review.
- Optional gates selected by the operator: `mcp-specialist`, `qa-engineer`
- Gate selections declined by the operator: `security-reviewer`,
  `database-reviewer`, and `catalog-curator`/catalog gate
- Context reviewer: `context-reviewer` is required after implementation, tests,
  and independent review, before promotion.
- Model-family diversity: disclose the actual model families available; do not
  claim cross-family review if diversity is unavailable.

## Worktree plan

Not parallelized. All phases share the skill contract, registry, templates, and
content validation. Separate worktrees would create avoidable synchronization
and ownership conflicts.

## Risks and open decisions

- The MCP signing operation is intentionally pure and must remain separate from
  local task-file writing.
- The exact wording of a skill may need to differ by classification; the
  structural contract must not become a rigid length requirement.
- External skills.sh material is reference input only; no verbatim copying is
  authorized.
- Browser, image-generation, or external design-tool evidence is not required
  unless a focused validation procedure can run in the current environment.
- If an implementation phase reveals a requirement to change MCP schemas,
  permissions, application source, or package architecture, stop and report a
  bounded deviation instead of expanding this task.

## Completion evidence

### Implementer evidence

- Implementer reported completion of all five phases without a whitelist
  deviation.
- Phase 1 focused evidence: RED exit 1; GREEN exit 0; REFACTOR exit 0;
  focused result `2 passed`.
- Phase 2 focused evidence: RED exit 1; GREEN exit 0; REFACTOR exit 0;
  focused result `3 passed`.
- Phase 3 focused evidence: RED exit 1; GREEN exit 0; REFACTOR exit 0;
  focused result `2 passed`.
- Phase 4 focused evidence: RED exit 1; GREEN exit 0; REFACTOR exit 0;
  focused result `2 passed`.
- Phase 5 focused evidence: RED exit 1; GREEN exit 0; REFACTOR exit 0;
  focused result `1 passed`.
- Implementer-reported content contract: `12 passed`.
- Implementer-reported loader/packaging checks: `10 passed`.
- Implementer-reported task-signing/MCP-signing checks: `14 passed`.
- Implementer-reported wheel build: exit 0.
- Implementer-reported template synchronization: exit 0.
- Implementer-reported `git diff --check`: exit 0.
- Implementer did not run the full suite, Ruff, mypy, independent reviews,
  optional gates, or context review.

### Architect verification

- `uv run pytest tests/test_skill_content_contract.py` — exit 0; 12 passed.
- `uv run pytest tests/test_skill_loader.py tests/test_skill_packaging.py` —
  exit 0; 10 passed.
- `uv run pytest tests/test_task_signing.py tests/test_mcp_task_signing.py` —
  exit 0; 14 passed.
- `uv run ruff check .` — exit 1; 11 E501 line-length findings in
  `tests/test_skill_content_contract.py`.
- `uv run mypy` — exit 0; no issues in 70 source files.
- `uv run pytest` — exit 0; 281 passed in 15.90 seconds.
- `uv build --wheel --out-dir /tmp/opencode/harpia-skills-evolution-build` —
  exit 0; wheel built successfully.
- `git diff --check` — exit 0.

The changeset is not ready for review because the declared Ruff verification
failed after the last implementation change. Independent reviewers, selected
gates, and context review have not been launched. No correction was applied
automatically.

## Deviation report and operator disposition

### High — HARPIA-SKILLS-EVOLUTION-001-VERIFICATION-001

- Source: architect verification
- File and line: `tests/test_skill_content_contract.py:73, 137, 148,
  164, 183, 186, 192, 194, 199, 203, 207`
- Violated criterion: the task requires fresh declared verification to pass
  before review and promotion; `uv run ruff check .` must exit 0.
- Evidence: Ruff exited 1 with 11 E501 line-length findings. The full pytest
  suite passed, but that does not satisfy the lint criterion.
- Cause: the new structural test contains lines longer than the repository's
  configured 88-character limit.
- Impact: the changeset cannot proceed to independent review, selected gates,
  context review, or promotion under the active task criteria.
- Potential solution: run a correction-only cycle that reformats the listed
  test lines without changing behavior, then rerun the complete declared
  verification.
- Disposition: pending operator decision; no automatic correction performed.

## Deprecation record

- Status: deprecated
- Date: 2026-12-02
- Replacement task: `.harpia/tasks/current.md`
- Accepted findings:
  - `HARPIA-SKILLS-EVOLUTION-001-VERIFICATION-001`
  - `HARPIA-SKILLS-EVOLUTION-001-CONTENT-001`
- Reason: the operator rejected the homogeneous skill rewriting as insufficient
  for individual skill behavior and authorized a bounded correction beginning
  with `api-contract-change`, `architecture-governance`, and `aspnet-core-mvc`.
- History: the original task body and implementation evidence above are
  preserved; this record does not rewrite the original scope or evidence.
