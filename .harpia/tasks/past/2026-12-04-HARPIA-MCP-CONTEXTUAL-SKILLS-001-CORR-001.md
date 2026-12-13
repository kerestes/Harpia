---
signature_version: 2
task_id: HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001
kind: corrective
status: promoted
date: '2026-12-04'
module: skills/mcp
objective: Correct the accepted MCP contextual-skill response-contract and test-coverage
  findings.
scope_summary: Declare closed MCP response schemas, restrict search to skill header
  fields, and test dispatch integration and multi-keyword OR semantics.
keywords:
- contextual-skills
- corrective
- mcp
- tests
origin_task: .harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001.md
replacement_task: null
accepted_findings:
- harpia-mcp-skills-low-001
- harpia-mcp-skills-low-002
- harpia-mcp-skills-low-003
- harpia-mcp-skills-low-004
result_summary: Closed MCP output schemas, narrowed search results, and added accepted
  regression coverage; promoted with the remaining Low use-case-test coverage gap
  explicitly accepted as residual risk.
verification_summary: 'Focused tests: 20 passed; full suite: 411 passed; Ruff passed;
  mypy passed for 80 source files; git diff --check passed. Context review completed;
  architect reviewed the four-file context diff.'
source_path: .harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001.md
---

# Task: Correct contextual-skill MCP review findings

## Lifecycle events

```yaml
events: []
```

## Status and authorization

- Status: promoted
- Type: corrective
- Authorization: The operator authorized the corrective cycle on 2026-12-04: “concordo com todas as decisoes pode lancar o ciclo corretivo”.
- Origin task: `.harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001.md`
- Replacement task: none

## Objective

Correct only the four operator-accepted Low findings from the origin review. Preserve the approved contextual-skill behavior while closing its response schemas, narrowing search results to the skill header, and adding the missing regression tests.

## Context and approved decisions

- The origin task and full review evidence are preserved in `.harpia/tasks/past/2026-12-04-HARPIA-MCP-CONTEXTUAL-SKILLS-001.md`.
- The operator accepted all four origin findings for correction: `HARPIA-MCP-SKILLS-LOW-001` through `HARPIA-MCP-SKILLS-LOW-004`.
- `search_skills` exposes contextual-skill header fields only: ID, name, and description. It omits registry-only `classification` and `activations`.
- `load_skill` retains its existing fields (`id`, `name`, `description`, `classification`, `activations`, and `body`) and declares them in a closed schema.
- Keyword search remains case-insensitive, matches if any keyword occurs in the description, and does not add ranking, fuzzy matching, or arbitrary limits.
- Both MCP tools must publish closed, typed output schemas matching the approved runtime payloads.
- No other reviewer observations are accepted into this corrective scope.

## Scope and non-goals

### Included

- Add explicit closed FastMCP response schemas for `search_skills` and `load_skill`.
- Limit search result items to `id`, `name`, and `description`; preserve `load_skill`'s approved metadata/body result.
- Add tests that exercise both typed requests through the real engine dispatcher into their use cases.
- Add multi-keyword tests proving OR semantics, including a match when exactly one keyword matches and an empty result when none match.
- Update existing result serializers and use-case result types only as necessary to enforce the approved search payload.

### Excluded

- Any change to skill discovery/loading semantics beyond the four accepted findings.
- Changes to tool names/inputs, classification policy, skill content, registry, packaging, CLI, or agent bindings.
- Addressing informational origin observations (presentation-error wording, whitespace-padded IDs, lazy imports, fail-closed behavior, or untracked-file diff-check coverage).
- New search features, limits, ranking, fuzzy matching, pagination, or unrelated test cleanup.

## Permitted files

- `src/harpia/adapters/mcp/contracts.py`
- `src/harpia/adapters/mcp/server.py`
- `src/harpia/adapters/mcp/translator.py`
- `src/harpia/engine/use_cases/contextual_skills.py`
- `tests/test_mcp_skills.py`
- `tests/test_skill_loader.py`

Do not modify other application, context, catalog, distributable resource, or task files. The final context-reviewer may edit only the relevant `.harpia/context/**` files after review and operator approval.

## Acceptance criteria

- [ ] FastMCP output schemas for both tools declare the approved fields and disallow additional properties.
- [ ] `search_skills` output contains only skill ID, name, and description for each match; no body, classification, or activation fields.
- [ ] `load_skill` output declares exactly `id`, `name`, `description`, `classification`, `activations`, and `body` in a closed schema.
- [ ] Tests inspect both generated MCP output schemas and assert expected fields and closed-object behavior.
- [ ] Tests send `SearchSkillsRequest` and `LoadSkillRequest` through the real dispatcher and verify they reach the correct use cases and produce the expected results.
- [ ] A multi-keyword test confirms that one matching keyword is sufficient; a no-match case returns no skills.
- [ ] Existing approved behavior remains covered: contextual-only filtering, metadata-only search, full explicit load, and sanitized failures.
- [ ] Relevant context is updated only in the required final context-review stage.

## Verification

- `uv run pytest tests/test_mcp_skills.py tests/test_skill_loader.py` — focused corrective tests.
- `uv run pytest` — full test suite.
- `uv run ruff check src/harpia tests` — lint.
- `uv run mypy src/harpia` — strict typing.
- `git diff --check` — whitespace/conflict-marker check.

Record exact commands, exit codes, warnings, and limitations in completion evidence.

## Optional gate selection

The operator previously selected only `mcp-specialist` and `qa-engineer` for this MCP task. The architect called `select_gates` with only these IDs and the repository directory; it again returned the sanitized error `Unable to select gates for the supplied project`. Manual handling applies: retain only the same two gates explicitly selected by the operator; do not infer or add gates. The independent reviewer pair and final context-reviewer remain separate.

## Agents, reviewers, and context

- Implementer: `python-implementer`
- Independent reviewers: `reviewer` and `reviewer-2`; initial reports remain isolated.
- Optional gates: `mcp-specialist`, `qa-engineer` only; manual retention after selector failure.
- Context reviewer: required after corrective implementation, tests, and reviews, before promotion.

## Worktree plan

Not parallelized; corrections and tests share the same files.

## Risks and open decisions

- FastMCP 4.2.6 response-model behavior must be verified through its generated schemas and the MCP client tests.
- No unresolved product decisions remain in this bounded corrective scope.

## Completion evidence

The `python-implementer` reports completing only the four accepted findings. TDD reported a failing Red state for the missing closed schemas and excess search fields, followed by passing focused tests after implementation.

The architect freshly reran the declared verification:

- `uv run pytest tests/test_mcp_skills.py tests/test_skill_loader.py` — exit 0; 20 passed.
- `uv run pytest` — exit 0; 411 passed.
- `uv run ruff check src/harpia tests` — exit 0; “All checks passed!”
- `uv run mypy src/harpia` — exit 0; success, 80 source files checked.
- `git diff --check` — exit 0.

The active corrective task header was validated through the task header validator. The archived origin task and active task files were manually checked for trailing whitespace and CRLF bytes; both were clean. MCP `select_gates` again returned `Unable to select gates for the supplied project`; only the operator-retained gates `mcp-specialist` and `qa-engineer` were run manually, with no inferred gates.

Independent corrective review reports: `reviewer` found no deviations and freshly reran the focused tests; `qa-engineer` found no applicable QA finding and independently reran all five declared checks; `mcp-specialist` confirmed a remaining Low test-coverage gap and independently reran focused tests; `reviewer-2` confirmed the same coverage gap as a borderline Low and independently verified `git diff --check`, while accepting the other verification results as reported. Model-family diversity could not be established.

The final `context-reviewer` handoff updated `.harpia/context/current_state.md`, `.harpia/context/architecture.md`, `.harpia/context/modules.md`, and `.harpia/context/decisions.md`, and reported no need to change `.harpia/context/index.md`. The architect reviewed the complete four-file context diff and ran `git diff --check -- .harpia/context` successfully. The context records the accepted test-coverage limitation as a residual, not corrected.

## Deviation report and operator disposition

Findings are ordered by severity. No Critical, High, or Medium deviations remain in the corrective scope.

### Low finding

#### HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001-LOW-001 — Use-case implementations are not exercised by the dispatcher test

- **Source:** `mcp-specialist` and `reviewer-2` confirmed the coverage gap; `reviewer` and `qa-engineer` reported no applicable finding, noting that the routing path and behaviors are covered at separate layers.
- **File and line:** `tests/test_mcp_skills.py:138-178`; actual use cases in `src/harpia/engine/use_cases/contextual_skills.py:34-67`.
- **Violated criterion:** Corrective task acceptance criterion requiring tests of typed requests through the real dispatcher into their use cases and expected results.
- **Evidence:** The MCP test uses the real MCP adapter and `dispatcher.dispatch`, but monkeypatches `dispatcher.search_skills` and `dispatcher.load_skill` with stubs at lines 159-160. Therefore the actual use-case function bodies are not run by this routing test. Loader behavior and serializer behavior are covered separately.
- **Cause:** The integration test isolates the use-case bindings while testing dispatcher routing.
- **Impact:** A defect in the use-case field mapping or request validation could escape direct end-to-end coverage. No runtime defect was found, and behavior is otherwise covered at the loader/adapter layers.
- **Potential solution:** Add direct tests for `search_skills(SearchSkillsRequest(...), root=tmp_path)` and `load_skill(LoadSkillRequest(...), root=tmp_path)`, asserting exact result models, or adapt the MCP test to use real deterministic resource files and real use cases.
- **Disposition:** Pending operator decision; not corrected. Reviewers disagreed on whether the current routing test satisfies the literal acceptance criterion; `mcp-specialist` and `reviewer-2` classify the remaining gap as Low, while `reviewer` and `qa-engineer` did not consider it an applicable deviation.

### Resolved accepted origin findings

- `HARPIA-MCP-SKILLS-LOW-001`: closed output schemas for both tools are implemented and tested against generated FastMCP schemas.
- `HARPIA-MCP-SKILLS-LOW-002`: real dispatcher routing is covered; the residual described above is limited to not executing the actual use-case bodies in that routing test.
- `HARPIA-MCP-SKILLS-LOW-003`: multi-keyword OR and no-match tests are implemented.
- `HARPIA-MCP-SKILLS-LOW-004`: search returns only `id`, `name`, and `description`.

### Informational and pending observations

- **Evidence limitation:** `git diff --check` does not inspect untracked files. Reviewer-2 manually checked the untracked use-case/test files for trailing whitespace and CR bytes; no issues were found.
- **Evidence limitation:** Origin and corrective changes share one uncommitted worktree. `dispatcher.py`, `requests.py`, and `loader.py` appear modified in Git status but were within the origin task whitelist; reviewer-2 found their current changes consistent with the origin scope. The isolated corrective delta cannot be proven from Git without a commit boundary.
- **Out of scope:** Existing MCP tools retain their prior open output schemas; the corrective task closes schemas only for the two contextual-skill tools.
- **Pending by design:** Context docs are unchanged until the final `context-reviewer` handoff after operator approval.
- **Environment/process:** MCP `select_gates` returned the sanitized error `Unable to select gates for the supplied project`; the operator-selected gates were retained manually. This is not reported as selector success.

### Operator disposition

On 2026-12-04, the operator approved promotion on the condition that only the test-coverage gap remained. The architect confirmed this and the operator explicitly accepted `HARPIA-MCP-CONTEXTUAL-SKILLS-001-CORR-001-LOW-001` as residual risk, not as a corrected finding. The four accepted origin findings are resolved. Context review completed and the architect reviewed its diff; this task is promoted with that residual recorded.
