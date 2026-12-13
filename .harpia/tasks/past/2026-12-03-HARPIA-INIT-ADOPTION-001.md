---
signature_version: 2
task_id: HARPIA-INIT-ADOPTION-001
kind: standard
status: deprecated
date: '2026-12-03'
module: engine.use_cases.initialize_project
objective: Extend harpia init with safe classification and confirmed native-file replacement,
  and materialize an inert adopter placeholder for repositories containing non-starter
  content.
scope_summary: Refactor init planning; hard-stop on .harpia or CLAUDE.md; classify
  non-starter content for adoption; confirm AGENTS.md and exact harness agent/skill
  replacements; materialize selected-harness adopter placeholder only for adoption
  mode.
keywords:
- adoption
- agents
- harness
- init
- scaffolding
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-03-HARPIA-INIT-ADOPTION-001-CORR-001.md
accepted_findings:
- harpia-init-med-001
result_summary: Implemented and reviewed; the operator accepted HARPIA-INIT-MED-001
  for a narrow corrective cycle. Other review observations remain unresolved.
verification_summary: Focused pytest 53 passed; full pytest 378 passed; Ruff, mypy
  (79 source files), and git diff --check passed.
source_path: null
---
# Task: Safe init classification and adopter placeholder

## Signature metadata

```yaml
signature_version: 2
task_id: HARPIA-INIT-ADOPTION-001
kind: standard
status: deprecated
date: '2026-12-03'
module: engine.use_cases.initialize_project
objective: Extend harpia init with safe classification and confirmed native-file replacement,
  and materialize an inert adopter placeholder for repositories containing non-starter
  content.
scope_summary: Refactor init planning; hard-stop on .harpia or CLAUDE.md; classify
  non-starter content for adoption; confirm AGENTS.md and exact harness agent/skill
  replacements; materialize selected-harness adopter placeholder only for adoption
  mode.
keywords:
- adoption
- agents
- harness
- init
- scaffolding
origin_task: null
replacement_task: .harpia/tasks/past/2026-12-03-HARPIA-INIT-ADOPTION-001-CORR-001.md
accepted_findings:
- harpia-init-med-001
result_summary: Implemented and reviewed; the operator accepted HARPIA-INIT-MED-001
  for a narrow corrective cycle. Other review observations remain unresolved.
verification_summary: Focused pytest 53 passed; full pytest 378 passed; Ruff, mypy
  (79 source files), and git diff --check passed.
source_path: null
```

## Lifecycle events

```yaml
events:
  - type: corrective_cycle_authorized
    date: '2026-12-03'
    replacement_task: .harpia/tasks/past/2026-12-03-HARPIA-INIT-ADOPTION-001-CORR-001.md
    accepted_findings:
      - HARPIA-INIT-MED-001
    operator_decision: >
      Correct only the confirmed symlink-parent path redirection finding.
      Keep the concurrent replacement/rollback observation and all Low and
      Informational findings outside this corrective scope and unresolved.
    operator_override: >
      The harpia.sign_task/finalization tool is unavailable in this session.
      The operator authorized bypassing task-signing validation for this
      corrective cycle. The archived status/lineage metadata is manually
      updated and is not represented as newly signed.
```

## Status and authorization

- Status: deprecated
- Type: standard
- Authorization: The operator approved the init/adoption plan and explicitly
  authorized the canonical development cycle on 2026-12-03. The operator selected
  Phase 1 only, then authorized a selectable, inert adopter placeholder; the
  substantive repository scanning/adoption workflow remains future work.
- Origin task: none
- Replacement task: `.harpia/tasks/past/2026-12-03-HARPIA-INIT-ADOPTION-001-CORR-001.md`
- Accepted findings for correction: `HARPIA-INIT-MED-001` only

## Objective

Refactor the initialization flow only as needed to classify supported starter
content versus existing project content, enforce the operator-approved conflict
and overwrite confirmations, and materialize a clearly nonfunctional adopter
placeholder for existing-content projects. Preserve the current planner bootstrap
for starter-only repositories.

## Context and approved decisions

- `.harpia/context/current_state.md`, `.harpia/context/architecture.md`,
  `.harpia/context/modules.md`, and `.harpia/context/decisions.md` describe the
  existing typed init flow, selected-harness materialization, strict project
  writer, and current limitations.
- `initialize_project` currently rejects unexpected root content, rejects any
  `.harpia` directory, permits `.git`, approved starter files, and supported
  harness directories, and writes an `AGENTS.md` only when absent.
- The project writer currently creates new files only and rolls back only paths
  created by its transaction. Planner, reviewer, and skill materializers
  preserve their existing target files.
- The canonical project instructions are `AGENTS.md`. A root `CLAUDE.md` is a
  hard conflict under this task; no Claude-specific merge is attempted.
- Existing project scanning, stack discovery, context authoring, and stack
  implementation are explicitly deferred. The adopter resource in this task is
  only a selectable placeholder and must not claim those capabilities.
- The operator approved the conservative classifier: any root content beyond
  the permitted starter entries below selects the adoption-placeholder path;
  no language or manifest allowlist is introduced.

## Scope and non-goals

### Included

- Perform hard-conflict checks before asking questions or writing files:
  - Any existing `.harpia` path is a conflict.
  - An existing root `CLAUDE.md` is a conflict.
  - A hard conflict stops init without prompting or writing project or registry
    files.
- Classify starter-only repositories using the approved root entries:
  `.git`, README/license files, `.gitignore`, `AGENTS.md`, and the supported
  harness directories `.opencode`, `.codex`, and `.claude`.
- Route any other root content to adoption-placeholder mode. Do not infer a
  stack from that content.
- Preserve the current planner and `project-discovery` materialization for
  starter-only repositories.
- Add and register a canonical `adopter` placeholder and materialize it in the
  selected harness for adoption-placeholder mode. It is selectable and
  explicitly reports that repository analysis/adoption is not implemented. It
  must not scan, make stack decisions, or write project files.
- Continue materializing the independent reviewer pair in both modes.
- Warn when a supported native harness directory exists. Identify the exact
  Harpia agent/skill targets that would be replaced. Ask for confirmation before
  replacing any existing target; preserve unrelated native files.
- If an existing `AGENTS.md` would be replaced, state that explicitly and ask
  for confirmation. Declining either replacement confirmation aborts init
  before any project or registry writes.
- Extend the bounded project writer only as needed to perform confirmed,
  root-contained replacements and restore original bytes/permissions on
  transaction rollback. Reject symlinked or non-regular replacement targets.
- Preserve existing policy confirmation, registry registration, and rollback
  behavior.

### Excluded

- Implementing the adopter's actual repository scan, user interview, stack
  discovery, agent/skill selection, context generation, or code changes.
- Automatically launching an agent when a harness opens.
- Adding project-local MCP configuration or changing global MCP registration.
- Modifying or merging `CLAUDE.md`.
- Overwriting files other than exact Harpia-generated agent/skill targets and
  the confirmed `AGENTS.md`.
- Adding language support rules, stack decisions, a generic plugin framework,
  or a general-purpose read/write repository abstraction.
- Changing `harpia init` into a reinitialization or project-upgrade command.

## Permitted files

- `.harpia/tasks/current.md`
- `src/harpia/engine/use_cases/initialize_project.py`
- `src/harpia/engine/requests.py`
- `src/harpia/adapters/cli/app.py`
- `src/harpia/scaffolding/writer.py`
- `src/harpia/planner/materialization.py`
- `src/harpia/skills/materialization.py`
- `src/harpia/agents/models.py`
- `src/harpia/agents/materialization.py`
- `src/harpia/agents/__init__.py`
- `libraries/agents/adopter.md`
- `libraries/agents/registry.yml`
- `tests/test_init.py`
- `tests/test_cli.py`
- `tests/test_project_writer.py`
- `tests/test_planner_materialization.py`
- `tests/test_agent_materialization.py`
- `tests/test_agent_registry.py`
- `tests/test_agent_skill_bindings.py`
- `.harpia/context/**` only for the final context-reviewer handoff

Do not modify other paths without a scope clarification.

## Acceptance criteria

- [ ] `.harpia` and root `CLAUDE.md` conflicts are detected before interaction,
  and leave the project and core registry unchanged.
- [ ] Starter-only projects retain the current planner, discovery-skill, and
  reviewer behavior.
- [ ] Any other root content selects adoption-placeholder mode without a
  language/manifest allowlist or inferred stack.
- [ ] Adoption-placeholder mode writes the normal Harpia project skeleton,
  registers the project, materializes the selectable `adopter` placeholder and
  reviewer pair, and does not materialize the planner/discovery workflow.
- [ ] The canonical agent loader resolves `adopter`, and all three native
  renderers produce parseable/selectable placeholder agent artifacts.
- [ ] The placeholder explicitly says the adoption workflow is not implemented
  and does not instruct itself to scan, choose a stack, or write files.
- [ ] Existing `AGENTS.md` and colliding Harpia agent/skill targets require
  explicit confirmation. Declining any such confirmation leaves project files
  and registry unchanged.
- [ ] Confirmed replacements affect only exact Harpia targets. Unrelated files
  under `.opencode`, `.codex`, and `.claude` remain byte-for-byte unchanged.
- [ ] If a write or registry operation fails after replacement, the transaction
  restores replaced file bytes and permissions and removes only paths it
  created.
- [ ] Symlinked or non-regular replacement targets fail safely, even after
  confirmation.
- [ ] Existing behavior and regression tests remain valid except for tests
  intentionally changed to assert the approved new rules.

## Verification

- `pytest tests/test_init.py tests/test_cli.py tests/test_project_writer.py tests/test_planner_materialization.py tests/test_agent_materialization.py tests/test_agent_registry.py`
- `pytest`
- `ruff check .`
- `mypy src/harpia`
- `git diff --check`

Reviewers and selected gates must inspect fresh results; rerun applicable
verification after any corrective task.

## Optional gate selection

- `select_gates` was not present in the tools exposed to this session; no
  selector call or Ollaya gate answers were produced.
- Operator-selected gates: `qa-engineer`, `security-reviewer` (recorded
  directly from the operator's explicit selection).
- Do not infer any additional gate selections.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain
  isolated.
- Optional gates available to the selector: `qa-engineer`, `security-reviewer`
- Ollaya gate answers: unavailable; selector tool not exposed.
- Suggested gates: `qa-engineer`, `security-reviewer`, selected explicitly by
  the operator.
- Operator confirmation for unclear results: not required.
- Severity vocabulary: Informational, Low, Medium, High, Critical
- Context reviewer: required after implementation, tests, and code review,
  before promotion.

## Worktree plan

Not parallelized. The init orchestration, writer transaction, and three
harness-specific materializers share replacement and rollback behavior and
should be implemented in one coordinated task.

## Risks and open decisions

- Replacing `AGENTS.md` and native agent/skill targets is destructive. Require
  explicit confirmation and preserve exact originals for rollback.
- The adopter is a placeholder, not a functioning scanner. Report this
  limitation in the generated agent and completion output.
- Native agent artifacts can be structurally validated in tests; no claim of
  live harness startup is made unless a real harness smoke test is run.
- Review findings below require operator disposition before promotion.

## Completion evidence

Architect fresh verification after the operator-directed test-whitelist
amendment, 2026-12-03:

- `source .venv/bin/activate && pytest tests/test_init.py tests/test_cli.py tests/test_project_writer.py tests/test_planner_materialization.py tests/test_agent_materialization.py tests/test_agent_registry.py` — exit 0; 53 passed.
- `source .venv/bin/activate && pytest` — exit 0; 378 passed.
- `source .venv/bin/activate && ruff check .` — exit 0; all checks passed.
- `source .venv/bin/activate && mypy src/harpia` — exit 0; success on 79 source files.
- `git diff --check` — exit 0; no output.

No warnings or environment limitations were observed in these runs. The earlier
full-suite failure (377 passed, 1 failed) was from the expected registry mapping
not yet including the newly registered adopter; the operator authorized adding
`tests/test_agent_skill_bindings.py`, its mapping was updated, and the fresh
full suite then passed. No live OpenCode, Codex, or Claude Code runtime smoke
test was run.

## Deviation report and operator disposition

### Medium

#### HARPIA-INIT-MED-001 — Symlinked parent can redirect a confirmed replacement

- Source: `reviewer`, corroborated independently by `security-reviewer`.
- File and lines: `src/harpia/scaffolding/writer.py:157-160, 174-189`.
- Violated criterion: AC8 and AC10 — replacements must affect exact Harpia
  targets, and symlinked path components must fail safely.
- Evidence: `_validated_files` resolves `candidate.parent` before checking
  components. A symlinked parent is removed from the later component walk. Both
  reviewers reproduced an in-project `.opencode/agents` symlink that redirects
  materialization to another directory; a confirmed collision can therefore
  replace a user-owned file at the resolved destination.
- Cause: path canonicalization precedes lexical symlink-component validation.
- Impact: an unrelated file within the project can be modified through a
  harness path that appears to be the exact confirmed Harpia target.
- Potential solution: inspect and reject symlinked lexical ancestors before
  resolving, and add an end-to-end initialization test for a symlinked native
  agent/skill parent.
- Disposition: pending operator decision. The architect recommends a corrective
  task; no correction has been started.

#### HARPIA-INIT-MED-002 — Concurrent replacement edits can be lost

- Source: `security-reviewer`; `reviewer-2` also noted the writer's existing
  path-based concurrency boundary.
- File and lines: `src/harpia/scaffolding/writer.py:91-95, 120-129, 238-262`.
- Violated criterion: AC9's replacement rollback guarantee, under concurrent
  modification of the same target.
- Evidence: replacement reads the prior bytes and later replaces the target
  without verifying that the target remained unchanged. Rollback restores the
  captured bytes with unconditional `os.replace`.
- Cause: replacement and rollback are atomic per file, but the read/check/write
  sequence has no lock or compare-before-replace guard.
- Impact: a concurrent user edit can be overwritten by the replacement or by a
  later rollback.
- Potential solution: use a serialized or race-resistant version check for both
  replacement and rollback; alternatively, explicitly accept this concurrency
  limitation for the bounded initialization transaction.
- Disposition: pending operator decision. No correction has been started.

### Low

#### HARPIA-INIT-LOW-001 — Adopter renderer duplicates metadata and bypasses validation

- Source: `reviewer-2`.
- File and lines: `src/harpia/agents/materialization.py:119-155`.
- Violated criterion: AC5 — native adopter artifacts should faithfully represent
  the registered canonical agent and remain parseable.
- Evidence: the renderer hardcodes the description separately from
  `libraries/agents/adopter.md`, reads the body with an unchecked delimiter
  split, and inserts the description into Codex TOML without `_toml_string`.
  Current artifacts parse and match; the failure is conditional on future
  metadata changes or malformed resources.
- Cause: the new adopter renderer does not reuse the validated agent-resource
  parsing path.
- Impact: canonical and native descriptions can drift; malformed metadata can
  produce an unhandled parsing failure or invalid Codex TOML.
- Potential solution: parse and validate the registered adopter metadata/body,
  use the validated description, and escape it for TOML.
- Disposition: pending operator decision; this is non-blocking for current
  content.

### Informational

#### HARPIA-INIT-INFO-001 — Some adopter artifact assertions are weak

- Source: `reviewer-2`.
- File and lines: `tests/test_agent_materialization.py:150-154`.
- Violated criterion: AC5's test-strength expectation, not current runtime
  behavior.
- Evidence: `metadata.get("name", "adopter")` accepts a missing name, and a
  positive substring check for `"scan files"` also matches the placeholder's
  negated sentence.
- Cause: fallback and substring assertions do not prove the intended negative
  behavior.
- Impact: a future artifact regression could pass these assertions.
- Potential solution: assert the field's presence where required and check
  explicit placeholder wording.
- Disposition: optional test-strengthening observation; no implementation
  started.

#### HARPIA-INIT-INFO-002 — Updated test retains its old name

- Source: `reviewer-2`.
- File and lines: `tests/test_init.py:212-235`.
- Violated criterion: none; this is a clarity observation.
- Evidence: `test_init_preserves_existing_starter_and_harness_content` now asserts
  that confirmed Harpia targets and `AGENTS.md` are replaced.
- Cause: the test name was not updated with the approved behavior.
- Impact: readers may misunderstand the tested contract.
- Potential solution: rename it to describe confirmed replacement and unrelated
  file preservation.
- Disposition: optional documentation/test cleanup; no implementation started.

#### HARPIA-INIT-INFO-003 — Replacement rollback restores bytes/mode, not inode metadata

- Source: `reviewer-2`.
- File and lines: `src/harpia/scaffolding/writer.py:91-95, 120-132`.
- Violated criterion: none; AC9 requires restoring bytes and permissions, which
  is covered by tests.
- Evidence: rollback uses a temporary file and `os.replace`, so ownership,
  ACLs, extended attributes, and hard-link identity are not restored.
- Cause: transaction snapshots record file bytes and permission mode only.
- Impact: metadata beyond bytes/mode may differ after rollback.
- Potential solution: expand the snapshot contract if those metadata are
  required; otherwise retain the current bounded contract.
- Disposition: out of scope for the approved contract; no implementation
  started.

#### HARPIA-INIT-INFO-004 — No live harness startup smoke test

- Source: `qa-engineer`, both reviewers, and task verification record.
- File and lines: not applicable (environment/verification limitation).
- Violated criterion: none; the task allows structural artifact verification and
  does not claim live startup.
- Evidence: native artifacts were parsed and tested deterministically, but no
  live OpenCode, Codex, or Claude Code startup was run.
- Cause: live harness environments were not exercised in this cycle.
- Impact: actual runtime interoperability remains unverified.
- Potential solution: run live smoke tests when each harness is available.
- Disposition: environment limitation accepted for this task; no claim of live
  interoperability is made.

#### HARPIA-INIT-INFO-005 — Reported loader-test gap is rejected

- Source: `reviewer-2`.
- File and lines: `tests/test_agent_skill_bindings.py:151-158`.
- Violated criterion: none; the reported AC5 coverage gap is not present.
- Evidence: the test iterates over every registered agent and calls
  `AgentLoader(ROOT).load(entry.id)`, including the newly registered adopter.
- Cause: the initial review did not account for the operator-authorized update
  to the expected mapping and the resulting loop coverage.
- Impact: none; the loader path is exercised by the current suite.
- Potential solution: none required.
- Disposition: rejected observation.

QA reported pass with no blocking findings. Cross-family review diversity
cannot be claimed: `reviewer-2` identified its model family as Mimo, while the
implementer and `reviewer` model families are not available in these reports.

No finding was corrected or promoted before archival. The operator authorized
correction of `HARPIA-INIT-MED-001` only. `HARPIA-INIT-MED-002` and all Low and
Informational findings remain unresolved and outside the replacement task.

## Corrective-cycle archive disposition — 2026-12-03

- Replacement task: `.harpia/tasks/past/2026-12-03-HARPIA-INIT-ADOPTION-001-CORR-001.md`
- Accepted for correction: `HARPIA-INIT-MED-001` only.
- Not accepted or included: `HARPIA-INIT-MED-002` and all Low/Informational
  observations; their disposition remains pending.
- Operator override: because the `harpia` task-signing tool is unavailable,
  this archived task's status and lineage metadata were updated manually.
  Signing/finalization validation was skipped and no new signature is claimed.

## Operator-directed implementation follow-up — 2026-12-03

The architect freshly reran the declared verification commands after the
implementer reported a blocker:

- Focused tests — 53 passed.
- Full suite — 377 passed, 1 failed:
  `tests/test_agent_skill_bindings.py::test_every_registered_role_has_the_approved_deterministic_skill_mapping`.
  The newly registered `adopter` is absent from that test's expected mapping.
- `ruff check .` — passed.
- `mypy src/harpia` — passed.
- `git diff --check` — passed.

The operator directed the architect to append the test-blocker details for the
implementer and delegate again. The operator-approved scope amendment adds only
`tests/test_agent_skill_bindings.py` to the whitelist so the expected adopter
skill mapping can be updated. The implementer must rerun the focused and full
suite plus every remaining task verification command, and report exact results.
This is a continuation of the current task before independent review, not a
corrective task cycle.
